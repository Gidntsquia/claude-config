"""The terminal pets: each window's top-left pane shows one, and no two windows show the same."""

import time

from processes import ProcessTable
from settings import PET_HOME, PETS, log
from tmux import default_shell, inspect_pane, pane_rows, tm, type_line


def free_pet() -> str:
    """the first pet no session runs; '' when all four are in use"""
    used = {pet for _, pet in _pet_panes()}
    return next((pet for pet in PETS if pet not in used), "")


def pet_command(pet: str) -> str:
    return "cd ~ && terminal-pet" if pet in ("squid", "") else f"cd ~ && terminal-pet --pet {pet}"


def fix_pets(dry: bool = False) -> list[str]:
    """Where two windows run the same pet, restart the later-created window's as an unused one; its agent panes are
    not touched. One clause per such window."""
    try:
        pets = sorted(_pet_panes(), key=lambda row_and_pet: (row_and_pet[0]["win_id"], row_and_pet[0]["index"]))
    except RuntimeError:
        return []  # a pane closed while they were read; the next call sees to it
    used = {pet for _, pet in pets}
    seen: set[str] = set()
    clauses = []
    for row, pet in pets:
        if pet not in seen:
            seen.add(pet)
            continue
        window = f"{row['session']}:{row['window']}"
        unused = next((p for p in PETS if p not in used), "")
        used.add(unused)
        if not unused:
            clauses.append(f"window {window} keeps a second {pet} (all four pets are in use)")
        elif dry:
            clauses.append(f"window {window}'s second {pet} would restart as a {unused}")
        else:
            _restart_as(row["id"], unused)
            clauses.append(f"window {window}'s second {pet} restarted as a {unused}")
            log.info("fix_pets: %s %s -> %s", window, pet, unused)
    return clauses


def _pet_panes() -> list[tuple[dict, str]]:
    """(pane row, pet) for every pane that shows a pet, in every session"""
    processes = ProcessTable()
    panes = [(row, inspect_pane(row, 20, processes)) for row in pane_rows()]
    return [(row, pane["pet"] or "squid") for row, pane in panes if pane["state"] == "pet"]


def _restart_as(pane_id: str, pet: str) -> None:
    tm("respawn-pane", "-k", "-c", PET_HOME, "-t", pane_id, default_shell())
    time.sleep(0.3)
    type_line(pane_id, pet_command(pet))
    time.sleep(0.8)
