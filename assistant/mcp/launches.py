"""launches.tsv: what was started where, one line per launch or typed `/run-agent` line."""

import os
import re
from typing import NamedTuple

from folders import same_dir
from settings import HOME, LOG_TSV, flag_value, log
from times import now_et
from transcripts import latest_transcript

MODEL_WORD = re.compile(r"\b(opus|sonnet|haiku|fable|claude-[\w.-]+)\b")
EFFORT_WORD = re.compile(r"\b(low|medium|high|xhigh|max)\b")
MODEL_FLAG = re.compile(r"--model[ =]['\"]?([\w.\[\]-]+)")
EFFORT_FLAG = re.compile(r"--effort[ =]['\"]?(\w+)")
CLAUDE_COMMAND = re.compile(r"claude --agent (\S+)(.*)")
RUN_AGENT_LINE = re.compile(r"\s*/run-agent\s+([\w.-]+)(.*)")
QUOTED = re.compile(r"\"[^\"]*\"|'[^']*'")


class Launch(NamedTuple):
    time: str  # US Eastern
    pane_id: str
    agent: str
    folder: str
    command: str
    held: str = ""  # what the pane was just before

    def started(self) -> tuple[str, str, str]:
        """(agent, model, effort) the command names, each '' when it does not say"""
        command = CLAUDE_COMMAND.search(self.command)
        if command:
            agent, rest = command.group(1).strip("'\""), command.group(2)
            return agent, _first_group(MODEL_FLAG, rest), _first_group(EFFORT_FLAG, rest)
        line = RUN_AGENT_LINE.match(self.command)
        if line:
            rest = QUOTED.sub(" ", line.group(2))  # a quoted prompt may hold the words high or max
            return line.group(1), _first_group(MODEL_WORD, rest), _first_group(EFFORT_WORD, rest)
        return "", "", ""


def log_launch(pane_id: str, agent: str, folder: str, command: str, held: str = "") -> None:
    columns = [now_et(), pane_id, agent, folder, _one_cell(command)] + ([_one_cell(held)] if held else [])
    try:
        os.makedirs(os.path.dirname(LOG_TSV), exist_ok=True)
        with open(LOG_TSV, "a", encoding="utf-8") as f:
            f.write("\t".join(columns) + "\n")
    except OSError as e:
        log.warning("launches.tsv: %s", e)


def read_launches(folder: str = "") -> list[Launch]:
    """every row, or those of one project folder, oldest first"""
    try:
        with open(LOG_TSV, encoding="utf-8") as f:
            rows = [line.rstrip("\n").split("\t") for line in f]
    except OSError:
        return []  # nothing was launched yet
    launches = [Launch(*row[:6]) for row in rows if len(row) >= 5]
    return [x for x in launches if not folder or same_dir(x.folder, folder)]


def launch_held() -> dict[str, str]:
    """pane id → `<time> <agent> for <project> went into <held>` from the newest row that recorded it"""
    return {
        x.pane_id: f"{x.time}: {x.agent} for {os.path.basename(x.folder)} went into {x.held}"[:300]
        for x in read_launches()[-400:]
        if x.held.strip()
    }


def agent_model(agent: str, folder: str, flags: list[str]) -> str:
    """the model a start will use: its flag, else the `model:` line of the agent's file, the project's before the user's"""
    named = flag_value(flags, "--model", "-m")
    if named:
        return named
    for root in (folder, HOME):
        try:
            with open(os.path.join(root, ".claude", "agents", agent + ".md"), encoding="utf-8") as f:
                line = next((line for line in f if line.startswith("model:")), "")
        except OSError:
            continue
        if line:
            return line.split(":", 1)[1].strip().strip("'\"")
    return ""


def last_model(agent: str, folder: str, transcript: bool = True) -> tuple[str, str, str]:
    """(model, effort, source) of the project's last launch of `agent`, else the model of its newest transcript when
    that is the agent's; ('', '', '') when neither says"""
    for launch in reversed(read_launches(folder)):
        started, model, effort = launch.started()
        if started == agent:
            return model, effort, "launches.tsv"
    newest = latest_transcript(folder) if transcript else None
    if newest and newest["agent"] == agent and newest["model"]:
        return newest["model"], "", "its newest transcript"
    return "", "", ""


def _first_group(pattern: re.Pattern, text: str) -> str:
    m = pattern.search(text)
    return m.group(1) if m else ""


def _one_cell(text: str) -> str:
    return text.replace("\t", " ").replace("\n", "⏎")
