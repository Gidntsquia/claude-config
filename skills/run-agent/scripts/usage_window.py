"""When the 5-hour usage window resets: the usage API, the last answer kept, or an estimate from session transcripts.

Env: RUN_AGENT_USAGE_FILE (a JSON file standing in for the API, or `status:429` for an HTTP error),
RUN_AGENT_NO_RETRY, RUN_AGENT_CRED_FILE, RUN_AGENT_HOME (where the last answer is kept).
"""

import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime

from clock import now_ts

WINDOW = 5 * 3600
USAGE_URL = "https://api.anthropic.com/api/oauth/usage"
CA_FILE = "/etc/ssl/cert.pem"  # macOS: python3 ships no CA bundle, the system one lives here
KEYCHAIN_ITEM = "Claude Code-credentials"  # macOS login keychain: the same claudeAiOauth JSON as .credentials.json
ASSUMED = "assumed (now + 5 h)"
TOO_MANY = "429: asked too often"  # answered from the cache or an estimate, which the reset shown says
FIRST_TIMESTAMP = re.compile(r'"timestamp":"([^"]+)"')


def cache_path():
    home = os.environ.get("RUN_AGENT_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "run-agent")
    return os.path.join(home, "usage-reset.json")


def iso_epoch(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def file_token():
    """(the token in ~/.claude/.credentials.json or None, whether it is still valid)"""
    path = os.environ.get("RUN_AGENT_CRED_FILE") or os.path.join(
        os.path.expanduser("~"), ".claude", ".credentials.json"
    )
    try:
        with open(path, encoding="utf-8") as f:
            login = json.load(f)["claudeAiOauth"]
        token, expires = login.get("accessToken") or None, login.get("expiresAt")
        return token, bool(token) and (not expires or float(expires) / 1000 > time.time())
    except (OSError, ValueError, KeyError, TypeError):  # no file, or not the JSON claude writes
        return None, False


def keychain_token():
    """The token in the macOS Keychain, or None. It is never printed."""
    try:
        r = subprocess.run(
            ["security", "find-generic-password", "-s", KEYCHAIN_ITEM, "-w"],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
            stdin=subprocess.DEVNULL,
        )
        return json.loads(r.stdout)["claudeAiOauth"].get("accessToken") if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError):  # no `security` (not a Mac), or another item
        return None


def oauth_token():
    """The credentials file's token while it is valid, else the Keychain's, else the expired one."""
    token, valid = file_token()
    return token if valid else keychain_token() or token


def usage_reply():
    """The usage API's JSON, over TLS checked against CA_FILE where that exists, else python's own store."""
    import urllib.error  # here, not at the top: the two take 15 ms, and most calls of parse.py never reach the API
    import urllib.request

    stand_in = os.environ.get("RUN_AGENT_USAGE_FILE")
    if stand_in and stand_in.startswith("status:"):
        code = int(stand_in[len("status:") :])
        raise urllib.error.HTTPError(USAGE_URL, code, {429: "Too Many Requests"}.get(code, "error"), {}, None)
    if stand_in:
        with open(stand_in, encoding="utf-8") as f:
            return json.load(f)
    token = oauth_token()
    if not token:
        raise LookupError("no OAuth token (credentials file and Keychain)")
    import ssl

    context = ssl.create_default_context(cafile=CA_FILE if os.path.isfile(CA_FILE) else None)
    request = urllib.request.Request(
        USAGE_URL, headers={"Authorization": f"Bearer {token}", "anthropic-beta": "oauth-2025-04-20"}
    )
    with urllib.request.urlopen(request, timeout=15, context=context) as reply:
        return json.load(reply)


def fetch_reset():
    """(epoch, None) from the usage API, or (None, reason). A 429 is asked again after 1 s and after 3 s."""
    from http.client import HTTPException
    from urllib.error import HTTPError

    waits = [] if os.environ.get("RUN_AGENT_NO_RETRY") else [1, 3]
    while True:
        try:
            data = usage_reply()
            break
        except HTTPError as e:
            if e.code != 429:
                return None, f"HTTPError: {e}"
            if not waits:
                return None, TOO_MANY
            time.sleep(waits.pop(0))
        except LookupError as e:
            return None, str(e)
        except (OSError, ValueError, HTTPException) as e:
            return None, f"{type(e).__name__}: {e}"
    window = data.get("five_hour") if isinstance(data, dict) else None
    if not window or not window.get("resets_at"):
        return None, "no five_hour.resets_at in the reply (stale token?)"
    try:
        return iso_epoch(window["resets_at"]), None
    except (ValueError, AttributeError) as e:
        return None, f"bad resets_at {window['resets_at']!r}: {e}"


def live_reset():
    """The API's reset, kept for later, or None; then the reason is on stderr, unless it is the everyday 429."""
    reset, why = fetch_reset()
    if reset is None:
        if why != TOO_MANY:
            print(f"usage API: {why}", file=sys.stderr)
        return None
    try:
        os.makedirs(os.path.dirname(cache_path()), exist_ok=True)
        with open(cache_path(), "w", encoding="utf-8") as f:
            json.dump({"reset": int(reset), "saved": int(time.time())}, f)
    except OSError as e:
        print(f"usage reset not saved: {e}", file=sys.stderr)
    return reset


def cached_reset():
    try:
        with open(cache_path(), encoding="utf-8") as f:
            return float(json.load(f)["reset"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def session_span(entry, now):
    """(first timestamp, last write) of one transcript, or None when it is too old to matter"""
    changed = entry.stat().st_mtime
    if not now - 3 * WINDOW <= changed <= now + 60:
        return None
    with open(entry.path, "rb") as f:
        found = FIRST_TIMESTAMP.search(f.read(65536).decode("utf-8", "replace"))
    try:
        first = iso_epoch(found.group(1)) if found else changed
    except ValueError:
        first = changed
    return first, min(changed, now)


def estimate_reset(now):
    """The reset told from session transcripts: a window starts at the first activity after the one before it
    ended. None when no window is open."""
    spans = []
    try:
        for project in os.scandir(os.path.join(os.path.expanduser("~"), ".claude", "projects")):
            if project.is_dir():
                spans += [session_span(e, now) for e in os.scandir(project.path) if e.name.endswith(".jsonl")]
    except FileNotFoundError:  # no session yet, or one deleted meanwhile
        return None
    start = None
    for first, last in sorted(span for span in spans if span):
        if start is None or first >= start + WINDOW:
            start = first
        # a session that keeps running past the window's end opens the next window right then
        while start + WINDOW <= min(last, now):
            start += WINDOW
    return start + WINDOW if start is not None and start + WINDOW > now else None


def resolve_reset(now=None):
    """(epoch, note), never failing: the API, else the kept answer when it is still ahead, else the estimate, else
    now + 5 h. The note says which, and is "" for a live answer."""
    now = now_ts() if now is None else now
    live = live_reset()
    if live is not None:
        return live, ""
    cached = cached_reset()
    if cached is not None and cached > now:
        return cached, "cached"
    estimate = estimate_reset(now)
    if estimate is not None:
        return estimate, "estimated from session activity"
    return now + WINDOW, "assumed: no window open, next message starts one"


def window_reset(now=None):
    """(epoch, source) for an "after window" run, asked once when the run is booked. The kept answer and the
    estimate never set it: either can be earlier than the real reset, and a run must not fire early."""
    now = now_ts() if now is None else now
    live = live_reset()
    return (math.ceil(now + WINDOW), ASSUMED) if live is None else (math.ceil(live), "live")
