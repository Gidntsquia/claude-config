#!/usr/bin/env python3
"""The steps of an unattended run, one subcommand and one status line each; autopilot.sh starts it and lists them.

Env: AUTOPILOT_HOME (the worktrees' place, default ~/.claude/autopilot), AUTOPILOT_CLAUDE (the claude binary),
AUTOPILOT_CLAUDE_FLAGS (extra claude flags), AUTOPILOT_STALL_MIN (15), AUTOPILOT_POLL (5 s), AUTOPILOT_PHONE_SHOT,
AUTOPILOT_RESET_IN (seconds until the usage reset, for the tests), AUTOPILOT_RUN_AGENT (run-agent.sh).
"""

import argparse
import importlib
import sys

from autopilot_lib.files import GitFailed, Refused, read
from autopilot_lib.settings import ROUNDS_CAP, SESSION_USD, SH


WHICH = ("which", {})
RESTART = ("--restart", {"action": "store_true"})
# subcommand: (its module in autopilot_lib, its function, its options beside --run)
COMMANDS = {
    "init": ("director", "init", [("--from", {"dest": "from_run", "default": ""})]),
    "validate": ("director", "validate", []),
    "try": ("director", "try_checks", []),
    "start": (
        "director",
        "start",
        [
            ("--builders", {"type": int, "default": 3}),
            ("--stall-min", {"type": float, "default": 0}),
            ("--session-usd", {"type": float, "default": SESSION_USD}),
            ("--rounds", {"type": int, "default": ROUNDS_CAP}),
        ],
    ),
    "worktrees": ("orchestrator", "worktrees", []),
    "launch": ("orchestrator", "launch", [WHICH, RESTART]),
    "directions": ("orchestrator", "directions", [RESTART]),
    "check": ("orchestrator", "check", [WHICH, RESTART]),
    "drop": ("orchestrator", "drop", [WHICH]),
    "status": ("orchestrator", "status", []),
    "wait": ("orchestrator", "wait", [("--minutes", {"type": float, "default": 8})]),
    "judge": ("orchestrator", "judge", [RESTART]),
    "merge": ("ending", "merge", [RESTART]),
    "round": ("orchestrator", "next_round_of_phase", []),
    "phase": ("orchestrator", "next_phase", []),
    "report": ("report", "report", [("--against", {"default": ""})]),
    "cleanup": ("ending", "cleanup", []),
    "self-check": ("building", "self_check", []),
    "finish": ("building", "finish", [("--what", {"default": ""}), ("--start", {"default": ""})]),
    "gallery": ("ending", "gallery", [RESTART]),
    "evaluator": ("ending", "evaluator", []),
    "assume": ("building", "assume", [("text", {}), ("--not-done", {"action": "store_true"})]),
}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse(sys.argv[1:])
    # only the subcommand's own module is loaded: a run starts this file some sixty times
    module, function = args.does
    try:
        line = getattr(importlib.import_module(f"autopilot_lib.{module}"), function)(args)
    except Refused as refusal:
        end(refusal, 1)
    except (GitFailed, OSError) as error:
        end(f"{args.cmd}: failed: {error}", 1)
    end(line)


def end(line, code=0):
    """print the one status line and leave"""
    if line:
        print(" ".join(str(line).split()), flush=True)
    sys.exit(code)


def parse(words):
    parser = argparse.ArgumentParser(prog="autopilot.sh")
    commands = parser.add_subparsers(dest="cmd")
    for name, (module, function, options) in COMMANDS.items():
        command = commands.add_parser(name)
        command.set_defaults(does=(module, function))
        command.add_argument("--run", default="")
        for option, kinds in options:
            command.add_argument(option, **kinds)
    job = commands.add_parser("_job")  # what a detached job of a run starts with
    job.set_defaults(does=("work", "run_job"))
    for name in ("rundir", "job", "round", "attempt"):
        job.add_argument(name)

    if words and not words[0].startswith("-") and words[0] not in commands.choices:
        end(f"unknown subcommand: {words[0]}", 1)
    args = parser.parse_args(words)
    if not args.cmd:
        end(usage(), 2)
    return args


def usage():
    """the comment at the top of autopilot.sh"""
    return read(SH).split("\n", 1)[1].split("\nhere=")[0]


if __name__ == "__main__":
    main()
