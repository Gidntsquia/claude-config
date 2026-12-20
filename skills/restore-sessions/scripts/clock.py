"""Times: read by `date -d`, shown in the machine's zone."""

import subprocess
import time

HOUR = 3600


def read_time(text):
    """Seconds since 1970 of anything `date -d` reads, or None (date says why on stderr)."""
    done = subprocess.run(["date", "-d", text, "+%s"], check=False, stdout=subprocess.PIPE, text=True)
    return int(done.stdout) if done.returncode == 0 else None


def show_time(seconds):
    return time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(seconds))
