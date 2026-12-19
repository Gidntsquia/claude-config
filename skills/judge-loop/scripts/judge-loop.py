#!/usr/bin/env python3
"""A build-judge-keep-best loop for a project whose plans/PLAN.md has a `## Judged loop` section.

    judge-loop.py check                         judge the anchors in plans/loop/anchors/ (judge mode) or try the
                                                metric and the guard (number mode); a clean check freezes the prompts
    judge-loop.py baseline                      score the kept best (HEAD); the time limit counts from here
    judge-loop.py cand K "<fault>" "<change>"   the working tree is candidate K (1-3) of this round: commit it on
                                                branch loop/r<N>-c<K>, run Capture, return to the kept best
    judge-loop.py round                         score the round's three candidates; keep the lowest if it beats the
                                                kept best and the guard passes, else git stays on the kept best
    judge-loop.py history                       every scored row into plans/loop/history.md, best last
    judge-loop.py status                        the round, the kept best, the time used
    judge-loop.py page                          plans/loop/page.html, a page per round for a person to read

Every subcommand prints one line and keeps its files under the project's plans/loop/. Exit 0 when it did its work, 1
when it could not, 2 for a wrong call and for a section that is missing or cannot be used. ../SKILL.md explains the
section's lines and the order of the subcommands.
"""

import argparse
import importlib
import sys
import traceback

from judged_loop.files import Stop, one_line
from judged_loop.loop import Loop
from judged_loop.section import Refused

USAGE = (
    'usage: judge-loop.py check | baseline | cand <1-3> "<fault>" "<change>" | round | history | status | page'
)
# subcommand: module, loaded only for it, and its function
COMMANDS = {
    "check": ("check", "check"),
    "baseline": ("kept", "baseline"),
    "cand": ("rounds", "add_candidate"),
    "round": ("rounds", "run_round"),
    "history": ("status", "history"),
    "status": ("status", "status"),
    "page": ("page", "write_page"),
}


class OneLineParser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop(USAGE, 2)


def parse_args(words):
    parser = OneLineParser(add_help=False)
    subcommands = parser.add_subparsers(dest="command", required=True)
    for name in COMMANDS:
        subcommand = subcommands.add_parser(name, add_help=False)
        if name == "cand":
            subcommand.add_argument("number", type=int, choices=(1, 2, 3))
            subcommand.add_argument("fault")
            subcommand.add_argument("change")
    return vars(parser.parse_args(words))


def main():
    words = sys.argv[1:]
    if not words or words[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    try:
        loop = Loop()
        args = parse_args(words)
        module, function = COMMANDS[args.pop("command")]
        line = getattr(importlib.import_module(f"judged_loop.{module}"), function)(loop, **args)
    except Refused as e:
        print(e, file=sys.stderr)
        return 2
    except Stop as e:
        print(one_line(e.line))
        return e.code
    except Exception as e:  # noqa: BLE001 - the worker reads one line, also when the program itself is at fault
        traceback.print_exc()
        print(f"error: {type(e).__name__}: {one_line(str(e))[:300]}")
        return 1
    print(one_line(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
