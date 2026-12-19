"""The terminal pets: each window's top-left pane shows one, and no two windows show the same."""

import time

from settings import PET_HOME, PETS, log
from tmux import default_shell, inspect_panes, tm, type_line


def free_pet() -> str:
    """the first pet no session runs; '' when all four are in use"""
    used = {pane["pet"] for pane in _pet_panes()}
    return next((pet for pet in PETS if pet not in used), "")


def pet_command(pet: str) -> str:
    return "cd ~ && terminal-pet" if pet in ("squid", "") else f"cd ~ && terminal-pet --pet {pet}"


def fix_pets(dry: bool = False) -> list[str]:
    """Where two windows run the same pet, restart the later-created window's as an unused one; its agent panes are
    not touched. One clause per such window."""
    pet_panes = sorted(_pet_panes(), key=lambda pane: (pane["win_id"], pane["index"]))
    used = {pane["pet"] for pane in pet_panes}
    seen: set[str] = set()
    clauses = []
    for pane in pet_panes:
        pet = pane["pet"]
        if pet not in seen:
            seen.add(pet)
            continue
        window = f"{pane['session']}:{pane['window']}"
        unused = next((p for p in PETS if p not in used), "")
        used.add(unused)
        if not unused:
            clauses.append(f"window {window} keeps a second {pet} (all four pets are in use)")
        elif dry:
            clauses.append(f"window {window}'s second {pet} would restart as a {unused}")
        else:
            _restart_as(pane["id"], unused)
            clauses.append(f"window {window}'s second {pet} restarted as a {unused}")
            log.info("fix_pets: %s %s -> %s", window, pet, unused)
    return clauses


def _pet_panes() -> list[dict]:
    """in every session"""
    return [pane for pane in inspect_panes(lines=20) if pane["state"] == "pet"]


def _restart_as(pane_id: str, pet: str) -> None:
    tm("respawn-pane", "-k", "-c", PET_HOME, "-t", pane_id, default_shell())
    time.sleep(0.3)
    type_line(pane_id, pet_command(pet))
    time.sleep(0.8)
