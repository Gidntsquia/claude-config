"""Times as the user reads them, always US Eastern."""

import datetime
import os
import time
from zoneinfo import ZoneInfo


def eastern(ts: float) -> datetime.datetime:
    return datetime.datetime.fromtimestamp(ts, ZoneInfo("America/New_York"))


def clock(d: datetime.datetime) -> str:
    """'9:05 PM'; strftime's %-I fails on Windows"""
    return f"{d.hour % 12 or 12}:{d:%M %p}"


def now_et() -> str:
    d = eastern(time.time())
    off = os.environ.get("ASSISTANT_CLOCK_OFFSET_MIN", "")  # the replay harness ages the clock between two turns
    if off.strip():
        d += datetime.timedelta(minutes=int(off))
    return f"{d:%Y-%m-%d} {clock(d)} {d:%Z}"


def short_time(ts: float) -> str:
    if not ts:
        return ""
    d = eastern(ts)
    return f"{d:%m-%d} {clock(d)} {d:%Z}"


def day_and_time(ts: float) -> str:
    d = eastern(ts)
    return f"{d:%a %b} {d.day}, {clock(d)} {d:%Z}"
