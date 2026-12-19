"""The pane or window the user means: `kelp`, `kelp in window 2`, `1:0.2`, `%5`, `the dog window in session 3`."""

import re

from settings import PETS
from tmux import canonical_session

IN_WINDOW = r"(?:\s*(?:@|in|/)\s*(?:window\s*)?(\d+))?"
IN_SESSION = r"(?:\s*(?:@|in|/)\s*(?:session\s*)?([\w-]+))?"
PANE_ADDRESS = re.compile(r"^([\w-]+):(\d+\.\d+)$")
WINDOW_ADDRESS = re.compile(r"^([\w-]+):(\d+)$")
PANE_NAME = re.compile(rf"^([\w-]+){IN_WINDOW}{IN_SESSION}$", re.I)
WINDOW_NUMBER = re.compile(rf"^(?:window\s+)?(\d+){IN_SESSION}$", re.I)
PET_WINDOW = re.compile(rf"^(?:the\s+)?({'|'.join(PETS)})\s+window{IN_SESSION}$", re.I)


def find_pane(panes: list[dict], target: str, session: str = "") -> dict | None | list[dict]:
    """the pane `target` names; a bare name is looked up in `session` (the assistant's own) first, then everywhere.
    A list when the name fits several."""
    target = (target or "").strip()
    address = PANE_ADDRESS.match(target)
    if address:
        target = f"{canonical_session(address.group(1))}:{address.group(2)}"
    for pane in panes:
        if target in (pane["id"], pane["pane"]):
            return pane
    named = PANE_NAME.match(target)
    if not named:
        return None
    name, window, named_session = named.groups()
    hits = [p for p in panes if p["name"] == name.lower() and (window is None or p["window"] == int(window))]
    if named_session:
        wanted = canonical_session(named_session)
        hits = [p for p in hits if p["session"] == wanted]
    elif session:
        own = canonical_session(session)
        hits = [p for p in hits if p["session"] == own] or hits
    if len(hits) == 1:
        return hits[0]
    return hits or None


def one_pane(panes: list[dict], target: str, session: str) -> dict | None:
    """None also when the name fits several panes"""
    pane = find_pane(panes, target, session)
    return pane if isinstance(pane, dict) else None


def names_a_window(target: str) -> bool:
    """`2`, `window 2 in session 1`, `1:2` or `the dog window`, not a pane in one"""
    return any(pattern.match(target.strip()) for pattern in (WINDOW_NUMBER, WINDOW_ADDRESS, PET_WINDOW))


def window_of(panes: list[dict], target: str, session: str) -> tuple[str, int] | None:
    """(session, window) for `2`, `window 2`, `1:2`, `window 2 in session 1`, `the dog window` or a pane; `session`
    is the one meant when the words name none"""
    target = (target or "").strip()
    pet = PET_WINDOW.match(target)
    if pet:
        return _window_of_pet(panes, pet.group(1).lower(), canonical_session(pet.group(2) or session))
    number, address = WINDOW_NUMBER.match(target), WINDOW_ADDRESS.match(target)
    if number:
        window = (canonical_session(number.group(2) or session), int(number.group(1)))
    elif address:
        window = (canonical_session(address.group(1)), int(address.group(2)))
    else:
        pane = one_pane(panes, target, session)
        return (pane["session"], pane["window"]) if pane else None
    return window if any((p["session"], p["window"]) == window for p in panes) else None


def _window_of_pet(panes: list[dict], pet: str, session: str) -> tuple[str, int] | None:
    windows = [p["window"] for p in panes if p["session"] == session and p["state"] == "pet" and p["pet"] == pet]
    return (session, min(windows)) if windows else None
