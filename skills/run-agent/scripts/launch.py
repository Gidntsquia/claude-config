#!/usr/bin/env python3
"""The /run-agent line from the words typed to the run started.

launch.py relaunch <line>               /run-agent: start it, or open the confirm session that asks first
launch.py step [--here] <line | answer> what that session does next (confirm.py); --here: it has its own window
launch.py hook                          UserPromptExpansion: a typed /run-agent as relaunch, with no model turn
launch.py cli <words...>                bin/run-agent: relaunch in a terminal, which asks there (terminal.py)
launch.py group [--here] <line>         several runs joined by a lone `+` or `;` (group.py)
launch.py next <agent> [<prompt>]       the two lines an agent ends with (next_step.py)
"""

import json
import subprocess
import sys

from caller import agent_calls, environ_with_pane
from calls import RUN_AGENT, in_tmux, run_args, start
from confirm import open_confirm, step
from decide import IGNORED, Ask, Say, decide, decide_group, split_runs
from group import start_group
from next_step import print_next

from terminal import cli


def relaunch(line):
    lines = split_runs(line)
    group = len(lines) > 1
    from_agent = agent_calls()
    if from_agent and group:
        print(IGNORED)
        return 2
    now = decide_group(lines) if group else decide(line)
    if isinstance(now, Say):
        print(now.text)
        return now.code
    if from_agent and any(run.get("target_ignored") for run in now.runs):
        print(IGNORED)
    if group and not (isinstance(now, Ask) and in_tmux()):
        return start_group(now.runs)
    if not isinstance(now, Ask):
        return start(now.runs[0])
    if in_tmux():
        return open_confirm(line, now)
    if now.kind == "confirm" and now.runs[0]["at"] == "":  # nothing can start here: this prints the command to run
        return subprocess.run([RUN_AGENT, *run_args(now.runs[0])], check=False).returncode
    print(f"not inside tmux; run this in a terminal instead: run-agent {line}")
    return 1


def run_group(line, here):
    if agent_calls():
        print(IGNORED)
        return 2
    now = decide_group(split_runs(line))
    if isinstance(now, Say):
        print(now.text)
        return now.code
    return start_group(now.runs, here)


def hook():
    """Reads the hook's JSON, runs the line and gives its output as the reason the prompt goes no further."""
    line = json.load(sys.stdin).get("command_args") or ""
    env = environ_with_pane(("TMUX", "TMUX_PANE", "PATH", "SHELL", "HOME"))
    env["RUN_AGENT_HUMAN"] = "1"  # typed by a person, even inside an agent's session
    r = subprocess.run([RUN_AGENT, "--relaunch", line.strip()], check=False, capture_output=True, text=True, env=env)
    text = (r.stdout + r.stderr).strip() or (f"exit {r.returncode}" if r.returncode else "done")
    expansion = {"hookEventName": "UserPromptExpansion", "suppressOriginalPrompt": True}
    print(json.dumps({"decision": "block", "reason": text, "hookSpecificOutput": expansion}))
    return 0


def main(argv):
    mode, rest = (argv[0], argv[1:]) if argv else ("", [])
    if mode == "hook":
        return hook()
    if mode == "cli":
        return cli(rest)
    if mode == "next":
        return print_next(*rest)
    if mode == "relaunch":
        return relaunch(" ".join(rest))
    here = rest[:1] == ["--here"]
    line = " ".join(rest[here:])
    if mode == "group":
        return run_group(line, here)
    if mode == "step":
        print(step(line, here))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
