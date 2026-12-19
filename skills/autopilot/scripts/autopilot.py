#!/usr/bin/env python3
"""autopilot.py: the steps of an unattended run, one subcommand each, one status line each (see autopilot.sh).

A run lives in <project>/plans/auto/<run-id>/: DIRECTIVE.md (with a `## Phase <n>` section per phase), criteria.json
(a `phase` on every criterion), state.json, directions/p<phase>/b<k>.md (builder k's Name: and Direction: for a phase), protected/ (check files
copied over a build before its checks), ASSUMED.md, NOTDONE.md, JUDGE.md, jobs/ (pid, done and wait files), logs/,
results/ (check output), checks/ (what each checker said), findings/ (b<k>.r<n>.json: the findings on a build, and
b<k>.r<n>.md: what builder k gets in the next round), checker-tests/p<phase>/ (tests the checkers wrote), judge/,
gallery/ (the app's real outputs on the kept build), report/. Worktrees are outside the project, under
$AUTOPILOT_HOME/wt/<project>-<run-id>/ (default ~/.claude/autopilot), so criteria and checks are never inside one.

A run goes phase by phase. In a round every builder builds the phase in a new session; when all have finished or
dropped out, each build's checks (phases 1 to p) run in a clean checkout, a checker reviews each build that passes
them, and a build is clean when it has no open finding. No clean build: the next round starts every builder on the
round's best build with its findings. A clean build: it is kept (a judge picks among two or more) and the next phase
starts every builder on it. After the last phase the kept build is branch auto/<run-id>/kept; `merge` runs only after
the report, on the user's yes.

Jobs (b<k> a builder, k<k> the checker of builder k, j the judge, m the merge, g the gallery) run detached in their own process
group and are known by their files, so an orchestrator that died loses nothing: `status` reads the files again.
Caps: every headless session gets `--max-budget-usd` (start --session-usd, default 6) and a phase has at most
start --rounds rounds (default 3); at that cap the run ends capped, unmerged. A single check command is stopped after
CHECK_TIMEOUT seconds and counts as failed, so one hung command cannot hold a run for ever.

Env: AUTOPILOT_HOME, AUTOPILOT_CLAUDE (the claude binary; tests use a stand-in), AUTOPILOT_CLAUDE_FLAGS (extra
claude flags), AUTOPILOT_STALL_MIN (15), AUTOPILOT_POLL (5 s), AUTOPILOT_PHONE_SHOT, AUTOPILOT_RESET_IN (tests:
seconds until the usage reset), AUTOPILOT_RUN_AGENT (run-agent.sh). Stdlib only.
"""

import argparse
import importlib
import sys

from autopilot_lib.files import GitFailed, Refused, read
from autopilot_lib.settings import ROUNDS_CAP, SESSION_USD, SH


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

    def add(name, module, function="", options=()):
        command = commands.add_parser(name)
        command.set_defaults(does=(module, function or name))
        command.add_argument("--run", default="")
        for option, kinds in options:
            command.add_argument(option, **kinds)

    which = ("which", {})
    restart = ("--restart", {"action": "store_true"})
    add("init", "director", options=[("--from", {"dest": "from_run", "default": ""})])
    add("validate", "director")
    add("try", "director", "try_checks")
    start = [
        ("--builders", {"type": int, "default": 3}),
        ("--stall-min", {"type": float, "default": 0}),
        ("--session-usd", {"type": float, "default": SESSION_USD}),
        ("--rounds", {"type": int, "default": ROUNDS_CAP}),
    ]
    add("start", "director", options=start)
    add("worktrees", "orchestrator")
    add("launch", "orchestrator", options=[which, restart])
    add("directions", "orchestrator", options=[restart])
    add("check", "orchestrator", options=[which, restart])
    add("drop", "orchestrator", options=[which])
    add("status", "orchestrator")
    add("wait", "orchestrator", options=[("--minutes", {"type": float, "default": 8})])
    add("judge", "orchestrator", options=[restart])
    add("merge", "ending", options=[restart])
    add("round", "orchestrator", "next_round_of_phase")
    add("phase", "orchestrator", "next_phase")
    add("report", "report", options=[("--against", {"default": ""})])
    add("cleanup", "ending")
    add("self-check", "building", "self_check")
    add("finish", "building", options=[("--what", {"default": ""}), ("--start", {"default": ""})])
    add("gallery", "ending", options=[restart])
    add("evaluator", "ending")
    add("assume", "building", options=[("text", {}), ("--not-done", {"action": "store_true"})])
    job = commands.add_parser("_job")
    job.set_defaults(does=("work", "run_job"))
    for name in ("rundir", "job", "round", "attempt"):
        job.add_argument(name)

    if words and not words[0].startswith("-") and words[0] not in commands.choices:
        end(f"unknown subcommand: {words[0]}", 1)
    args = parser.parse_args(words)
    if not args.cmd:
        usage = read(SH).split("\n", 1)[1].split("\nhere=")[0]
        end(usage, 2)
    return args


if __name__ == "__main__":
    main()
