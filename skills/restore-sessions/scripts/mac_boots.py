#!/usr/bin/env python3
"""When a Mac last stopped and started, from the system's own record of both (the one `last reboot shutdown` prints,
read here to the second): the lines stop-time.sh prints.

A restart by macOS itself, a crash or a lost power leaves no "shutdown" in that record. The stop is then the last thing
a Claude session wrote in the hour before the Mac started again, else that start.
"""

import ctypes
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from clock import HOUR, show_day_and_time
from live_claude import HOME_FOLDER
from transcript import transcripts

BOOT, SHUTDOWN = 2, 11  # BOOT_TIME and SHUTDOWN_TIME of utmpx.h


class TimeValue(ctypes.Structure):
    _fields_ = [("seconds", ctypes.c_long), ("microseconds", ctypes.c_int32)]


class Entry(ctypes.Structure):
    """struct utmpx of macOS's utmpx.h"""

    _fields_ = [
        ("user", ctypes.c_char * 256),
        ("id", ctypes.c_char * 4),
        ("line", ctypes.c_char * 32),
        ("pid", ctypes.c_int32),
        ("type", ctypes.c_int16),
        ("at", TimeValue),
        ("host", ctypes.c_char * 256),
        ("reserved", ctypes.c_uint32 * 16),
    ]


def read_record():
    """(kind, seconds) of every start and stop macOS has kept, oldest first."""
    system = ctypes.CDLL(None)
    system.getutxent_wtmp.restype = ctypes.POINTER(Entry)
    system.setutxent_wtmp(1)  # oldest first
    record = []
    while entry := system.getutxent_wtmp():
        if entry.contents.type in (BOOT, SHUTDOWN):
            record.append((entry.contents.type, entry.contents.at.seconds))
    system.endutxent_wtmp()
    return record


def last_write(before):
    """The last write to a transcript or process file in the hour before that time, or None."""
    projects = Path(os.environ.get("RS_PROJECTS") or Path.home() / ".claude/projects")
    sessions = Path(os.environ.get("RS_SESSIONS") or HOME_FOLDER)
    paths = [path for _, path in transcripts(projects)] if projects.is_dir() else []
    written = [path.stat().st_mtime for path in (*paths, *sessions.glob("*.json"))]
    return max((int(at) for at in written if before - HOUR <= at < before), default=None)


def times(record):
    """[("stop", seconds), ("boot", ...), ("prev", ...)], or [] when the record holds no earlier start or stop."""
    boots = [place for place, (kind, _) in enumerate(record) if kind == BOOT]
    if not boots or boots[-1] == 0:
        return []
    boot, (kind, before) = record[boots[-1]][1], record[boots[-1] - 1]
    stop = before if kind == SHUTDOWN else last_write(boot) or boot
    found = [("stop", stop), ("boot", boot)]
    return found + [("prev", record[boots[-2]][1])] if len(boots) > 1 else found


def main():
    found = times(read_record())
    if not found:
        print("no stop time: this Mac's record of restarts (last reboot) holds no earlier one")
        sys.exit(1)
    for name, seconds in found:
        print(f"{name}\t{show_day_and_time(seconds)}")


if __name__ == "__main__":
    main()
