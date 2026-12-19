#!/usr/bin/env python3
"""Who calls run-agent: the claude process above this one, its agent and its environment.

caller.py   prints the agent whose session makes this call, nothing for a person
"""

import os

import proc

TEST = os.environ.get("RUN_AGENT_TEST") == "1"
AGENTS = ("planner", "worker", "evaluator", "helper")


def claude_argv():
    """The arguments of the nearest claude above this process. In a test only a claude the test started counts."""
    return proc.parent_claude(test=TEST)[1]


def claude_environ():
    """Its environment, {} when unknown."""
    if TEST:  # the session that runs the test is not the test's to replace
        return {}
    pid, _ = proc.parent_claude()
    entries = (proc.environ(pid) if pid else None) or []
    return dict(entry.decode(errors="replace").split("=", 1) for entry in entries if b"=" in entry)


def environ_with_pane(names=("TMUX", "TMUX_PANE")):
    """This process's environment, with what of <names> it lacks taken from the claude above it: a hook or an MCP
    server may be started without the pane and PATH of the session it serves."""
    env, parent = dict(os.environ), claude_environ()
    env.update({name: parent[name] for name in names if parent.get(name) and not env.get(name)})
    return env


def flag_value(argv, *flags):
    return next((value for flag, value in zip(argv, argv[1:]) if flag in flags), "")


def from_agent():
    """The agent whose session makes this call, "" for a person."""
    if os.environ.get("RUN_AGENT_HUMAN"):
        return ""
    if os.environ.get("RUN_AGENT_FROM"):
        return os.environ["RUN_AGENT_FROM"]
    argv = claude_argv()
    name, colon, _ = flag_value(argv, "--name", "-n").partition(":")
    return flag_value(argv, "--agent") or (name if colon and name in AGENTS else "")


def agent_calls():
    """Is an agent session calling? Then every line parsed from here on drops its split and window words."""
    if from_agent():
        os.environ["RUN_AGENT_IGNORE_TARGET"] = "1"
        return True
    return False


if __name__ == "__main__":
    print(from_agent())
