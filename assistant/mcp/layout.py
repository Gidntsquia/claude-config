"""The work behind assistant_layout: the action's module does it, here the outcome becomes the tool's result."""

import re
from collections.abc import Callable
from typing import Literal

from layout_close import close
from layout_move import move, swap
from layout_order import Order, Outcome
from layout_retile import retile, tidy
from models import LayoutResult
from overview import pane_result
from panes import list_panes
from project_panes import duplicates, duplicates_now
from times import now_et
from tmux import canonical_session, in_tmux, my_session
from windows_terminal import window_line

ACTIONS: dict[str, Callable[[Order], Outcome]] = {
    "close": close,
    "move": move,
    "swap": swap,
    "tidy": tidy,
    "retile": retile,
    "fill-gaps": retile,
}
PANE_ADDRESS = re.compile(r"\s*\([\w-]+:\d+\.\d+, %\d+\)")


RETILES = ("retile", "fill-gaps")


def change_layout(
    action: Literal["close", "move", "swap", "tidy", "retile", "fill-gaps"],
    target: str,
    to: str,
    slot: str,
    other: str,
    force: bool,
    include_self: bool,
    session: str,
    dry_run: bool,
) -> LayoutResult:
    if not in_tmux():
        raise ValueError("not inside tmux: no panes to arrange")
    if dry_run and action not in RETILES:
        raise ValueError(f"dry_run plans a retile; {action} has no dry run, and nothing was changed")
    order = Order(
        list_panes(),
        target,
        to,
        slot,
        other,
        force,
        include_self,
        dry_run,
        named_session=canonical_session((session or "").strip()),
        own_session=my_session(),
    )
    outcome = ACTIONS[action](order)
    return _result(action, order, outcome)


def _result(action: str, order: Order, outcome: Outcome) -> LayoutResult:
    is_dry = order.dry_run
    shown, several = _panes_now(order, outcome) if outcome.done or is_dry else ([], duplicates_now())
    return LayoutResult(
        action=action,
        done=outcome.done,
        dry_run=is_dry,
        reason=outcome.reason,
        moves=outcome.moves,
        closed=outcome.closed,
        windows=sorted(outcome.windows),
        needs_force=outcome.needs_force,
        panes=[pane_result(pane, 3) for pane in shown],
        time_et=now_et(),
        skipped_self=outcome.skipped_self,
        ambiguous=outcome.ambiguous,
        sessions=sorted(outcome.sessions),
        new_sessions=[window_line(terminal) for terminal in outcome.terminals],
        say=_say(action, outcome, several, is_dry),
        duplicates=several,
        pets=outcome.pets,
    )


def _panes_now(order: Order, outcome: Outcome) -> tuple[list[dict], list[str]]:
    """(the panes of the touched windows, the projects with several agents open)"""
    try:
        panes = list_panes()
    except RuntimeError:
        return [], []  # a pane closed while they were read
    sessions = outcome.sessions or {order.session}
    touched = [p for p in panes if p["session"] in sessions and (not outcome.windows or p["window"] in outcome.windows)]
    return touched, duplicates(panes)


def _say(action: str, outcome: Outcome, several: list[str], is_dry: bool) -> str:
    """the reply's clauses; a failure's reason goes in without the pane names and ids"""
    parts = list(outcome.say)
    if action in (*RETILES, "tidy") and not outcome.needs_force:
        parts += [f"{line.rstrip('.')}, and both stay open until a close order names one" for line in several]
    moved = sum(bool(m.pane_id) for m in outcome.moves)
    if moved and outcome.done and action != "close":
        parts.append(f"{moved} pane{'s' if moved != 1 else ''} moved")
    if not outcome.done and not is_dry and not outcome.needs_force:
        why = PANE_ADDRESS.sub("", outcome.reason)
        parts.append("nothing needed moving" if why.startswith("nothing to do") else f"not done: {why}")
    if outcome.done and not parts:
        parts.append("the windows are in order")
    return "; ".join(parts + outcome.losses)
