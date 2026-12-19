"""Where a launch may go: the empty quarters of the pet windows, and the finished pane to take when none is left."""

import os
from collections.abc import Iterator
from typing import NamedTuple

from folders import repo_root, tilde
from panes import is_agent_pane, is_pet_window, is_shell, list_panes, mention, window_panes
from pets import free_pet
from processes import ProcessTable
from project_panes import by_activity
from settings import FILES, HOME, PET_HOME
from tmux import attached_sessions, inspect_pane, pane_rows, read_pane, self_pane


class Slot(NamedTuple):
    kind: str  # "bash": an empty shell, "split": a window with a quarter missing, "new": every pet window is full
    target: str  # the pane id or the window; '' for "new"
    skipped: list[str]  # each idle shell passed over, and why


def not_free(pane: dict, folder: str) -> str:
    """'' when a launch into `folder` may be typed into the pane, else why not. Free is a shell with nothing running
    whose folder is ~, the projects root or inside `folder`: a shell in another project's folder is that project's.
    What the prompt looks like plays no part."""
    if pane["id"] == self_pane():
        return "it is my own pane"
    if pane["state"] != "idle-bash":
        return f"it holds a {pane['state']} {pane['agent'] or pane['process'] or 'something'}"
    cwd, wanted, files = (os.path.realpath(path) for path in (pane["cwd"], folder, FILES))
    if cwd in {os.path.realpath(HOME), os.path.realpath(PET_HOME), files} or (cwd + os.sep).startswith(wanted + os.sep):
        return ""
    if cwd.startswith(files + os.sep):
        owner = cwd[len(files) + 1 :].split(os.sep)[0]
        return f"its shell sits in {tilde(pane['cwd'])}, which is {owner}'s"
    return f"its shell sits in {tilde(pane['cwd'])}, not ~, {tilde(FILES)} or the project"


def check_free(pane_id: str, folder: str) -> tuple[dict | None, str]:
    """read the pane again right before typing into it: (pane, '' or why it is not free)"""
    pane = read_pane(pane_id, 40)
    return pane, not_free(pane, folder) if pane else "the pane is gone"


def list_free_quarters(panes: list[dict], folder: str = "") -> list[str]:
    """the places a launch or a move can go without touching anything in use"""
    places = []
    for session, window in sorted({(p["session"], p["window"]) for p in panes}):
        placed = window_panes(panes, session, window)
        if placed[0]["state"] != "pet" or len(placed) > 4:
            continue
        shells = [p for p in placed[1:] if is_shell(p)]
        places += [mention(p) for p in shells if not folder or not not_free(p, folder)]
        if len(placed) < 4:
            places.append(f"a new quarter in window {session}:{window}")
    pet = free_pet()
    return places + ([f"a new window with the {pet} pet"] if pet else [])


def pick_slot(session: str, folder: str, prefer: str = "", skip: tuple = ()) -> Slot:
    """The first free quarter for a launch into `folder`: in `prefer` (the session an earlier launch of the same
    order opened), then the assistant's own window, the rest of its session, the sessions on screen, the others."""
    processes = ProcessTable()
    skipped: list[str] = []
    for placed in _windows_in_order(session, prefer):
        if len(placed) > 4 or inspect_pane(placed[0], 20, processes)["state"] != "pet":
            continue
        if len(placed) < 4:
            return Slot("split", f"={placed[0]['session']}:{placed[0]['window']}", skipped)
        panes = (inspect_pane(row, 40, processes) for row in placed[1:] if row["id"] not in skip)
        for pane in filter(is_shell, panes):
            why = not_free(pane, folder)
            if not why:
                return Slot("bash", pane["id"], skipped)
            skipped.append(f"{mention(pane)}: {why}")
    return Slot("new", "", skipped)


def _windows_in_order(session: str, prefer: str) -> Iterator[list[dict]]:
    """the pane rows of one window after another, each from top left to bottom right"""
    rows = pane_rows()
    own = next(((row["session"], row["window"]) for row in rows if row["id"] == self_pane()), None)
    for name in _session_order(session, prefer):
        windows = {row["window"] for row in rows if row["session"] == name}
        for window in sorted(windows, key=lambda number: ((name, number) != own, number)):
            yield window_panes(rows, name, window)


def _session_order(session: str, prefer: str) -> list[str]:
    attached = attached_sessions()
    others = sorted(
        (name for name in attached if name != session),
        key=lambda name: (not attached[name], not name.isdigit(), int(name) if name.isdigit() else 0, name),
    )
    order = [session, *others]
    return [prefer, *(name for name in order if name != prefer)] if prefer in attached else order


def finished_pane(folder: str) -> dict | None:
    """the pane a launch may take when every quarter is full: another project's `done` agent, else an `idle` one with
    nothing typed in its box, the longest quiet first. Running, waiting, trust and error panes are never taken."""
    panes = list_panes()
    others = [
        p
        for p in panes
        if is_agent_pane(p)
        and is_pet_window(panes, p["session"], p["window"])
        and repo_root(p["cwd"]) != repo_root(folder)
    ]
    done = by_activity([p for p in others if p["state"] == "done"])
    idle = by_activity([p for p in others if p["state"] == "idle" and not p["prompt_text"]])
    return next(iter(done + idle), None)
