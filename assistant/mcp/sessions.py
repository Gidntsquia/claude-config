"""What Claude Code itself says about its live sessions, laid over what the screen shows."""

import json
import os
import re
import shutil
import subprocess
import time

from menus import is_judgement
from settings import HOME
from tmux import claude_env

CACHE_SECONDS = 2  # one tool call lists the panes many times
SESSIONS_CACHE: dict = {"t": -10.0, "v": None}
SESSION_NAME = re.compile(r"^(\w[\w-]*):\s.*?(?:\((\w[\w.-]*)\))?\s*$")  # `worker: my project (opus)`


def claude_sessions() -> list[dict] | None:
    """the live sessions as `claude agents --json` lists them (pid, cwd, status busy | waiting | idle, waitingFor);
    None when the command is missing or fails: the screen alone is read then"""
    if time.monotonic() - SESSIONS_CACHE["t"] >= CACHE_SECONDS:
        SESSIONS_CACHE.update(t=time.monotonic(), v=_ask_claude())
    return SESSIONS_CACHE["v"]


def _ask_claude() -> list[dict] | None:
    env = claude_env()
    claude = (
        os.environ.get("ASSISTANT_CLAUDE_BIN")
        or shutil.which("claude", path=env.get("PATH"))
        or os.path.join(HOME, ".local", "bin", "claude")
    )
    try:
        out = subprocess.run(
            [claude, "agents", "--json"],
            check=True,
            capture_output=True,
            text=True,
            timeout=8,
            env=env,
            stdin=subprocess.DEVNULL,
        ).stdout
        listed = json.loads(out)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    return [x for x in listed if isinstance(x, dict)] if isinstance(listed, list) else None


def apply_session(pane: dict, sessions: list[dict] | None) -> None:
    """Take the pane's state from the session whose pid runs under it and whose cwd is the pane's. With no such
    session the state read from the screen stays and `state_source` is "screen"."""
    session = None if pane["state"] == "pet" else _session_of(pane, sessions or [])
    state = _state(str(session.get("status") or ""), pane) if session else ""
    if not session or not state:
        return
    if state == "running" and pane["state"] != "running":
        pane["why"] = ""
    waiting_for = str(session.get("waitingFor") or "")
    pane.update(state=state, state_source="claude", waiting_for=waiting_for, process="claude")
    name = SESSION_NAME.match(str(session.get("name") or ""))
    if name:
        pane["agent"] = pane["agent"] or name.group(1)
        pane["model"] = pane["model"] or name.group(2) or ""
    if state == "waiting":
        pane["question_kind"] = pane["question_kind"] or (
            "permission" if "permission" in waiting_for.lower() else "menu"
        )
        pane["judgement"] = is_judgement(pane["question_kind"], pane["question"], pane["options"], pane["agent"])


def _session_of(pane: dict, sessions: list[dict]) -> dict | None:
    cwd = os.path.realpath(pane["cwd"])
    for session in sessions:
        if str(session.get("pid", "")) in pane["_pids"] and os.path.realpath(str(session.get("cwd") or "")) == cwd:
            return session
    return None


def _state(status: str, pane: dict) -> str:
    """Claude Code's word in the pane's terms. It says `idle` for every ended turn, so the screen tells which kind."""
    on_screen = pane["state"]
    if status == "busy":
        return "running"
    if status == "waiting":
        return "trust" if on_screen == "trust" else "waiting"
    if status == "idle":
        in_background = on_screen == "running" and pane["why"]
        return on_screen if on_screen in ("done", "idle", "error") or in_background else "idle"
    return ""
