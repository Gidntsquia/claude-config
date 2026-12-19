"""Putting every window in order: tidy fills the gaps of each window, retile moves the agents together first."""

import re
from dataclasses import dataclass, field

from layout_order import Order, Outcome, who, window_exists
from models import Move
from pane_lookup import window_of
from panes import is_pet_window, list_panes
from pet_windows import close_empty_pet_windows, ensure_quarters, join_into, tidy_window
from pets import fix_pets
from retile import Plan, busy_moves, plan_retile, source_window
from settings import log
from tmux import pane_by_id, self_pane
from wording import and_list


def tidy(order: Order) -> Outcome:
    if order.target.strip():
        window = window_of(order.panes, order.target, order.session)
        if window is None:
            return Outcome(False, f"no window {order.target!r}")
        windows = [window]
    else:
        windows = sorted({(p["session"], p["window"]) for p in order.panes if p["session"] in order.sessions})
    outcome = Outcome(sessions={session for session, _ in windows})
    if len(windows) == 1:
        outcome.windows = {windows[0][1]}
    for session, window in windows:
        if window_exists(session, window):
            _fill_quarters(session, window, outcome)
    return outcome


def _fill_quarters(session: str, window: int, outcome: Outcome) -> None:
    lines, terminals = ensure_quarters(session, window)
    outcome.terminals += terminals
    for line in lines:
        pane_id = re.search(r"%\d+", line)
        outcome.moves.append(
            Move(
                pane_id=pane_id.group(0) if pane_id else "",
                from_name="",
                from_pane="",
                to_name="",
                to_window=window,
                line=line,
            )
        )


def retile(order: Order) -> Outcome:
    """Moves first, then the windows left empty are closed. No agent pane is closed."""
    plans = [plan_retile(order.panes, session) for session in order.sessions]
    moves = [move for plan in plans for move in plan.moves]
    closing = [f"window {plan.session}:{window} would close" for plan in plans for window in plan.to_close]
    outcome = Outcome(sessions=set(order.sessions), moves=moves, skipped_self=_own_pane_stays(order))
    busy = busy_moves(plans)
    if order.dry_run:
        return _what_would_happen(outcome, closing, any(plan.incomplete for plan in plans))
    if busy and not order.force:
        listed = "; ".join(f"{m.from_name} ({m.from_pane}) {m.state} — {m.last_line}" for m in busy)
        outcome.done, outcome.needs_force, outcome.moves = False, True, busy
        outcome.reason = (
            f"retile would move running/waiting panes: {listed}. A move keeps the process running. Retile was the "
            "order: call again with force=True, confirmed=True"
        )
        return outcome
    outcome.pets = fix_pets()
    if not moves and not closing and not any(plan.incomplete for plan in plans):
        if not outcome.pets:
            outcome.done, outcome.reason = False, "nothing to do: every pet window already has pet + 3 quarters"
        return outcome
    _carry_out(plans, order, outcome)
    return outcome


def _own_pane_stays(order: Order) -> str:
    own = next((p for p in order.panes if p["id"] == self_pane()), None)
    if not own or own["state"] == "pet" or own["session"] not in order.sessions:
        return ""
    first_window = min(p["window"] for p in order.panes if p["session"] == own["session"])
    return "left my own pane alone" if own["window"] > first_window else ""


def _what_would_happen(outcome: Outcome, closing: list[str], gaps: bool) -> Outcome:
    outcome.done = False
    outcome.closed = closing
    outcome.pets = fix_pets(dry=True)
    outcome.windows = {window for move in outcome.moves for window in (move.to_window, source_window(move))}
    anything = outcome.moves or closing or gaps or outcome.pets
    outcome.reason = "dry run: the moves table shows what would happen" if anything else "nothing to do"
    return outcome


@dataclass
class _Progress:
    moved: list[Move] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    not_tried: list[Move] = field(default_factory=list)


def _carry_out(plans: list[Plan], order: Order, outcome: Outcome) -> None:
    panes = {p["id"]: p for p in order.panes}
    win_ids = {(p["session"], p["window"]): p["win_id"] for p in order.panes}
    progress = _Progress()
    windows: set[int] = set()
    for plan in plans:
        for move in plan.moves:
            if progress.failed:  # after a failed step nothing further is moved or closed
                progress.not_tried.append(move)
                continue
            try:
                _move_agent(move, plan.session)
            except RuntimeError as e:
                progress.failed.append(f"{who(panes[move.pane_id])} ({e})")
            else:
                progress.moved.append(move)
                windows |= {move.to_window, source_window(move)}
        if not progress.failed:
            try:
                emptied = [win_ids[plan.session, window] for window in plan.to_close]
                _close_and_fill(plan.session, emptied, outcome)
            except RuntimeError as e:
                progress.failed.append(f"the windows of session {plan.session} were not put in order ({e})")
    _name_where_they_landed(progress.moved)
    if len(plans) == 1:
        outcome.windows = windows
    log.info("layout retile: %d moved, %d failed, closed %s", len(progress.moved), len(progress.failed), outcome.closed)
    if progress.failed:
        moved, not_tried = (
            and_list([who(panes[m.pane_id]) for m in moves]) if moves else ""
            for moves in (progress.moved, progress.not_tried)
        )
        outcome.done = False
        outcome.reason = "; ".join(
            [
                f"moved: {moved}" if moved else "nothing moved",
                f"did not move: {and_list(progress.failed)}",
                *([f"not attempted: {not_tried}"] if not_tried else []),
                "no agent pane was closed and nothing further was done",
            ]
        )


def _move_agent(move: Move, session: str) -> None:
    join_into(move.pane_id, session, move.to_window)
    tidy_window(session, source_window(move))
    row = pane_by_id(move.pane_id)
    if row is None:
        raise RuntimeError("the pane is gone")
    if (row["session"], row["window"]) != (session, move.to_window):
        raise RuntimeError(f"it is in {row['pane']}, not in window {session}:{move.to_window}")


def _close_and_fill(session: str, emptied: list[int], outcome: Outcome) -> None:
    outcome.closed += close_empty_pet_windows(session, emptied)
    for window in sorted({p["window"] for p in list_panes(session)}):
        if is_pet_window(list_panes(session), session, window):
            lines, terminals = ensure_quarters(session, window)
            outcome.terminals += terminals
            outcome.moves += [
                Move(pane_id="", from_name="", from_pane="", to_name="", to_window=window, line=line) for line in lines
            ]


def _name_where_they_landed(moved: list[Move]) -> None:
    try:
        now = {p["id"]: p for p in list_panes()}
    except RuntimeError:
        return  # a pane closed while they were read: the planned names stay
    for move in moved:
        pane = now.get(move.pane_id)
        if pane:
            move.to_name = pane["name"]
            move.line = f"{move.from_name} ({move.from_pane}, {move.pane_id}) → {pane['name']} ({pane['pane']})"
