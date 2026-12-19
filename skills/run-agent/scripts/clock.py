"""What time it is, and how run-agent prints a time: 8:20 PM ET.

Env: RUN_AGENT_NOW (an epoch that stands in for now), RUN_AGENT_TZ (a zone name in place of US Eastern).
"""

import os
import time
from datetime import datetime


def now_ts():
    pinned = os.environ.get("RUN_AGENT_NOW")
    return float(pinned) if pinned else time.time()


def zone():
    """RUN_AGENT_TZ when set, else US Eastern; this machine's own zone when python finds no zone data (Windows
    without tzdata)."""
    from zoneinfo import (
        ZoneInfo,
        ZoneInfoNotFoundError,
    )  # here: jobs.py loads this file at every start, few show a time

    try:
        return ZoneInfo(os.environ.get("RUN_AGENT_TZ") or "America/New_York")
    except ZoneInfoNotFoundError:
        return datetime.now().astimezone().tzinfo


def local(ts):
    return datetime.fromtimestamp(ts, zone())


def fmt_short(ts):
    """8:20 PM"""
    return local(ts).strftime("%I:%M %p").lstrip("0")


def fmt_et(ts):
    return f"{fmt_short(ts)} ET"


def fmt_in(ts, now=None):
    """in 3h 12m; a time already past is `in 0m`"""
    now = now_ts() if now is None else now
    hours, minutes = divmod(max(0, round((ts - now) / 60)), 60)
    return f"in {hours}h {minutes}m" if hours else f"in {minutes}m"


def now_et():
    """Friday 2026-12-18 9:05 PM ET"""
    now = now_ts()
    return f"{local(now):%A %Y-%m-%d} {fmt_et(now)}"


def stamp(ts):
    """2026-12-18 09:05 PM ET, the first column of jobs.log"""
    return local(ts).strftime("%Y-%m-%d %I:%M %p ET")


def with_note(text, note):
    return f"{text} ({note})" if note else text
