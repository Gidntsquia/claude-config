"""The `claude` command line of a launch: a fresh agent, or the project's last session reopened."""

import os
import re
import shlex
from typing import NamedTuple

from launches import agent_model, last_model
from settings import flag_value
from transcripts import latest_transcript

TAKE_A_DOT = ("worker", "evaluator", "helper")  # run-agent's default prompt for them; a planner starts without one
RESUMED_KEYS = ("id", "agent", "model", "last_time_et", "last_line", "transcript")


def is_agent_name(agent: str) -> bool:
    return bool(re.fullmatch(r"[\w.-]+", agent or ""))


class Command(NamedTuple):
    agent: str
    argv: list[str]
    prompt: str = ""
    resumed: dict = {}  # the transcript a reopened session continues
    reused: str = ""  # the model and effort taken over from the project's last launch, and where they were read

    @property
    def shown(self) -> str:
        return " ".join(map(shlex.quote, self.argv))


def fresh_command(agent: str, prompt: str, folder: str, flags: list[str]) -> Command:
    prompt = prompt or ("." if agent in TAKE_A_DOT else "")
    reused = ""
    if not flag_value(flags, "--model") and not flag_value(flags, "--effort"):
        model, effort, source = last_model(agent, folder)
        last_flags = (["--model", model] if model else []) + (["--effort", effort] if effort else [])
        if last_flags:
            flags = flags + last_flags
            reused = f"{' '.join(last_flags)} (from {source}: this project's last {agent})"
    argv = ["claude", "--agent", agent, *([prompt] if prompt else []), *flags]
    if not flag_value(flags, "--name", "-n"):
        model = agent_model(agent, folder, flags) or "default"
        argv += ["--name", f"{agent}: {os.path.basename(folder)} ({model})"]
    return Command(agent, argv, prompt, reused=reused)


def resume_command(agent: str, prompt: str, folder: str, flags: list[str]) -> Command | None:
    """None when the project has no interactive session to reopen"""
    last = latest_transcript(folder)
    if not last:
        return None
    agent = last["agent"] or agent
    argv = ["claude", "--resume", last["id"], "--agent", agent, *([prompt] if prompt else [])]
    if last["model"] and not flag_value(flags, "--model"):
        argv += ["--model", last["model"]]
    return Command(agent, argv + flags, prompt, resumed={key: last[key] for key in RESUMED_KEYS})


def keep_shell_after(command: Command) -> list[str]:
    """the command for a new pane: the agent, then an interactive shell, so that the pane outlives the agent"""
    script = 'printf "running: %s\\n" "$1"; RUN_AGENT_FROM= "${@:3}"; exec "$2"'
    return ["bash", "-c", script, "assistant", command.shown, os.environ.get("SHELL") or "bash", *command.argv]
