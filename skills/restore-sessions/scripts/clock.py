"""Times: read by `date -d` or, where date cannot (macOS), in the forms the scripts write; shown in the machine's zone.

As a program, `clock.py <time>` prints that time in seconds since 1970, or nothing and exit 1.
"""

import subprocess
import sys
import time

HOUR = 3600
DAY_AND_TIME = "%a %Y-%m-%d %H:%M:%S %Z"
# what `date -d` need not be asked for: the form above, and what a user's words are turned into
FORMS = (DAY_AND_TIME, "%a %Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S %Z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M")


def read_form(text):
    """Seconds since 1970 of a time in one of FORMS, or None."""
    for form in FORMS:
        try:
            return int(time.mktime(time.strptime(text, form)))
        except ValueError:
            continue
    return None


def read_time(text):
    """Seconds since 1970 of anything `date -d` or read_form() reads, or None."""
    done = subprocess.run(["date", "-d", text, "+%s"], check=False, capture_output=True, text=True)
    if done.returncode == 0:
        return int(done.stdout)
    seconds = read_form(text)
    if seconds is None:
        print(f"cannot read the time '{text}'", file=sys.stderr)
    return seconds


def show_time(seconds):
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(seconds))


def show_day_and_time(seconds):
    return time.strftime(DAY_AND_TIME, time.localtime(seconds))


if __name__ == "__main__":
    found = read_time(sys.argv[1])
    if found is None:
        sys.exit(1)
    print(found)
