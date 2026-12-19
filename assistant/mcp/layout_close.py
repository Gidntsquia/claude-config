"""Closing a pane, or a window with everything in it."""

import re

from closing import became_shell, exit_claude, graceful_close, in_full_window, loss_clauses
from folders import project_name
from layout_order import Order, Outcome, window_exists
from pane_lookup import find_pane, window_of
from panes import is_busy, is_shell, last_line, mention
from pet_windows import ensure_quarters
from settings import log
from tmux import pane_rows, self_pane, tm

NAMES_A_WINDOW = re.compile(r"^(?:[\w-]+:)?\d+$|^window\s+\d+|^(?:the\s+)?(squid|cat|dog|capybara)\s+window", re.I)


def close(order: Order) -> Outcome:
    return _close_window(order) if NAMES_A_WINDOW.match(order.target.strip()) else _close_pane(order)


def _close_window(order: Order) -> Outcome:
    found = window_of(order.panes, order.target, order.session)
    if found is None:
        where = f" in session {order.named_session}" if order.named_session else ""
        return Outcome(False, f"no window {order.target!r}{where}; windows come from assistant_panes (session:window)")
    session, window = found
    panes = [p for p in order.panes if (p["session"], p["window"]) == found]
    busy = [f"{mention(p)} {p['state']}" + (f" — {p['why']}" if p["why"] else "") for p in panes if is_busy(p)]
    if busy and not order.force:
        return Outcome(
            False,
            f"window {session}:{window} has {', '.join(busy)}; an order that names the window is the yes: force=True, "
            "confirmed=True, and say what was cut off",
            needs_force=True,
        )
    outcome = Outcome(sessions={session})
    own = next((p for p in panes if p["id"] == self_pane()), None)
    for pane in panes:
        if pane["state"] != "pet" and pane is not own and not is_shell(pane):
            _end(pane, False, outcome)
    if own and not order.include_self:
        outcome.skipped_self = f"left my own pane alone: {mention(own)}"
        outcome.windows = {window}
        if len(_window_rows(session, window)) > 1:
            outcome.terminals += ensure_quarters(session, window)[1]
        return outcome
    left = {row["id"] for row in _window_rows(session, window)}
    if left:
        outcome.closed += [f"{mention(p)} closed (window)" for p in panes if p["id"] in left and p is not own]
        tm("kill-window", "-t", f"={session}:{window}")
    last_window = all(p["window"] == window for p in order.panes if p["session"] == session)
    outcome.closed.append(f"window {session}:{window} closed" + (f" (session {session} gone)" if last_window else ""))
    outcome.say.append("the window is closed")
    if own:
        outcome.closed.append(f"{mention(own)} closed (window, last)")
    log.info("layout close window %s:%d", session, window)
    if window_exists(session, window):
        outcome.done, outcome.reason = False, f"window {session}:{window} is still there"
    return outcome


def _window_rows(session: str, window: int) -> list[dict]:
    return [row for row in pane_rows(session) if row["window"] == window]


def _close_pane(order: Order) -> Outcome:
    pane = find_pane(order.panes, order.target, order.session)
    refusal = _refusal(order, pane)
    if refusal:
        return refusal
    session, window = pane["session"], pane["window"]
    outcome = Outcome(sessions={session}, windows={window})
    if pane["id"] == self_pane():
        outcome.closed.append(f"{mention(pane)} closed (exit, last)")
        exit_claude(pane["id"])
        return outcome
    reset = in_full_window(pane, order.panes)
    _end(pane, reset, outcome)
    if window_exists(session, window):
        outcome.terminals += ensure_quarters(session, window)[1]
    if reset and not became_shell(pane):
        outcome.done, outcome.reason = False, f"{mention(pane)} did not come back as an idle shell"
    return outcome


def _refusal(order: Order, pane: dict | list[dict] | None) -> Outcome | None:
    if isinstance(pane, list):
        return Outcome(
            False,
            f"{order.target!r} matches {len(pane)} panes: settle it from the order and the panes, else one "
            "AskUserQuestion",
            ambiguous=[
                f"{mention(p)} — {p['agent'] or p['process']}: {project_name(p['cwd'])}, {p['state']}" for p in pane
            ],
        )
    if pane is None:
        return Outcome(
            False,
            f"no pane {order.target!r}: use %id, session:window.pane or 'name in <window>' from assistant_panes",
        )
    if pane["state"] == "pet":
        return Outcome(False, f"{mention(pane)} is the window's pet: never closed alone (close the window instead)")
    if order.needs_force(pane):
        why = f" — {pane['why']}" if pane["why"] else ""
        return Outcome(
            False,
            f"{mention(pane)} is {pane['state']}{why}; last line: {last_line(pane, 160)}. An order that names it is "
            "the yes: force=True, confirmed=True, and say what was cut off",
            needs_force=True,
        )
    if pane["id"] == self_pane() and not order.include_self:
        return Outcome(
            False,
            f"{mention(pane)} is my own pane: this closes me too. Ask yes/no once (only if the order named me "
            "outright), then include_self=True; in a sweep it is skipped",
        )
    if is_shell(pane) and in_full_window(pane, order.panes):
        return Outcome(False, f"{mention(pane)} is already an idle shell (an empty quarter); nothing to close")
    return None


def _end(pane: dict, reset: bool, outcome: Outcome) -> None:
    route = graceful_close(pane, reset)
    if pane["process"] == "claude":
        outcome.say.append(f"{project_name(pane['cwd'])}'s {pane['agent'] or 'agent'} is closed")
        outcome.losses += loss_clauses(pane)
    outcome.closed.append(f"{mention(pane)} {'reset' if reset else 'closed'} ({route})")
    log.info("layout %s %s (%s)", "reset" if reset else "close", pane["id"], route)
