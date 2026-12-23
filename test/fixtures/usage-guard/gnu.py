"""The forms of GNU `date -d`, `date +%N` and `touch -d` that hooks/usage-guard/test.sh uses, for gnu.bash on a Mac.

usage: gnu.py date [-u] [-d <time>] +<format> | gnu.py touch -d <time> <file>...
"""

import os
import re
import sys
import time
from datetime import datetime, timedelta


def moment(text):
    """The time that text names: @<seconds>, a day with or without a clock time, or a distance from now."""
    if text.startswith("@"):
        return float(text[1:])
    now = datetime.now()
    if text == "yesterday":
        return (now - timedelta(days=1)).timestamp()
    day = re.match(r"\d{4}-\d\d-\d\d( \d\d:\d\d)?", text)
    start = datetime.fromisoformat(day.group()) if day else now
    distance = re.fullmatch(r" ?([+-]?)(\d+) (day|hour|minute|second)s?( ago)?", text[day.end() if day else 0 :])
    if distance:
        sign, count, unit, ago = distance.groups()
        step = timedelta(**{f"{unit}s": int(count)})
        start = start - step if sign == "-" or ago else start + step
    elif not day or day.end() != len(text):
        sys.exit(f"gnu.py: no such form: {text}")
    return start.timestamp()


def date(args):
    in_utc = "-u" in args
    at = moment(args[args.index("-d") + 1]) if "-d" in args else time.time()
    form = args[-1][1:].replace("%s", str(int(at))).replace("%N", f"{time.time_ns() % 10**9:09d}")
    print(time.strftime(form, time.gmtime(at) if in_utc else time.localtime(at)))


def touch(args):
    at = moment(args[1])
    for path in args[2:]:
        os.utime(path, (at, at))


if __name__ == "__main__":
    {"date": date, "touch": touch}[sys.argv[1]](sys.argv[2:])
