#!/usr/bin/env python3
"""Reopens the sessions a WSL/Windows stop ended, start to finish, and prints what the user reads.

stop-time.sh -> find-sessions.sh -> plan.sh -> apply.sh -> verify.sh, in ~/.cache/restore-sessions/<stamp>/.
With more than 8 sessions to reopen it changes nothing, prints them one a line and exits 4: ask, then run it again with
--yes. Exit 1: no stop time was found (it says why); ask for it. A correction that cannot be applied is one line at the
end; the rest is done all the same.
"""

import argparse
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from live_tmux import own_pane
from planned_pane import read_plan
from session_names import label

SCRIPTS = Path(__file__).resolve().parent
ASK_ABOVE = 8  # sessions
NO_STOP_TIME, ASK_FIRST = 1, 4


def parse_args():
    parser = argparse.ArgumentParser(
        prog="restore.sh", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--stop", metavar="TIME", default="", help="when WSL or Windows stopped, if the user said so")
    parser.add_argument("--fix", metavar="CORRECTION", action="append", default=[], help="see plan.sh --help")
    parser.add_argument("--only", action="store_true", help="reopen nothing but what --fix names")
    parser.add_argument("--yes", action="store_true", help="the user has agreed to more than 8 sessions")
    parser.add_argument("--close-this-session", action="store_true", help="end the calling Claude after its last line")
    return parser.parse_args()


def run(script, *args, log=None):
    """One of the scripts beside this one. Its output goes to `log` (a file) or is returned with its exit code."""
    done = subprocess.run([SCRIPTS / script, *args], check=False, stdout=subprocess.PIPE, text=True)
    if log:
        log.write_text(done.stdout, encoding="utf-8")
    return done.returncode, done.stdout


def times(given):
    """{"stop": ..., "boot": ..., "prev": ...}, as far as they are known, and what went wrong."""
    code, found = run("stop-time.sh")
    known = dict(line.split("\t") for line in found.splitlines()) if code == 0 else {}
    if given:
        code, found = run("stop-time.sh", given)
        # the boot the user means may not be the one before this
        known = {"boot": known.get("boot", ""), **(dict([found.strip().split("\t")]) if code == 0 else {})}
    return known, found.strip()


def work_folder():
    folder = Path.home() / ".cache/restore-sessions" / time.strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    return folder


def ask_lines(rows):
    """One line a session, with the start of its id where two have the same name."""
    names = Counter(label(row) for row in rows)
    yield f"ask: {len(rows)} sessions were open. Reopen them?"
    yield from (f"{label(row)}{f' ({row.id[:8]})' if names[label(row)] > 1 else ''}" for row in rows)


def close_this_session():
    """Leaves a process behind that ends the calling Claude once its turn is over."""
    command = [sys.executable, "-I", str(SCRIPTS / "close_session.py"), os.environ.get("CLAUDE_PID", ""), own_pane()]
    quiet = subprocess.DEVNULL
    subprocess.Popen(command, stdin=quiet, stdout=quiet, stderr=quiet, start_new_session=True)


def main():
    args = parse_args()
    known, said = times(args.stop)
    if "stop" not in known:
        print(said)
        sys.exit(NO_STOP_TIME)
    folder = work_folder()
    since = ["--since", known["prev"]] if known.get("prev") else []
    code, _ = run("find-sessions.sh", known["stop"], *since, log=folder / "candidates.tsv")
    if code:
        sys.exit(code)
    fixes = [word for fix in args.fix for word in ("--fix", fix)]
    options = [*(["--boot", known["boot"]] if known.get("boot") else []), *(["--only"] if args.only else []), *fixes]
    code, planned = run("plan.sh", "--candidates", folder / "candidates.tsv", "--out", folder, *options)
    (folder / "plan.md").write_text(planned, encoding="utf-8")
    if code not in (0, 3):
        sys.exit(code)

    print(f"stop at {known['stop']}", flush=True)
    rows = [row for row in read_plan(folder / "plan.tsv") if row.role == "claude"]
    if len(rows) > ASK_ABOVE and not args.yes:
        print("\n".join(ask_lines(rows)))
        sys.exit(ASK_FIRST)
    if not rows and not args.only:
        print("nothing to reopen")
    run("apply.sh", folder, log=folder / "apply.txt")
    print(run("verify.sh", folder)[1], end="")
    if args.close_this_session:
        close_this_session()


if __name__ == "__main__":
    main()
