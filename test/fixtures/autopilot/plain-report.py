#!/usr/bin/env python3
"""plain-report.py <REPORT.md>: exit 1, printing each case, when a screen of an unattended run's report has no Answer
sentence under its title, a line under the Answer is not a sentence, or a builder, checker or criterion id is shown
(ids belong in the `<!-- src: ... -->` comment under a screen's text, which no screen shows)."""
import re
import sys

text, bad = open(sys.argv[1], encoding="utf-8").read(), []
parts = text.split("<!-- part -->")[1:]
for part in parts:
    lines = part.strip().splitlines()
    if not re.match(r"<!-- \d+ of \d+: .+", lines[0]) or not re.match(r"\*\*Answer:\*\* [A-Z0-9\"].+[.!?]$", lines[1] if len(lines) > 1 else ""):
        bad.append("no Answer sentence under the title: " + " / ".join(lines[:2]))
    for line in lines[2:]:
        if line.startswith(("<!-- src: ", "-->", "![")):
            continue
        if not re.match(r"- [A-Z0-9\"].+[.!?\"]$", line):
            bad.append("not a sentence: " + line)
    for line in lines:
        if not line.startswith("<!-- src: ") and re.search(r"\b[bkc][0-9]+\b", line):
            bad.append("an id is shown: " + line)
if not parts:
    bad.append("no screen")
print("\n".join(bad))
sys.exit(1 if bad else 0)
