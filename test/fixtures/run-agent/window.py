"""window.py <folder> <usage file> <seconds>   when the usage window of test/tmux.bats ends, for panes_window.

Prints the time now and the window's end R, both as whole epoch seconds. Writes <folder>/R (R, and R as the file's own
time, so that `[ x -ot R ]` says whether x was written before the window ended), the usage API's answer with that reset
to <usage file>, the answer once the API has moved on to the next window to <folder>/moved.json, and one whose window
ends in ten minutes to <folder>/usage-hand.json.
With "" for <seconds>, R is LEAST seconds away and TIMES the seconds since <folder>/repo was made, at most MOST: what was
made there since is some ten program starts, so its seconds say how busy the machine is at this moment (the load average
lags by minutes). Scheduling both runs took 1.3 to 1.8 s where that took 0.14 to 0.31 (2026-12-29, beside Godot).
"""

import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

LEAST, MOST, TIMES = 1.5, 8.0, 4


def answer(path: Path, at: int) -> None:
    resets_at = datetime.fromtimestamp(at, timezone.utc).isoformat()
    path.write_text(json.dumps({"five_hour": {"utilization": 1.0, "resets_at": resets_at}}) + "\n", encoding="utf-8")


def main() -> None:
    top, usage = Path(sys.argv[1]), Path(sys.argv[2])
    now = time.time()
    if sys.argv[3]:
        seconds = float(sys.argv[3])
    else:
        made = (top / "repo").stat()
        seconds = min(MOST, LEAST + TIMES * (now - getattr(made, "st_birthtime", made.st_mtime)))
    end = math.ceil(now + seconds)
    (top / "R").write_text(f"{end}\n", encoding="utf-8")
    os.utime(top / "R", (end, end))
    answer(usage, end)
    answer(top / "moved.json", end + 18000)
    answer(top / "usage-hand.json", int(now) + 600)
    print(int(now), end)


if __name__ == "__main__":
    main()
