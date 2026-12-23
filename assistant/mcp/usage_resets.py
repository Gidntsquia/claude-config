"""When the 5-hour window and the weekly limit reset, from the account's usage endpoint."""

import datetime
import json
import os
import time
import urllib.request
from typing import NamedTuple

from settings import HOME, LOG_TSV, log, run_agent_usage

USAGE_URL = "https://api.anthropic.com/api/oauth/usage"
CREDENTIALS = os.path.join(HOME, ".claude", ".credentials.json")
CACHE = os.path.join(os.path.dirname(LOG_TSV), "usage.json")
CACHE_SECONDS = 600  # the endpoint answers 429 when it is asked often


class Resets(NamedTuple):
    five_hour: float | None  # epoch seconds
    weekly: float | None
    note: str


def usage_resets() -> Resets:
    """RUN_AGENT_USAGE_FILE names a JSON file that stands in for the endpoint; the test harness never asks it"""
    stand_in = os.environ.get("RUN_AGENT_USAGE_FILE")
    if not stand_in and os.environ.get("ASSISTANT_TEST_SOCKET"):
        return Resets(None, None, "usage not read under the test harness (no RUN_AGENT_USAGE_FILE)")
    try:
        usage, source = (_read_json(stand_in), stand_in) if stand_in else _cached_or_fetched()
    except (OSError, ValueError, KeyError, TypeError) as e:
        why = f"{type(e).__name__}: {str(e)[:80]}"
        note = f"weekly reset not readable ({why}); the 5-hour time is run-agent's cached one"
        return Resets(_run_agents_cached_reset(), None, note)
    five_hour, five_hour_used = _window(usage, "five_hour")
    weekly, weekly_used = _window(usage, "seven_day")
    used = [
        f"{name} {int(u)}% used" for name, u in (("5-hour", five_hour_used), ("week", weekly_used)) if u is not None
    ]
    notes = [f"from {source}", ", ".join(used), "" if weekly else "no seven_day.resets_at in the reply"]
    return Resets(five_hour, weekly, "; ".join(filter(None, notes)))


def _cached_or_fetched() -> tuple[dict, str]:
    """(the usage reply, where it came from)"""
    try:
        cached = _read_json(CACHE)
        if time.time() - cached["saved"] < CACHE_SECONDS:
            return cached["data"], "the usage endpoint (cached)"
    except (OSError, ValueError, KeyError, TypeError):
        pass  # no cache yet, or a damaged one: ask again
    # the Keychain first: a Mac can hold an old credentials file beside it, whose token ended long ago
    token = run_agent_usage.keychain_token() or _read_json(CREDENTIALS)["claudeAiOauth"]["accessToken"]
    headers = {"Authorization": f"Bearer {token}", "anthropic-beta": "oauth-2025-04-20"}
    with urllib.request.urlopen(urllib.request.Request(USAGE_URL, headers=headers), timeout=10) as reply:
        usage = json.load(reply)
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump({"saved": time.time(), "data": usage}, f)
    except OSError as e:
        log.warning("usage.json: %s", e)
    return usage, f"the usage endpoint ({USAGE_URL.removeprefix('https://')})"


def _window(usage: dict, key: str) -> tuple[float | None, float | None]:
    """(reset time, percent used) of one limit; None for what the reply does not say"""
    try:
        limit = usage[key]
        reset = datetime.datetime.fromisoformat(limit["resets_at"].replace("Z", "+00:00")).timestamp()
    except (TypeError, KeyError, ValueError, AttributeError):
        return None, None
    return reset, limit.get("utilization")


def _run_agents_cached_reset() -> float | None:
    try:
        reset = _read_json(run_agent_usage.CACHE).get("reset")
    except (OSError, ValueError):
        return None
    return reset if reset and reset > time.time() else None


def _read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
