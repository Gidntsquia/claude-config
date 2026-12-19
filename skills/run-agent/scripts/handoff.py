#!/usr/bin/env python3
"""The worker's usage-limit handoff, for run-agent.sh --handoff.

handoff.py <start folder> <what to do by hand> <run-agent.sh arguments...> -- <claude flags...>   < the note's text

Schedules the run after the usage window, adds a "Stopped at usage limit" section to <start folder>/plans/WORKER_NOTES.md
and commits the changes to files git already tracks. A new file may be build output, which this cannot tell, so it is
only named. It makes no repo and no ignore rules: the worker does at its start, as it knows the project's stack.
"""

import os
import re
import subprocess
import sys
import time
from datetime import datetime
from typing import NamedTuple

from calls import RUN_AGENT
from clock import fmt_et, zone
from startdir import banned

NOTE = "plans/WORKER_NOTES.md"
ALL_BUT_PLANS = ["--", ".", ":(exclude)plans"]
AFTER_WINDOW = ["--at", "0", "--at-text", "after window", "--window", "--need-tmux"]
TITLE_LENGTH = 72
NAMED_FILES = 10


class Changes(NamedTuple):
    no_repo: str = ""  # why nothing is committed here
    paths: tuple = ()
    tracked: bool = False
    new: tuple = ()


def git(*args):
    return subprocess.run(["git", *args], check=False, capture_output=True, text=True)


def schedule(arguments, by_hand):
    """Its `Relaunch: ` line. When scheduling fails the note and the commit are still made."""
    split = arguments.index("--")
    command = [RUN_AGENT, *arguments[:split], *AFTER_WINDOW, *arguments[split:]]
    r = subprocess.run(
        command, check=False, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    lines = r.stdout.splitlines()
    for line in lines:
        if line.startswith("Relaunch: "):
            return line
    return f"Relaunch: not scheduled — {lines[-1] if lines else 'no output from the scheduler'}; {by_hand}"


def changes(start):
    """What git says changed in the working folder, plans/ left out."""
    if banned(start):
        return Changes(no_repo=f" ({os.path.basename(start)} is never a commit target)")
    top = git("rev-parse", "--show-toplevel").stdout.strip()
    if not top or (top != start and banned(top)):
        return Changes(no_repo=" (the worker makes the repo at its start)")
    lines = git("status", "--porcelain", *ALL_BUT_PLANS).stdout.splitlines()
    new = tuple(line[3:] for line in lines if line.startswith("??"))
    return Changes(paths=tuple(line[3:] for line in lines), tracked=len(new) < len(lines), new=new)


def write_note(text, found, relaunch):
    left = "all files (no git repository)" if found.no_repo else ", ".join(found.new) or "none"
    now = time.time()
    section = [
        "",
        f"## Stopped at usage limit — {datetime.fromtimestamp(now, zone()):%Y-%m-%d} {fmt_et(now)}",
        *([text] if text else []),
        f"Uncommitted/dirty: {', '.join(found.paths) or 'none'}",
        f"Left uncommitted (new files): {left}",
        relaunch,
    ]
    os.makedirs("plans", exist_ok=True)
    with open(NOTE, "a", encoding="utf-8") as f:
        f.write("\n".join(section) + "\n")


def in_progress(text):
    """The first line of the text's In progress part."""
    _, _, after = f"\n{text}".partition("\nIn progress:")
    part, _, _ = after.partition("\nNext:")
    for n, line in enumerate(part.splitlines()):
        if line.strip():
            return line.strip() if n == 0 else re.sub(r"^[-*] ", "", line)
    return ""


def commit(text):
    """The new commit and its title, or that it failed."""
    doing = in_progress(text)
    title = f"WIP: stopped at usage limit — {doing or 'see WORKER_NOTES.md'}"
    if len(title) > TITLE_LENGTH:
        title = title[: TITLE_LENGTH - 1].rstrip() + "…"
    body = [
        *([doing] if doing else []),
        "Handoff written by run-agent.sh --handoff; plans/WORKER_NOTES.md has Done / In progress / Next.",
        "Co-Authored-By: Claude <noreply@anthropic.com>",
    ]
    message = ["-m", title, "-m", "\n\n".join(body)]
    for step in (["add", "-u", *ALL_BUT_PLANS], ["commit", "-q", *message, *ALL_BUT_PLANS]):
        r = git(*step)
        if r.returncode:
            print((r.stderr or r.stdout).rstrip("\n"), file=sys.stderr)
            return "failed (git commit refused the tracked changes)"
    return f"{git('rev-parse', '--short', 'HEAD').stdout.strip()} {title}"


def left_out(new):
    if not new:
        return ""
    more = f", and {len(new) - NAMED_FILES} more" if len(new) > NAMED_FILES else ""
    return f" — left uncommitted: {', '.join(new[:NAMED_FILES])}{more}"


def main(argv):
    start, by_hand, *arguments = argv
    relaunch = schedule(arguments, by_hand)
    text = "" if sys.stdin.isatty() else sys.stdin.read().rstrip("\n")
    os.chdir(start)
    found = changes(start)
    write_note(text, found, relaunch)
    print(f"Note: {NOTE}")
    if found.no_repo:
        print(f"Commit: no git{found.no_repo}")
    else:
        print(f"Commit: {commit(text) if found.tracked else 'nothing to commit'}{left_out(found.new)}")
    print(relaunch)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
