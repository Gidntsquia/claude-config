"""Planning a retile: which agent moves into which empty quarter, and which windows that leaves empty."""

from typing import NamedTuple

from models import Move
from panes import is_busy, is_pet_window, is_shell, last_line, quarter_names, window_panes
from pet_windows import only_pet_and_shells
from tmux import self_pane

BELOW_ALL = 10**6  # the place of a moved pane in the simulated window: after the panes already there


class Plan(NamedTuple):
    session: str
    moves: list[Move]
    to_close: list[int]  # windows left with a pet and shells only
    incomplete: list[int]  # pet windows without their four panes


def plan_retile(panes: list[dict], session: str) -> Plan:
    """Every pet window, lowest first, takes the newest agent of the later windows into each free quarter (an idle
    shell counts as free). Pets, shells and the assistant's own pane stay. A window left without an agent closes and
    takes none in."""
    simulated = [dict(p) for p in panes if p["session"] == session]
    windows = sorted({p["window"] for p in simulated})
    moves: list[Move] = []
    to_close: list[int] = []
    for window in windows:
        placed = window_panes(simulated, session, window)
        if window in to_close or not placed or placed[0]["state"] != "pet":
            continue
        for quarter in range(sum(map(_holds_agent, placed)) + 1, 4):
            source = _newest_agent_after(simulated, window)
            if source is None:
                break
            left = source["window"]
            moves.append(_move(source, window, quarter, quarter_names(placed[0])[quarter]))
            if only_pet_and_shells(window_panes(simulated, session, left)):
                to_close.append(left)
    to_close += [
        w for w in windows[1:] if w not in to_close and only_pet_and_shells(window_panes(simulated, session, w))
    ]
    incomplete = [
        w
        for w in windows
        if w not in to_close and is_pet_window(panes, session, w) and len(window_panes(panes, session, w)) != 4
    ]
    return Plan(session, moves, sorted(to_close), incomplete)


def busy_moves(plans: list[Plan]) -> list[Move]:
    return [m for plan in plans for m in plan.moves if is_busy({"state": m.state})]


def source_window(move: Move) -> int:
    return int(move.from_pane.split(":")[1].split(".")[0])


def _holds_agent(pane: dict) -> bool:
    return pane["state"] != "pet" and not is_shell(pane)


def _newest_agent_after(simulated: list[dict], window: int) -> dict | None:
    movable = [p for p in simulated if p["window"] > window and _holds_agent(p) and p["id"] != self_pane()]
    return max(movable, key=lambda p: (p["window"], p["index"]), default=None)


def _move(pane: dict, window: int, quarter: int, name: str) -> Move:
    """the move as a row of the result, made in the simulated window too"""
    target = f"{pane['session']}:{window}.{quarter + 1}"
    move = Move(
        pane_id=pane["id"],
        from_name=pane["name"],
        from_pane=pane["pane"],
        to_name=name,
        to_window=window,
        state=pane["state"],
        last_line=last_line(pane, 160),
        line=f"{pane['name']} ({pane['pane']}, {pane['id']}) → {name} ({target})",
    )
    pane.update(window=window, index=quarter + 1, top=BELOW_ALL, left=BELOW_ALL, name=name, pane=target)
    return move
