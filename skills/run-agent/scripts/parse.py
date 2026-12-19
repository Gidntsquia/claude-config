#!/usr/bin/env python3
"""parse.py: turn the raw /run-agent $ARGUMENTS string into one JSON block (agent, prompt, dir, flags, confirm,
run time, corrections, unsure, dry). Called by `run-agent.sh --parse '<raw>'`. Stdlib only.

Also: `parse.py --reset` prints the 5-hour window reset epoch, and `parse.py --window-reset` prints
`<epoch>\t<source>` for an "after window" run: the live reset rounded up to a second (`live`), else now + 5 h
(`assumed (now + 5 h)`); the cache and the session estimate never set it.

Env: RUN_AGENT_NOW (epoch, "now" for tests), RUN_AGENT_USAGE_FILE (JSON file standing in for the usage API, or
`status:429` for an HTTP error), RUN_AGENT_NO_RETRY,
RUN_AGENT_HOME (state dir), RUN_AGENT_TZ (zone name; default America/New_York).
"""
import json
import os
import re
import math
import shlex
import sys
import time
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "run-agent.sh")
sys.path.insert(0, HERE)
import startdir  # noqa: E402  (the start-folder rule every path shares)

MODELS = ["fable", "opus", "sonnet", "haiku"]
EFFORTS = ["low", "medium", "high", "xhigh", "max"]
# a full model id (claude-opus-5-5, claude-sonnet-4-5-20250929): passed to --model unchanged, never corrected to an
# alias, never an agent, a time word or an unsure word. MODELS, EFFORTS and this are every value a run passes; any
# other model or effort is dropped and named on an `ignored:` line (the run starts on the agent's default).
MODEL_ID_RE = re.compile(r"^claude-[a-z0-9.-]+$")
TIME_WORDS = ["window", "at", "in", "after", "until", "next", "reset", "resets", "when", "the", "ends", "before", "now",
              "tomorrow", "tonight", "today", "evening", "current", "usage", "this", "day", "days", "week", "weeks"]
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
WEEKDAY_SHORT = {"mon": 0, "tue": 1, "tues": 1, "wed": 2, "thu": 3, "thur": 3, "thurs": 3, "fri": 4, "sat": 5, "sun": 6}
NUMBER_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
                "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "half": 0.5}
KEYWORDS = ["effort", "model", "dry", "run", "using", "with", "on", "resume", "continue", "yolo", "claude",
            "permissions", "skipped", "skip", "confirm", "no", "hours", "hour", "min",
            "minutes", "noon", "midnight", "am", "pm", "split", "pane", "new", "tab"] + WEEKDAYS
NOVALUE_FLAGS = {"--continue", "-c", "--dangerously-skip-permissions", "--verbose", "--debug",
                 "--dry-run", "--print", "-p", "--yolo"}
DELAY_RE = re.compile(r"^(\d+(?:\.\d+)?)(h|hr|hrs|hour|hours|m|min|mins|minute|minutes)?(?:(\d{1,2})(m|min|mins)?)?$", re.I)
UNIT_RE = re.compile(r"^(h|hr|hrs|hour|hours|m|min|mins|minute|minutes)$", re.I)
CLOCK_RE = re.compile(r"^(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm|a\.m\.|p\.m\.)?$", re.I)
HHMM_RE = re.compile(r"^(\d{2})(\d{2})$")
AMPM_RE = re.compile(r"^(am|pm|a\.m\.|p\.m\.)$", re.I)


def now_ts():
    v = os.environ.get("RUN_AGENT_NOW")
    return float(v) if v else time.time()


def tz():
    """The zone every time is read and shown in: RUN_AGENT_TZ when set, else US Eastern. This machine's own zone
    when python finds no zone data (Windows without tzdata)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError   # here: few starts of this file show a time
    try:
        return ZoneInfo(os.environ.get("RUN_AGENT_TZ") or "America/New_York")
    except ZoneInfoNotFoundError:
        return datetime.now().astimezone().tzinfo


def local(ts):
    return datetime.fromtimestamp(ts, tz())


def fmt_et(ts):
    d = local(ts)
    return f"{d.strftime('%I').lstrip('0')}:{d.strftime('%M')} {d.strftime('%p')} ET"


def fmt_in(ts, now=None):
    now = now_ts() if now is None else now
    m = int(round((ts - now) / 60))
    if m < 0:
        m = 0
    h, m = divmod(m, 60)
    return f"in {h}h {m}m" if h else f"in {m}m"


WINDOW = 5 * 3600


def cache_path():
    return os.path.join(os.environ.get("RUN_AGENT_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "run-agent"),
                        "usage-reset.json")


CA_FILE = "/etc/ssl/cert.pem"            # macOS: python3 ships no CA bundle, the system one lives here
KEYCHAIN_ITEM = "Claude Code-credentials"  # macOS login keychain: the same claudeAiOauth JSON as .credentials.json


def oauth_token():
    """The OAuth access token for the usage API: ~/.claude/.credentials.json (RUN_AGENT_CRED_FILE in tests); when
    that file is missing or its expiresAt is past, the macOS Keychain item "Claude Code-credentials" (read with
    `security`, 10 s at most, never printed). An expired file token is still returned when the Keychain has none."""
    cred = os.environ.get("RUN_AGENT_CRED_FILE") or os.path.join(os.path.expanduser("~"), ".claude", ".credentials.json")
    tok, fresh = None, False
    try:
        with open(cred, encoding="utf-8") as f:
            o = json.load(f)["claudeAiOauth"]
        tok = o.get("accessToken") or None
        exp = o.get("expiresAt")
        fresh = bool(tok) and (not exp or float(exp) / 1000 > time.time())
    except (OSError, ValueError, KeyError, TypeError):  # no file, or not the JSON claude writes: the Keychain is next
        pass
    if fresh:
        return tok
    import subprocess   # only here and in two rarer calls below: every job-store start loads this file
    try:
        r = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_ITEM, "-w"],
                           capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        if r.returncode == 0:
            k = json.loads(r.stdout)["claudeAiOauth"].get("accessToken")
            if k:
                return k
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError):  # no `security` (not a Mac), or no such item
        pass
    return tok


def fetch_reset():
    """Return (epoch, None) from the usage API, or (None, reason). 429 is retried twice (1 s, 3 s).
    TLS is verified against /etc/ssl/cert.pem when that file exists (else python's default store)."""
    import urllib.error      # here and below, not at the top: they take 15 ms, and most calls never reach the API
    path = os.environ.get("RUN_AGENT_USAGE_FILE")
    err = None
    for attempt in range(3):
        try:
            if path and path.startswith("status:"):  # tests: stand in for an HTTP error, e.g. status:429
                raise urllib.error.HTTPError("https://api.anthropic.com/api/oauth/usage", int(path[7:]),
                                             {429: "Too Many Requests"}.get(int(path[7:]), "error"), {}, None)
            if path:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
            else:
                tok = oauth_token()
                if not tok:
                    return None, "no OAuth token (credentials file and Keychain)"
                import ssl
                import urllib.request
                ctx = ssl.create_default_context(cafile=CA_FILE if os.path.isfile(CA_FILE) else None)
                req = urllib.request.Request(
                    "https://api.anthropic.com/api/oauth/usage",
                    headers={"Authorization": f"Bearer {tok}", "anthropic-beta": "oauth-2025-04-20"})
                with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
                    data = json.load(r)
        except urllib.error.HTTPError as e:
            err = f"{type(e).__name__}: {e}"
            if e.code == 429 and attempt < 2 and not os.environ.get("RUN_AGENT_NO_RETRY"):
                time.sleep(1 if attempt == 0 else 3)
                continue
            return None, err
        except Exception as e:  # noqa: BLE001
            return None, f"{type(e).__name__}: {e}"
        break
    else:
        return None, err
    fh = data.get("five_hour") if isinstance(data, dict) else None
    if not fh or not fh.get("resets_at"):
        return None, "no five_hour.resets_at in the reply (stale token?)"
    try:
        return datetime.fromisoformat(fh["resets_at"].replace("Z", "+00:00")).timestamp(), None
    except (ValueError, AttributeError) as e:
        return None, f"bad resets_at {fh['resets_at']!r}: {e}"


def cached_reset():
    try:
        with open(cache_path(), encoding="utf-8") as f:
            return float(json.load(f)["reset"])
    except (OSError, ValueError, KeyError, TypeError):
        return None


def save_reset(ts):
    try:
        os.makedirs(os.path.dirname(cache_path()), exist_ok=True)
        with open(cache_path(), "w", encoding="utf-8") as f:
            json.dump({"reset": int(ts), "saved": int(time.time())}, f)
    except OSError as e:
        print(f"usage reset not saved: {e}", file=sys.stderr)


def estimate_reset(now):
    """Estimate the window from session transcripts: each session is [first timestamp, mtime]; a window starts at
    the first activity after the previous one ended. Returns the reset epoch, or None when no window is open."""
    root = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    spans = []
    try:
        for d in os.scandir(root):
            if not d.is_dir():
                continue
            for e in os.scandir(d.path):
                if not e.name.endswith(".jsonl"):
                    continue
                st = e.stat()
                if st.st_mtime < now - 3 * WINDOW or st.st_mtime > now + 60:
                    continue
                first = None
                with open(e.path, "rb") as f:
                    head = f.read(65536).decode("utf-8", "replace")
                m = re.search(r'"timestamp":"([^"]+)"', head)
                if m:
                    try:
                        first = datetime.fromisoformat(m.group(1).replace("Z", "+00:00")).timestamp()
                    except ValueError:
                        first = None
                spans.append((first if first is not None else st.st_mtime, min(st.st_mtime, now)))
    except FileNotFoundError:   # no session yet, or one deleted meanwhile
        return None
    if not spans:
        return None
    spans.sort()
    ws = None
    for a, b in spans:
        if ws is None or a >= ws + WINDOW:
            ws = a
        # a session that keeps running past the window's end opens the next window right then
        while b >= ws + WINDOW and ws + WINDOW <= now:
            ws = ws + WINDOW
    return ws + WINDOW if ws is not None and ws + WINDOW > now else None


def resolve_reset(now=None):
    """(epoch, note) — never fails: API (cached on success), else the cached value if still ahead, else an estimate
    from session activity, else now + 5 h (no window open: a new one starts with the next message).
    note is "" for a live answer, otherwise a short label for the derivation."""
    now = now_ts() if now is None else now
    ts, err = fetch_reset()
    if ts is not None:
        save_reset(ts)
        return ts, ""
    print(f"usage API: {err}", file=sys.stderr)
    c = cached_reset()
    if c is not None and c > now:
        return c, "cached"
    est = estimate_reset(now)
    if est is not None:
        return est, "estimated from session activity"
    return now + WINDOW, "assumed: no window open, next message starts one"


ASSUMED = "assumed (now + 5 h)"


def window_reset(now=None):
    """(epoch, source) for an "after window" run, asked once when the run is scheduled and never again: the live
    API reset rounded up to a whole second ("live"), else now + 5 h ("assumed (now + 5 h)"). The cached value and
    the session estimate never set it: either can be earlier than the real reset, and a run must not fire early."""
    now = now_ts() if now is None else now
    ts, err = fetch_reset()
    if ts is not None:
        save_reset(ts)
        return math.ceil(ts), "live"
    print(f"usage API: {err}", file=sys.stderr)
    return math.ceil(now + WINDOW), ASSUMED


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def list_agents():
    import subprocess
    out = subprocess.run([SCRIPT, "--list"], stdout=subprocess.PIPE, text=True, timeout=10, check=True).stdout
    return [line.strip() for line in out.splitlines() if line.strip()]


# ---------------------------------------------------------------- tokenizer
# Phone keyboards mix straight and curly quotes ("I'm on my phone” was logged), so any double quote closes
# any double quote and any single quote closes any single quote.
OPEN_Q = {'"': '"”“', "'": "'’‘", "“": '”"“', "‘": "’'‘"}


def tokenize(raw):
    """Split on whitespace; a quoted span ("..", '..', curly) becomes one token flagged quoted."""
    toks = []
    i, n = 0, len(raw)
    while i < n:
        c = raw[i]
        if c.isspace():
            i += 1
            continue
        if c in OPEN_Q:
            close = OPEN_Q[c]
            j = i + 1
            while j < n and raw[j] not in close:
                j += 1
            toks.append((raw[i + 1:j], True))
            i = j + 1
            continue
        j = i
        while j < n and not raw[j].isspace():
            j += 1
        toks.append((raw[i:j], False))
        i = j
    return toks


def without_zone(tokens):
    """The (word, quoted) tokens without the `ET` after a clock: `at 9:40 PM ET`, the way every printed time ends."""
    kept = []
    for word, quoted in tokens:
        after = kept[-1][0] if kept and not kept[-1][1] else ""
        clock = CLOCK_RE.match(after) or HHMM_RE.match(after) or AMPM_RE.match(after) or after.lower() in ("noon", "midnight")
        if not quoted and clock and word.lower() in ("et", "est", "edt"):
            continue
        kept.append((word, quoted))
    return kept


def split_bare(word):
    """Loose forms -> list of plain tokens: commas, key=value, key:value, model+effort, dash flags."""
    out = []
    for part in re.split(r",+", word):
        if not part:
            continue
        # dashes: --x, -x, em/en dash x
        m = re.match(r"^(?:--|—|–|-)(.*)$", part)
        if m and m.group(1) and not re.match(r"^\d", m.group(1)):
            body = m.group(1)
            if "=" in body:
                k, v = body.split("=", 1)
                out.append("--" + k if len(k) > 1 else "-" + k)
                if v:
                    out.append(v)
            else:
                out.append("--" + body if len(body) > 1 else "-" + body)
            continue
        if re.match(r"^[A-Za-z][\w-]*[=:]", part):
            k, v = re.split(r"[=:]", part, maxsplit=1)
            out.append(k)
            if v:
                out.append(v)
            continue
        if part in ("=", ":"):
            continue
        if part.endswith("!") and len(part) > 1:  # "worker!": the bare "!" is no word of this skill (asked about)
            out.extend([part[:-1], "!"])
            continue
        if part.startswith("=") or part.startswith(":"):
            out.append(part[1:])
            continue
        if "+" in part and not part.startswith("/") and not part.startswith("~"):
            out.extend(p for p in part.split("+") if p)
            continue
        out.append(part)
    return out


# ------------------------------------------------------------------ parser
class Parse:
    def __init__(self, raw, agents):
        self.raw = raw
        self.agents = agents
        self.agent = ""
        self.prompt = None
        self.dir = None
        self.dirs = []
        self.flags = []
        self.confirm = 0
        self.dry = 0
        self.target = ""  # "" = replace this pane; "split" / "window" = a new tmux window (never an existing one)
        self.target_ignored = False
        self.at = None
        self.at_text = ""
        self.at_kind = ""  # clock|delay|window|relwin (N before/after the window reset; fixed once the reset is known)
        self.rel_offset = 0  # relwin: seconds added to the reset time
        self.derive = ""  # how the time was read, for at_shown (e.g. "1 hr before window 6:30 AM"); "" = at_text
        self.until = None
        self.until_text = ""
        self.corrections = []
        self.unsure = []
        self.ignored = []  # (kind, value): a model or effort claude would refuse, dropped from the run
        self.now = now_ts()
        self.known = set(agents) | set(MODELS) | set(EFFORTS) | set(TIME_WORDS) | set(KEYWORDS)

    # near-miss: unique known word within distance 2 (1 for tokens up to 3 chars); never numbers.
    def correct(self, tok, pool=None):
        low = tok.lower()
        pool = pool if pool is not None else self.known
        if low in pool:
            return low, False
        if not re.search(r"[A-Za-z]", low) or re.search(r"\d", low):
            return None, False
        limit = 1 if len(low) <= 3 else 2
        best, bd = [], limit + 1
        for w in pool:
            if w == "no":  # known only so it is never read as `now`; too short to be anyone's typo
                continue
            d = edit_distance(low, w)
            if d < bd:
                best, bd = [w], d
            elif d == bd:
                best.append(w)
        if len(best) == 1 and bd <= limit:
            c = f"{tok} -> {best[0]}"
            if c not in self.corrections:
                self.corrections.append(c)
            return best[0], True
        return None, False

    def set_flag(self, name, value=None):
        self.flags.append(name)
        if value is not None:
            self.flags.append(value)

    def set_model(self, tok):
        """--model <alias or full id>; a value that is neither, even after the nearest-word correction, is not
        passed: it goes to self.ignored, and the run starts on the agent's default model"""
        if MODEL_ID_RE.match(tok.lower()):
            self.set_flag("--model", tok.lower()); return
        w, _ = self.correct(tok, MODELS)
        if w:
            self.set_flag("--model", w)
        else:
            self.ignored.append(("model", tok))

    def set_effort(self, tok):
        w, _ = self.correct(tok, EFFORTS)
        if w:
            self.set_flag("--effort", w)
        else:
            self.ignored.append(("effort", tok))

    def known_as(self, tok):
        """the known word tok is or is a near miss of, with no correction noted; None when it is none"""
        saved = list(self.corrections)
        w = self.correct(tok)[0]
        self.corrections = saved
        return w

    def value_word(self, tok):
        """tok names a model or an effort: an alias, a full id, an effort, or a near miss of one"""
        low = tok.lower()
        return bool(MODEL_ID_RE.match(low)) or self.known_as(low) in MODELS + EFFORTS

    def value_slot(self, tok):
        """after `model` / `effort`: tok is read as the value (passed, or ignored when claude would refuse it)
        unless it is another kind of word: a time word, a keyword, an agent, a flag, a path, a clock or a span"""
        low = tok.lower()
        if self.value_word(low):
            return True
        if low.startswith("-") or "/" in low or low.startswith("~") or CLOCK_RE.match(low) or DELAY_RE.match(low):
            return False
        return self.known_as(low) is None

    # ---- time
    def parse_clock(self, toks, i, day=None, pm_hint=False):
        """Try to read a clock time at toks[i:]; return (epoch, n_tokens) or (None, 0)."""
        for n in (2, 1):
            if i + n > len(toks):
                continue
            s = " ".join(t.lower() for t in toks[i:i + n])
            if n == 2 and not AMPM_RE.match(toks[i + 1]):
                continue
            ts = self.clock_to_epoch(s, day, pm_hint)
            if ts is not None:
                return ts, n
        return None, 0

    def parse_span(self, toks, i):
        """A span at toks[i:] ("2 hours", "two hours", "1 hr 30 min", "an hour", "90m"); (seconds, n) or (None, 0)."""
        if i < len(toks) and toks[i].lower() in NUMBER_WORDS and i + 1 < len(toks) and UNIT_RE.match(toks[i + 1]):
            num = NUMBER_WORDS[toks[i].lower()]
            unit = toks[i + 1].lower()
            secs = num * (3600 if unit.startswith("h") else 60)
            n = 2
            more, k = self.parse_delay(toks, i + 2)
            if k and toks[i + 2].lower() not in NUMBER_WORDS:
                secs += more; n += k
            return secs, n
        return self.parse_delay(toks, i)

    def day_at(self, day, h, mi=0):
        base = local(self.now)
        return (base + timedelta(days=day)).replace(hour=h, minute=mi, second=0, microsecond=0).timestamp()

    def weekday_offset(self, word):
        """days until the next such weekday (never today), or None"""
        w = word.lower().rstrip(",.")
        idx = WEEKDAYS.index(w) if w in WEEKDAYS else WEEKDAY_SHORT.get(w)
        if idx is None:
            return None
        today = local(self.now).weekday()
        return (idx - today) % 7 or 7

    def clock_to_epoch(self, s, day=None, pm_hint=False):
        """epoch of clock string s: the next occurrence (day=None), or on today+day (day=0 today, 1 tomorrow, ...)."""
        s = s.replace("a.m.", "am").replace("p.m.", "pm")
        if s in ("noon", "midnight"):
            h, mi, ap = (12 if s == "noon" else 0), 0, "x"
        else:
            m = CLOCK_RE.match(s)
            if m:
                h, mi, ap = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
                if m.group(2) is None and ap == "" and len(m.group(1)) == 4:
                    h, mi = divmod(int(m.group(1)), 100)
            else:
                m = HHMM_RE.match(s)
                if not m:
                    m2 = re.match(r"^(\d{1,2})(\d{2})(am|pm)$", s)
                    if not m2:
                        return None
                    h, mi, ap = int(m2.group(1)), int(m2.group(2)), m2.group(3)
                else:
                    h, mi, ap = int(m.group(1)), int(m.group(2)), ""
        if mi > 59 or h > 23:
            return None
        if ap in ("am", "pm"):
            if h > 12 or h == 0:
                return None
            h = h % 12 + (12 if ap == "pm" else 0)
            cands = [h]
        elif ap == "x" or h == 0 or h > 12:
            cands = [h]
        elif pm_hint and h < 12:
            cands = [h + 12]  # "tonight at 9" = 9 PM
        elif h == 12:
            cands = [0, 12] if day is None else [12]  # 12 tomorrow is noon
        else:
            cands = [h, h + 12]  # bare 1-11: next occurrence
        base = local(self.now)
        best = None
        days = (0, 1) if day is None else (day,)
        for hh in cands:
            for dd in days:
                d = (base + timedelta(days=dd)).replace(hour=hh, minute=mi, second=0, microsecond=0)
                if day is not None and len(cands) == 2 and hh < 12 and d.timestamp() <= self.now:
                    continue  # today, bare hour already past: try the PM reading
                if (day is not None or d.timestamp() > self.now) and (best is None or d.timestamp() < best):
                    best = d.timestamp()
        return best

    def parse_delay(self, toks, i):
        """Read a delay at toks[i:]; return (seconds, n_tokens) or (None, 0)."""
        secs, n, j = 0.0, 0, i
        while j < len(toks) and j < i + 4:
            t = toks[j].lower()
            m = DELAY_RE.match(t)
            if not m:
                break
            num, unit, extra = float(m.group(1)), (m.group(2) or "").lower(), m.group(3)
            if not unit:
                # bare number: next token must be a unit
                if j + 1 < len(toks) and UNIT_RE.match(toks[j + 1]):
                    unit = toks[j + 1].lower()
                    j += 1
                else:
                    break
            secs += num * (3600 if unit.startswith("h") else 60)
            if extra:
                secs += int(extra) * 60
            j += 1
            n = j - i
        return (secs, n) if n else (None, 0)

    def run(self):
        toks = tokenize(self.raw)
        # flatten: bare tokens through split_bare; quoted ones stay
        flat = []
        for text, quoted in toks:
            if quoted:
                flat.append((text, True))
            else:
                flat.extend((p, False) for p in split_bare(text))
        flat = without_zone(flat)
        words = [t for t, _ in flat]
        quoted = [q for _, q in flat]
        i = 0
        pending_dir = False
        while i < len(words):
            w, q = words[i], quoted[i]
            lw = w.lower()
            nxt = words[i + 1] if i + 1 < len(words) else None
            nxt_q = quoted[i + 1] if i + 1 < len(words) else False
            nl = nxt.lower() if nxt and not nxt_q else None
            if q:
                if pending_dir:
                    self.dirs.append(w); pending_dir = False
                elif self.prompt is None:
                    self.prompt = w
                else:
                    self.unsure.append(w)
                i += 1
                continue
            if pending_dir:
                self.dirs.append(w); pending_dir = False; i += 1; continue
            if w == ".":
                if self.prompt is None:
                    self.prompt = "."
                i += 1; continue
            if lw == "claude" and not self.agent:
                i += 1; continue
            # ---- flags
            if w.startswith("-"):
                f = lw
                if f == "--":  # `<words> -- --model opus --effort max` (the MCP run tool with a time): flags follow
                    i += 1; continue
                if f == "--agent" and nxt:
                    self.agent = self.correct(nxt, set(self.agents))[0] or nxt; i += 2; continue
                if f == "--confirm":
                    self.confirm = 1; i += 1; continue
                if f in ("--dry-run", "--dry"):
                    self.dry = 1; i += 1; continue
                if f in ("--split", "--new-pane", "--new-window", "--tab"):
                    self.set_target("split" if f in ("--split", "--new-pane") else "window", w); i += 1; continue
                if f in ("--cwd", "-c") and w == "-C" or f == "--cwd":
                    pending_dir = True; i += 1; continue
                if f in ("--model", "-m"):
                    if nxt and not nxt_q:
                        self.set_model(nxt); i += 2
                    else:
                        self.unsure.append(w); i += 1
                    continue
                if f == "--effort":
                    if nxt and not nxt_q:
                        self.set_effort(nxt); i += 2
                    else:
                        self.unsure.append(w); i += 1
                    continue
                if f == "--yolo":
                    self.set_flag("--dangerously-skip-permissions"); i += 1; continue
                if f in ("--resume", "--continue", "-c") and (nl is None or nl.startswith("-") or nl in self.known):
                    self.set_flag("--continue"); i += 1; continue
                if f in ("--at", "--in", "--after"):
                    n = self.take_time(words, quoted, i + 1, f[2:])
                    if n:
                        i += 1 + n; continue
                    self.unsure.append(w); i += 1; continue
                if f == "--until":
                    n = self.take_until(words, i + 1)
                    if n:
                        i += 1 + n; continue
                    self.unsure.append(" ".join(words[i:i + 2])); i += 2; continue
                if f == "-n":
                    f = "--name"
                if f in NOVALUE_FLAGS or nxt is None or (nxt.startswith("-") and not nxt_q) \
                        or (not nxt_q and (nl in self.known or nl in self.agents)):
                    self.set_flag(f); i += 1
                else:
                    self.set_flag(f, nxt); i += 2
                continue
            # ---- a full model id (claude-opus-5-5): the model, as typed; its digits never make it a time word
            if MODEL_ID_RE.match(lw) and lw not in self.agents:
                self.set_model(w); i += 1; continue
            # ---- "<value> effort": the word before `effort` is the effort, passed or (refused by claude) ignored
            if nl is not None and self.agent and lw not in self.known and not re.search(r"\d", w) \
                    and "/" not in w and not w.startswith("~") and self.known_as(lw) is None \
                    and self.correct(nxt, ["effort"])[0] == "effort":
                self.set_effort(w); i += 2; continue
            # ---- launch target: split / pane / window / tab (and "new ...") -> a new tmux window; the value kept is
            # "split" for split/pane words, "window" otherwise (both open a new window).
            # A bare "window" is the target; the usage window needs "after/next/when/the window".
            saved = list(self.corrections)
            tw = self.correct(w)[0]
            if tw not in ("new", "split", "pane", "window", "tab"):
                self.corrections = saved
            if tw == "new" and nl in ("pane", "window", "tab"):
                self.set_target("split" if nl == "pane" else "window", w + " " + nxt); i += 2; continue
            if tw in ("split", "pane", "window", "tab"):
                self.set_target("split" if tw in ("split", "pane") else "window", w); i += 1; continue
            # ---- time words
            n = self.take_time(words, quoted, i, None)
            if n:
                i += n; continue
            if lw == "until":
                n = self.take_until(words, i + 1)
                if n:
                    i += 1 + n; continue
                self.unsure.append(" ".join(words[i:i + 2])); i += 2; continue
            # ---- path tokens
            if "/" in w or w.startswith("~"):
                self.dirs.append(w); i += 1; continue
            # ---- near-miss correction on the word itself
            cw, _ = self.correct(w)
            if cw is None:
                if not self.agent and not re.search(r"\d", w):
                    self.agent = w  # unknown agent; validated later
                else:
                    self.unsure.append(w)
                i += 1; continue
            # ---- keywords
            if cw in ("in",):
                if nl is not None:
                    secs, n = self.parse_span(words, i + 1)
                    if n:
                        self.set_at(self.now + secs, " ".join(words[i:i + 1 + n]), "delay"); i += 1 + n; continue
                    pending_dir = True; i += 1; continue
                self.unsure.append(w); i += 1; continue
            if cw in ("using", "with", "on") and nl is not None:
                if MODEL_ID_RE.match(nl):
                    self.set_model(nxt); i += 2; continue
                mw, _ = self.correct(nxt, MODELS)
                if mw:
                    self.set_model(mw); i += 2; continue
                self.unsure.append(w); i += 1; continue
            if cw == "model":
                if nl is not None and self.value_slot(nl):
                    self.set_model(nxt); i += 2
                else:
                    self.unsure.append(w); i += 1
                continue
            if cw == "effort":
                if nl is not None and self.value_slot(nl) and not MODEL_ID_RE.match(nl) \
                        and self.known_as(nl) not in MODELS:
                    self.set_effort(nxt); i += 2
                else:
                    self.unsure.append(w); i += 1
                continue
            if cw in MODELS:
                self.set_model(cw); i += 1; continue
            if cw in EFFORTS:
                self.set_effort(cw); i += 1
                if nl is not None and self.correct(nxt, ["effort"])[0] == "effort":
                    i += 1
                continue
            if cw == "yolo":
                self.set_flag("--dangerously-skip-permissions"); i += 1; continue
            if cw in ("permissions", "skip") and nl in ("skipped", "permissions"):
                self.set_flag("--dangerously-skip-permissions"); i += 2; continue
            if cw in ("resume", "continue"):
                self.set_flag("--continue"); i += 1; continue
            if cw == "confirm":
                self.confirm = 1; i += 1; continue
            if cw == "no":  # the old `no confirm` is gone: both words are asked about
                self.unsure.append(w); i += 1
                if nl == "confirm":
                    self.unsure.append(nxt); i += 1
                continue
            if cw == "now":  # a time word: at once, nothing scheduled
                i += 1; continue
            if cw == "dry":
                self.dry = 1; i += 1
                if nl == "run":
                    i += 1
                continue
            if cw in self.agents:
                if not self.agent:
                    self.agent = cw
                else:
                    self.unsure.append(w)
                i += 1; continue
            # a known word that fits nowhere here
            self.unsure.append(w); i += 1
        if pending_dir:
            self.unsure.append("in")
        if self.until is not None and self.at_kind != "window":
            self.unsure.append(self.until_text)
            self.until, self.until_text = None, ""

    def set_target(self, target, text):
        # split and window both open a new tmux window now, so "new window split" is not a conflict.
        # RUN_AGENT_IGNORE_TARGET=1 (an agent session calling run-agent): the word is read but dropped, and the
        # output says target_ignored so the caller can print `ignored: agents replace their own pane`.
        if os.environ.get("RUN_AGENT_IGNORE_TARGET"):
            self.target_ignored = True
            return
        if not self.target:
            self.target = target

    def set_at(self, ts, text, kind):
        if self.at is not None:
            self.unsure.append(text)
            return False
        self.at, self.at_text, self.at_kind = ts, text, kind
        return True

    def take_time(self, words, quoted, i, lead, bare=False):
        """Read a time phrase at words[i:], lead = 'at'|'in'|'after'|None (word itself at words[i]).
        Returns the number of tokens consumed (0 = no time phrase here)."""
        if i >= len(words):
            return 0
        lw = words[i].lower() if not quoted[i] else ""
        head = lead or lw
        # window phrases
        seq = [w.lower() for w in words[i:i + 4]]
        if lead is None:
            n = self.take_day_phrase(words, quoted, i)
            if n:
                return n
            n = self.take_relative(words, quoted, i)
            if n:
                return n
            if seq[0] == "window":
                self.window("window"); return 1
            if seq[0] in ("after", "next", "when") or (seq[0] == "the" and len(seq) > 1 and seq[1] in ("window",)):
                k = 0
                phr = []
                while k < len(seq) and seq[k] in ("after", "next", "when", "the", "window", "reset", "resets", "ends", "usage"):
                    phr.append(seq[k]); k += 1
                    if seq[k - 1] in ("window", "reset", "resets", "ends") and \
                            not (k < len(seq) and seq[k] in ("resets", "ends", "reset")):
                        break
                if any(p in ("window", "reset", "resets") for p in phr):
                    self.window(" ".join(words[i:i + k])); return k
                return 0
            if seq[0] == "at":
                n = self.take_time(words, quoted, i + 1, "at", bare=True)
                if n:
                    return 1 + n
                if len(seq) > 1 and not quoted[i + 1] and self.value_word(seq[1]):
                    return 1  # "on opus at max effort": `at` is a filler word, the model or effort after it stays
                if len(seq) > 1 and not quoted[i + 1]:
                    self.unsure.append(" ".join(words[i:i + 2])); return 2
                self.unsure.append("at"); return 1
            return 0
        # lead given by a flag (--at / --in / --after): words[i:] are the value
        if head == "after":
            if seq and seq[0] in ("window", "reset", "the", "next"):
                k = 0
                while k < len(seq) and seq[k] in ("the", "window", "reset", "resets", "next", "ends"):
                    k += 1
                self.window("after " + " ".join(words[i:i + k])); return max(k, 1)
            self.unsure.append("--after " + (words[i] if i < len(words) else "")); return 1
        if head == "in":
            secs, n = self.parse_span(words, i)
            if n:
                self.set_at(self.now + secs, "in " + " ".join(words[i:i + n]), "delay"); return n
            self.unsure.append("--in " + words[i]); return 1
        if head == "at":
            if seq[0] in ("window", "after", "next", "when"):
                return self.take_time(words, quoted, i, None)
            n = self.take_day_phrase(words, quoted, i, lead="at")
            if n:
                return n
            ts, n = self.parse_clock(words, i)
            if n:
                # "at 1am tomorrow"
                if i + n < len(words) and not quoted[i + n] and words[i + n].lower() == "tomorrow":
                    ts = self.clock_to_epoch(" ".join(words[i:i + n]).lower(), day=1)
                    self.set_at(ts, "at " + " ".join(words[i:i + n + 1]), "clock"); return n + 1
                self.set_at(ts, "at " + " ".join(words[i:i + n]), "clock"); return n
            secs, n = self.parse_span(words, i)
            if n:
                self.set_at(self.now + secs, "in " + " ".join(words[i:i + n]), "delay"); return n
            if bare:
                return 0
            self.unsure.append("--at " + words[i]); return 1
        return 0

    def window(self, text):
        self.set_at(-1, text, "window")

    # ---- day phrases: tomorrow [at] <clock>, <clock> tomorrow, tonight, today, this evening, noon, midnight,
    # weekday names [at <clock>]. Returns tokens consumed (0 = none here).
    def take_day_phrase(self, words, quoted, i, lead=None):
        def lw(k):
            return words[k].lower() if k < len(words) and not quoted[k] else ""
        w0 = lw(i)
        # <clock> tomorrow
        if w0 not in ("tomorrow", "tonight", "today", "this", "noon", "midnight", "next") and self.weekday_offset(w0) is None:
            ts, n = self.parse_clock(words, i)
            if n and lw(i + n) == "tomorrow":
                ts = self.clock_to_epoch(" ".join(words[i:i + n]).lower(), day=1)
                self.set_at(ts, ("at " if lead == "at" else "") + " ".join(words[i:i + n + 1]), "clock")
                return n + 1
            return 0
        k = i
        day = None; default_h = None; pm_hint = False; label = []
        if w0 == "tomorrow":
            day, default_h = 1, 9; k += 1
        elif w0 == "tonight":
            day, default_h, pm_hint = 0, 19, True; k += 1
        elif w0 == "today":
            day = 0; k += 1
        elif w0 == "this" and lw(i + 1) in ("evening", "afternoon", "morning"):
            day, pm_hint = 0, lw(i + 1) != "morning"
            default_h = {"evening": 19, "afternoon": 15, "morning": 9}[lw(i + 1)]; k += 2
        elif w0 == "this":
            return 0
        elif w0 in ("noon", "midnight"):
            n = 2 if lw(i + 1) == "tomorrow" else 1
            ts = self.clock_to_epoch(w0, day=1 if n == 2 else None)
            self.set_at(ts, ("at " if lead == "at" else "") + " ".join(words[i:i + n]), "clock"); return n
        else:
            off = None
            if w0 == "next":
                off = self.weekday_offset(lw(i + 1))
                if off is None:
                    return 0
                k += 2
            else:
                off = self.weekday_offset(w0); k += 1
            day, default_h = off, 9
        # optional "at <clock>" / "<clock>" after the day word
        if lw(k) == "at":
            ts, n = self.parse_clock(words, k + 1, day=day, pm_hint=pm_hint)
            if n:
                k += 1 + n
            else:
                self.unsure.append(" ".join(words[i:k + 2])); return k + 2 - i
        else:
            ts, n = self.parse_clock(words, k, day=day, pm_hint=pm_hint)
            k += n
        if ts is None:
            if default_h is None:  # "today" with no clock
                self.unsure.append(" ".join(words[i:k])); return k - i
            ts = self.day_at(day, default_h)
            label.append(f"default {fmt_et(ts).replace(' ET', '')}")
        if ts <= self.now:
            self.unsure.append(" ".join(words[i:k]) + " (already past)"); return k - i
        text = ("at " if lead == "at" else "") + " ".join(words[i:k])
        if self.set_at(ts, text, "clock") and label:
            self.derive = text + ", " + ", ".join(label)
        return k - i

    # ---- relative phrases: <span> before|after [the] [current] window [ends|resets] | <span> before|after <clock>
    def take_relative(self, words, quoted, i):
        def lw(k):
            return words[k].lower() if k < len(words) and not quoted[k] else ""
        secs, n = self.parse_span(words, i)
        if not n or lw(i + n) not in ("before", "after"):
            return 0
        sign = -1 if lw(i + n) == "before" else 1
        k = i + n + 1
        span_text = " ".join(words[i:i + n])
        j = k
        while lw(j) in ("the", "current", "usage", "my", "this"):
            j += 1
        if lw(j) in ("window", "reset"):
            j += 1
            while lw(j) in ("ends", "resets", "reset", "end"):
                j += 1
            if self.set_at(-1, " ".join(words[i:j]), "relwin"):
                self.rel_offset = sign * secs
                self.derive = f"{span_text} {'before' if sign < 0 else 'after'} window"
            return j - i
        ts, m = self.parse_clock(words, k)
        if m:
            ts += sign * secs
            if ts <= self.now:
                self.unsure.append(" ".join(words[i:k + m]) + " (already past)"); return k + m - i
            if self.set_at(ts, " ".join(words[i:k + m]), "clock"):
                self.derive = f"{span_text} {'before' if sign < 0 else 'after'} {fmt_et(ts - sign * secs).replace(' ET', '')}"
            return k + m - i
        if lw(k) in ("noon", "midnight", "tomorrow", "tonight"):
            save = (self.at, self.at_text, self.at_kind)
            self.at = None
            m = self.take_day_phrase(words, quoted, k)
            if m and self.at is not None and self.at >= 0:
                anchor = self.at
                self.at = None
                self.set_at(anchor + sign * secs, " ".join(words[i:k + m]), "clock")
                if save[0] is not None:
                    self.unsure.append(self.at_text); self.at, self.at_text, self.at_kind = save
                else:
                    self.derive = f"{span_text} {'before' if sign < 0 else 'after'} {fmt_et(anchor).replace(' ET', '')}"
                return k + m - i
            self.at, self.at_text, self.at_kind = save
        self.unsure.append(" ".join(words[i:k + 1])); return k + 1 - i

    def take_until(self, words, i):
        ts, n = self.parse_clock(words, i)
        if n:
            if self.until is None:
                self.until, self.until_text = ts, "until " + " ".join(words[i:i + n])
            else:
                self.unsure.append("until " + " ".join(words[i:i + n]))
            return n
        return 0


def shell(args):
    return " ".join(shlex.quote(a) for a in args)


def agent_setting(agent, d, key, setting, fallback):
    """the agent file's frontmatter `<key>:` (first agent file found: ./.claude/agents, <d>/.claude/agents,
    ~/.claude/agents), else settings.json "<setting>", else the fallback"""
    home = os.path.expanduser("~")
    dirs = [os.path.join(os.getcwd(), ".claude", "agents")] + ([os.path.join(d, ".claude", "agents")] if d else []) + \
        [os.path.join(home, ".claude", "agents")]
    if os.environ.get("RUN_AGENT_AGENTS_DIR"):   # tests: one fixed agents folder
        dirs = [os.environ["RUN_AGENT_AGENTS_DIR"]]
    for f in [os.path.join(x, f"{agent}.md") for x in dirs]:
        try:
            with open(f, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
        except OSError:
            continue
        if lines and lines[0].strip() == "---":
            for ln in lines[1:]:
                if ln.strip() == "---":
                    break
                if ln.startswith(key + ":"):
                    m = ln[len(key) + 1:].strip().strip("'\"")
                    if m:
                        return m
    try:
        with open(os.path.join(home, ".claude", "settings.json"), encoding="utf-8") as fh:
            m = json.load(fh).get(setting, "")
            if m:
                return m
    except (OSError, ValueError, AttributeError):
        pass
    return fallback


def default_model(agent, d=""):
    """the model a `claude --agent <agent>` run gets with no --model: the agent file's frontmatter `model:`,
    else settings.json "model", else sonnet (same rule as run-agent.sh default_model)"""
    return agent_setting(agent, d, "model", "model", "sonnet")


def default_effort(agent, d=""):
    """the effort a run gets with no --effort: the agent file's frontmatter `effort:`, else settings.json
    "effortLevel", else `default` (claude's own)"""
    return agent_setting(agent, d, "effort", "effortLevel", "default")


def ignored_items(pairs, agent, d=""):
    """[(kind, value)] -> ['effort "extreme" (started on medium)', ...]: what an `ignored:` line names"""
    out = []
    for kind, v in pairs:
        dflt = default_model(agent, d) if kind == "model" else default_effort(agent, d)
        out.append(f'{kind} "{v}" (started on {dflt})')
    return out


def check_flags(argv):
    """`parse.py --check-flags <agent> <dir> [claude flags...]` (run-agent.sh, on every start): each --model / -m /
    --effort value (also the --x=v form) is kept when claude accepts it (an alias or full id, an effort; a near miss
    is corrected) and dropped otherwise. Prints NUL-terminated items: the ignored text (`effort "extreme" (started on
    medium)`, comma-joined; empty when nothing was dropped), then the flags to pass."""
    agent, d, flags = (argv + ["", ""])[0], (argv + ["", ""])[1], argv[2:]
    p = Parse("", [])
    out, i = [], 0
    while i < len(flags):
        f = flags[i]
        name, val, step = None, None, 1
        m = re.match(r"^(--model|-m|--effort)=(.*)$", f)
        if m:
            name, val = m.group(1), m.group(2)
        elif f in ("--model", "-m", "--effort") and i + 1 < len(flags):
            name, val, step = f, flags[i + 1], 2
        if name is None:
            out.append(f); i += 1; continue
        before = len(p.flags)
        (p.set_effort if name == "--effort" else p.set_model)(val)
        if len(p.flags) > before:
            out += [name, p.flags[-1]]
        i += step
    note = ", ".join(ignored_items(p.ignored, agent, d))
    sys.stdout.write("\0".join([note] + out) + "\0")


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "--reset":
        ts, note = resolve_reset()
        print(int(ts)); return
    if argv and argv[0] == "--reset-shown":
        ts, note = resolve_reset()
        print(fmt_et(ts) + (f" ({note})" if note else "")); return
    if argv and argv[0] == "--window-reset":  # "<epoch>\t<live | assumed (now + 5 h)>"
        ts, src = window_reset()
        print(f"{ts}\t{src}"); return
    if argv and argv[0] == "--check-flags":
        check_flags(argv[1:]); return
    raw = " ".join(argv)
    agents = list_agents()
    p = Parse(raw, agents)
    p.run()

    out = {"agent": p.agent, "agent_ok": p.agent in agents, "prompt": p.prompt, "dir": "", "dir_state": "",
           "flags": shell(p.flags), "confirm": p.confirm, "at": "", "at_text": p.at_text, "at_shown": "",
           "until": "", "until_shown": "", "reset": "", "reset_shown": "",
           "corrections": p.corrections, "unsure": p.unsure, "dry": p.dry}
    if len(p.dirs) > 1:
        out["error"] = "usage: two directories: " + ", ".join(p.dirs)
    elif p.dirs:
        import subprocess
        r = subprocess.run([SCRIPT, "--resolve", p.dirs[0]], capture_output=True, text=True)
        if r.returncode == 0:
            out["dir"], out["dir_state"] = r.stdout.rstrip("\n").split("\t")
        else:
            out["error"] = (r.stderr or r.stdout).strip()
    out["dir_typed"] = p.dirs[0] if p.dirs else ""
    # default prompt
    prompt = p.prompt
    if prompt is None and p.agent in ("worker", "evaluator", "helper"):
        prompt = "."
    out["prompt"] = prompt if prompt is not None else ""
    # window / reset
    need_reset = p.dry or p.at_kind in ("window", "relwin")
    if need_reset:
        if p.at_kind == "window":  # after window: live or now + 5 h, nothing in between
            reset, src = window_reset(p.now)
            note = "" if src == "live" else src
        else:
            reset, note = resolve_reset(p.now)
        out["reset"] = int(reset)
        out["reset_shown"] = fmt_et(reset) + (f" ({note})" if note else "")
        if note:
            out["reset_note"] = note
        if p.at_kind == "window":
            p.at = reset
        if p.at_kind == "relwin":
            p.at = reset + p.rel_offset
            p.derive += f" {fmt_et(reset).replace(' ET', '')}" + (f", {note}" if note else "")
            if p.at <= p.now:
                out["at_error"] = f"{p.at_text} = {fmt_et(p.at)}, already past (window resets {fmt_et(reset)})"
                p.at = None
    if p.at is not None and p.at >= 0:
        out["at"] = int(p.at)
        src = f" {note}" if p.at_kind == "window" and note else ""  # after window with no live answer: assumed (now + 5 h)
        out["at_shown"] = f"{fmt_et(p.at)}{src} ({p.derive or p.at_text}, {fmt_in(p.at, p.now)})"
    if p.until is not None:
        out["until"] = int(p.until)
        out["until_shown"] = fmt_et(p.until)
        out["until_text"] = p.until_text
        if out.get("reset") and p.until < out["reset"]:
            out["skipped"] = f"skipped: reset {out['reset_shown']} is after until {out['until_shown']}"
    # the claude command as shown in the confirmation, and the S call that runs it
    # the start folder (startdir.py, the same rule run-agent.sh applies): a named dir as named, else the nearest
    # folder holding plans/, else the git root, never ~/files or above, else here. "start" and "moved" are present
    # only when it is not this folder, so the parse of every older string is unchanged
    start = out["dir"]
    if not start:
        here = startdir.here()
        start = startdir.start_dir(here)
        moved = startdir.note(start, here)
        if moved:
            out["start"], out["moved"] = start, moved
    folder = os.path.basename(start)
    flags = list(p.flags)
    has_name = any(f in ("--name", "-n") or f.startswith("--name=") for f in flags)
    model = ""
    for k, f in enumerate(flags):
        if f in ("--model", "-m") and k + 1 < len(flags):
            model = flags[k + 1]
    out["model_default"] = "" if model or not p.agent else default_model(p.agent, start)
    ignored = ignored_items(p.ignored, p.agent, start) if p.agent else []
    if ignored:  # present only when a value was dropped, so the parse of every older string is unchanged
        out["ignored"] = ignored
    if not has_name and p.agent:
        name = f"{p.agent}: {folder} ({model or out['model_default']})"
        flags += ["--name", name]
    shown = f"claude --agent {p.agent}"
    if prompt is not None:
        shown += f' "{prompt}"'
    prev = ""
    for f in flags:
        shown += f' "{f}"' if prev in ("--name", "-n") else f" {f}"
        prev = f
    out["command"] = shown
    run = ["S", p.agent]
    if prompt is not None:
        run.append(prompt)
    if out["dir"]:
        run += ["--cwd", out["dir"]]
    if out["at"] != "":
        run += ["--at", str(out["at"]), "--at-text", p.at_text]
        if p.at_kind == "window":
            run.append("--window")
        if p.derive:
            run += ["--at-shown", out["at_shown"]]
        if out["until"] != "":
            run += ["--until", str(out["until"])]
    if p.target:
        out["target"] = p.target  # only present when given, so the parse of every older string is unchanged
        run += ["--target", p.target]
    if p.target_ignored:
        out["target_ignored"] = 1
    if ignored:
        run += ["--ignored", ", ".join(ignored)]
    if p.flags:
        run.append("--")
        run += p.flags
    out["run"] = shell(run)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
