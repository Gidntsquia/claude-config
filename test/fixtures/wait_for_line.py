"""wait_for_line.py <seconds> <file> [<regex>]   until a line of the file matches (or it has one at all): exit 0, or 1 when
the time is over. One process for the whole wait, where a loop of `grep` and `sleep` in a test started two a look."""

import re
import sys
import time
from pathlib import Path

end = time.monotonic() + float(sys.argv[1])
file = Path(sys.argv[2])
wanted = re.compile(sys.argv[3] if len(sys.argv) > 3 else "", re.M)
while True:
    try:
        text = file.read_text(encoding="utf-8", errors="replace")
    except OSError:
        text = ""
    if text and wanted.search(text):
        sys.exit(0)
    if time.monotonic() > end:
        sys.exit(1)
    time.sleep(0.02)
