#!/usr/bin/env python3
"""preflight.py: can a report be built here? The report-writer runs this before it reads any data.

    python3 -I preflight.py          silent, exit 0: build.py, check.py, node and a playwright with its browser are there
                                     else one line `blocked: <what to run>` on stdout, exit 1

Playwright is looked up by cards.mjs itself (`node cards.mjs --find`), so this never disagrees with the build.
$REPORT_WRITER_HOME overrides the folder holding build.py and cards.mjs (default: this file's folder); check.py is
../evals/report-writer/check.py beside it.
"""

import os
import shutil
import subprocess
import sys

HERE = os.environ.get("REPORT_WRITER_HOME") or os.path.dirname(os.path.abspath(__file__))


def blocked(what):
    print("blocked: " + " ".join(what.split()))
    sys.exit(1)


def main():
    cards = os.path.join(HERE, "cards.mjs")
    need = [os.path.join(HERE, "build.py"), cards, os.path.join(HERE, "..", "evals", "report-writer", "check.py")]
    missing = [os.path.normpath(path) for path in need if not os.path.isfile(path)]
    if missing:
        blocked(f"rerun claude-config's install.sh; missing {', '.join(missing)}")
    if not shutil.which("node"):
        blocked("install Node.js so `node` is on PATH (the cards are drawn by cards.mjs)")
    try:
        found = subprocess.run(
            ["node", cards, "--find"], capture_output=True, text=True, encoding="utf-8", timeout=60, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as ex:
        blocked(f"`node {cards} --find` did not run ({ex.__class__.__name__}); fix node and rerun")
    if found.returncode != 0:
        _, told, install = found.stderr.partition("install it:")
        if not told:
            sys.stderr.write(found.stderr)
        blocked(install if told else "npm i -g playwright && npx playwright install chromium")


if __name__ == "__main__":
    main()
