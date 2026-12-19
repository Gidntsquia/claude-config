"""Ending a pane in an orderly way, and taking over the panes a project already has."""

import os
import time
from collections.abc import Callable
from typing import NamedTuple

from folders import project_name
from panes import is_pet_window, last_line, list_panes, mention, window_panes
from processes import only_shell_runs
from project_panes import by_activity, project_panes
from settings import PET_HOME, log
from tmux import default_shell, pane_alive, pane_by_id, press, test_fail, tm, type_line

CLOSE_GRACE = float(os.environ.get("ASSISTANT_CLOSE_GRACE") or 5)  # seconds a pane gets to end by itself


class Takeover(NamedTuple):
    slot: dict | None  # the pane that was reset for the new agent, as it was before
    replaced: list[str]  # a line per pane that was ended
    losses: list[str]  # the reply's clause per live run that was cut off
    stuck: str  # the pane that would not close; '' when all went


def takeover(folder: str, keep: str = "") -> Takeover:
    """End every agent pane of the project but `keep`: a project has one. Without `keep` the most recently active
    pane is reset in its place and becomes the slot for the new agent."""
    panes = list_panes()
    ending = by_activity([p for p in project_panes(panes, folder) if p["id"] != keep])
    slot = ending[-1] if ending and not keep else None
    replaced, losses, stuck = [], [], ""
    for pane in ending:
        route, ended = end_pane(pane, reset=pane is slot or in_full_window(pane, panes))
        replaced.append(f"{cut_off_line(pane)}; {route}")
        losses += loss_clauses(pane)
        if not ended:
            stuck = mention(pane)
    if ending:
        log.info("takeover %s: %d replaced, stuck %r", folder, len(replaced), stuck)
    return Takeover(None if stuck else slot, replaced, losses, stuck)


def in_full_window(pane: dict, panes: list[dict]) -> bool:
    """True where closing the pane must leave an idle shell: in a pet window, which keeps its four quarters"""
    session, window = pane["session"], pane["window"]
    return is_pet_window(panes, session, window) and len(window_panes(panes, session, window)) <= 4


def end_pane(pane: dict, reset: bool) -> tuple[str, bool]:
    """close the pane, or with `reset` turn it into an idle shell: (how it went, whether it is so now)"""
    if test_fail("ASSISTANT_TEST_UNCLOSABLE", pane["id"]):
        return f"still {pane['state']} (did not close)", False
    route = graceful_close(pane, reset)
    ended = became_shell(pane) if reset else not pane_alive(pane["id"])
    return f"{'reset' if reset else 'closed'} ({route})", ended


def became_shell(pane: dict) -> bool:
    """wait for the idle shell: a login shell takes a moment to print its prompt"""

    def is_idle_shell() -> bool:
        now = next((p for p in list_panes(pane["session"]) if p["id"] == pane["id"]), None)
        return bool(now and now["state"] == "idle-bash")

    return _wait(is_idle_shell, time.monotonic() + 3, every=0.25)


def graceful_close(pane: dict, reset: bool) -> str:
    """End what runs in the pane, whoever started it: Claude gets `/exit`, so that it finishes its transcript, and
    another program Ctrl-C. Then the shell gets `exit`, or with `reset` a fresh shell at ~ takes its place under the
    same %id. A pane still busy after CLOSE_GRACE seconds is killed. Returns 'exit' or 'killed after N s'."""
    pane_id = pane["id"]
    row = pane_by_id(pane_id)
    shell_pid = row["pane_pid"] if row else ""
    deadline = time.monotonic() + CLOSE_GRACE
    ended = True
    if reset:
        # a pane whose only process is Claude, with no shell behind it, would vanish on /exit
        tm("set-option", "-p", "-t", pane_id, "remain-on-exit", "on")
    if pane["process"] == "claude":
        exit_claude(pane_id)
        ended = _wait(lambda: _program_left(pane_id, shell_pid), deadline)
    elif pane["state"] != "idle-bash" and not only_shell_runs(shell_pid):
        press(pane_id, "C-c")
        ended = _wait(lambda: _program_left(pane_id, shell_pid), deadline, every=0.25)
    if not reset and ended and pane_alive(pane_id):
        press(pane_id, "C-u")
        type_line(pane_id, "exit")
        ended = _wait(lambda: not pane_alive(pane_id), deadline)
    if pane_alive(pane_id):
        if reset:
            _reset_pane(pane_id)
        else:
            tm("kill-pane", "-t", pane_id)
    return "exit" if ended else f"killed after {int(CLOSE_GRACE)} s"


def exit_claude(pane_id: str) -> None:
    press(pane_id, "Escape", "C-u")
    type_line(pane_id, "/exit")


def _program_left(pane_id: str, shell_pid: str) -> bool:
    row = pane_by_id(pane_id)
    return row is None or row["dead"] or only_shell_runs(shell_pid)


def _wait(condition: Callable[[], bool], deadline: float, every: float = 0.5) -> bool:
    while time.monotonic() < deadline:
        time.sleep(every)
        if condition():
            return True
    return False


def _reset_pane(pane_id: str) -> None:
    """an idle shell at ~ in the pane, which keeps its %id; without an explicit command tmux would start the pane's
    original one again, the agent"""
    tm("respawn-pane", "-k", "-c", PET_HOME, "-t", pane_id, default_shell())
    tm("set-option", "-p", "-t", pane_id, "-u", "remain-on-exit")
    tm("clear-history", "-t", pane_id)
    time.sleep(0.3)


def loss_clauses(pane: dict) -> list[str]:
    """the reply's clause when live work was ended; none for a pane that was finished or idle"""
    who = f"{project_name(pane['cwd'])}'s {pane['agent'] or 'agent'}"
    if pane["state"] == "running":
        last = last_line(pane, 90)
        return [f"{who} was cut off mid-run{f' at "{last}"' if last else ''}; its transcript can be resumed"]
    if pane["state"] in ("waiting", "trust"):
        question = pane["question"].strip()[:90]
        prompt = f'"{question}"' if question else "a prompt"
        return [f"{who} was closed while it waited on {prompt}; its transcript can be resumed"]
    return []


def cut_off_line(pane: dict) -> str:
    """what the pane held, for the result's `replaced` and `took`"""
    line = f"{mention(pane)} {pane['agent'] or 'claude'} {pane['state']}"
    if pane["why"]:
        line += f" ({pane['why']})"
    if pane["state"] in ("waiting", "trust") and pane["question"]:
        line += f"; was on the menu {pane['question']!r}" + (f" {pane['options']}" if pane["options"] else "")
    reopen = f"transcript resumable (reopen {project_name(pane['cwd'])})"
    return f"{line}; last line: {last_line(pane, 160)}; {reopen}"
