"""The pet window: a pet top-left and three quarters. Making one, filling its gaps, and moving a pane into one."""

import time
from typing import NamedTuple

from panes import is_shell, list_panes, mention, window_panes
from pets import free_pet, pet_command
from settings import PET_HOME
from tmux import default_shell, last_pane_id, pane_rows, self_pane, test_fail, tm, type_line, window_index
from windows_terminal import next_session_name, open_terminal_below


class Shift(NamedTuple):
    """what became of a window's fifth pane"""

    line: str
    moved: str  # its id, in the window it is in now; '' for a spare shell, which was dropped


def new_session_with_pet(window_name: str) -> tuple[str, str]:
    """a new tmux session holding one window with its pet: (session, the pet's pane id)"""
    pet = free_pet() or "squid"
    session = next_session_name()
    tm("new-session", "-d", "-s", session, "-n", window_name, "-c", PET_HOME, "-x", "200", "-y", "50")
    pet_pane = pane_rows(session)[0]["id"]
    type_line(pet_pane, pet_command(pet))
    time.sleep(0.3)
    return session, pet_pane


def tidy_window(session: str, window: int) -> None:
    """Lay the window out in quarters again, the pet top-left and the others in the order they stand; a fifth pane
    gets a row of its own below. A window without a pet is tiled."""
    placed = window_panes(list_panes(session), session, window)
    if len(placed) < 2:
        return
    target = f"={session}:{window}"
    pet = next((p for p in placed if p["state"] == "pet"), None)
    if pet is None:
        tm("select-layout", "-t", target, "tiled")
        return
    order = [pet["id"]] + [p["id"] for p in placed if p is not pet]
    rows = [row for row in (order[:2], order[2:4], *([pane_id] for pane_id in order[4:])) if row]
    tm("select-layout", "-t", target, _layout_string(pet["win_w"], pet["win_h"], rows))


def ensure_quarters(session: str, window: int, keep: str = "") -> tuple[list[Shift], list[dict]]:
    """Bring a pet window to exactly four panes. A missing quarter becomes an idle shell; of too many, a spare shell
    is dropped, else a pane other than the pet, `keep` and our own goes to the next window with room. Returns (what
    became of those, the terminal windows opened for them). A window without a pet is only tidied."""
    shifts: list[Shift] = []
    opened: list[dict] = []
    placed = window_panes(list_panes(session), session, window)
    if not placed:
        return shifts, opened
    while placed[0]["state"] == "pet" and len(placed) != 4:
        if len(placed) < 4:
            tm("split-window", "-d", "-t", last_pane_id(session, window), "-c", PET_HOME, default_shell())
        else:
            shift, terminal = _drop_one(placed, keep)
            shifts.append(shift)
            opened += [terminal] if terminal else []
        placed = window_panes(list_panes(session), session, window)
    tidy_window(session, window)
    return shifts, opened


def _drop_one(placed: list[dict], keep: str) -> tuple[Shift, dict | None]:
    shells = [p for p in placed[1:] if is_shell(p) and p["id"] != keep]
    if shells:
        tm("kill-pane", "-t", shells[-1]["id"])
        return Shift(f"{mention(shells[-1])} shell dropped (window had {len(placed)} panes)", ""), None
    movable = [p for p in placed[1:] if p["id"] not in (self_pane(), keep) and p["state"] != "pet"]
    pane = movable[-1]
    terminal = _place_after(pane["id"], pane["session"], pane["window"])
    landed = next((p for p in list_panes() if p["id"] == pane["id"]), pane)
    return Shift(f"{mention(pane)} → {landed['name']} ({landed['pane']})", pane["id"]), terminal


def _place_after(pane_id: str, session: str, window: int) -> dict | None:
    """move the pane into the first later pet window with a free quarter, else into a new session with a pet window
    in its own terminal window, which is returned"""
    panes = list_panes(session)
    for later in sorted({p["window"] for p in panes if p["window"] > window}):
        placed = window_panes(panes, session, later)
        if placed[0]["state"] == "pet" and (len(placed) < 4 or any(is_shell(p) for p in placed[1:])):
            join_into(pane_id, session, later)
            return None
    new_session, pet_pane = new_session_with_pet("pet")
    terminal = open_terminal_below(new_session)
    tm("join-pane", "-d", "-h", "-s", pane_id, "-t", pet_pane)
    ensure_quarters(new_session, window_index(pet_pane))
    return terminal


def join_into(pane_id: str, session: str, window: int) -> None:
    """move a pane into a pet window, in the place of an idle shell when the window has its four panes"""
    if test_fail("ASSISTANT_TEST_FAIL_MOVE", pane_id):
        raise RuntimeError("tmux join-pane failed: the pane did not move")
    placed = window_panes(list_panes(session), session, window)
    shells = [p for p in placed[1:] if is_shell(p)]
    if shells and len(placed) >= 4:
        tm("join-pane", "-d", "-s", pane_id, "-t", shells[-1]["id"])
        tm("kill-pane", "-t", shells[-1]["id"])
    else:
        tm("join-pane", "-d", "-s", pane_id, "-t", last_pane_id(session, window))
    tidy_window(session, window_index(pane_id))


def only_pet_and_shells(placed: list[dict]) -> bool:
    return bool(placed) and placed[0]["state"] == "pet" and all(p["state"] == "pet" or is_shell(p) for p in placed)


def close_empty_pet_windows(session: str, win_ids: list[int]) -> list[str]:
    """Kill those of the windows that hold only a pet and idle shells; a session keeps its last window. The highest
    goes first: with `renumber-windows on` a kill shifts the windows above it down."""
    lines = []
    windows = {p["window"]: p["win_id"] for p in list_panes(session) if p["win_id"] in win_ids}
    for window, win_id in sorted(windows.items(), reverse=True):
        panes = list_panes(session)
        if len({p["window"] for p in panes}) > 1 and only_pet_and_shells(window_panes(panes, session, window)):
            tm("kill-window", "-t", f"@{win_id}")
            lines.append(f"window {session}:{window} closed")
    return lines


def _layout_string(width: int, height: int, rows: list[list[str]]) -> str:
    """tmux's window_layout for rows of pane ids, each row as high as the others and its cells as wide as the others,
    with one line between them: `<checksum>,200x50,0,0[200x24,0,0{…},200x25,0,25{…}]`"""
    parts = []
    for row, (top, row_height) in zip(rows, _share(height, len(rows)), strict=True):
        cells = [
            f"{cell_width}x{row_height},{left},{top},{pane_id.lstrip('%')}"
            for pane_id, (left, cell_width) in zip(row, _share(width, len(row)), strict=True)
        ]
        parts.append(cells[0] if len(cells) == 1 else f"{width}x{row_height},0,{top}{{{','.join(cells)}}}")
    body = parts[0] if len(parts) == 1 else f"{width}x{height},0,0[{','.join(parts)}]"
    return f"{_layout_checksum(body)},{body}"


def _share(length: int, count: int) -> list[tuple[int, int]]:
    """(start, size) of `count` equal parts with one cell between them; the last takes what is left over"""
    size = (length - (count - 1)) // count
    starts = [i * (size + 1) for i in range(count)]
    return [(start, size) for start in starts[:-1]] + [(starts[-1], length - starts[-1])]


def _layout_checksum(layout: str) -> str:
    """tmux's own checksum: 16 bits, rotated right by one before each character is added"""
    checksum = 0
    for character in layout:
        rotated = (checksum >> 1) + ((checksum & 1) << 15)
        checksum = (rotated + ord(character)) & 0xFFFF
    return f"{checksum:04x}"
