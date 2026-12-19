"""Moving one pane into another window or quarter, and exchanging two."""

from layout_order import Order, Outcome, moved_line, who
from models import Move
from pane_lookup import one_pane, window_of
from panes import is_shell, last_line, list_panes, mention, quarter_names, window_panes
from pet_windows import close_empty_pet_windows, ensure_quarters, join_into, tidy_window
from quarters import list_free_quarters
from tmux import last_pane_id, pane_by_id, self_pane, test_fail, tm, window_index, window_number
from wording import and_list

READ_AGAIN = "read assistant_panes before any other step"


def swap(order: Order) -> Outcome:
    pair = [one_pane(order.panes, target, order.session) for target in (order.target, order.other)]
    if None in pair:
        return Outcome(False, f"unknown or ambiguous pane: {order.target!r} / {order.other!r}")
    first, second = pair
    if "pet" in (first["state"], second["state"]):
        return Outcome(False, "a pet pane is never swapped")
    if first["id"] == second["id"]:
        return Outcome(False, "same pane twice")
    own = next((p for p in pair if p["id"] == self_pane()), None)
    if own and not order.include_self:
        return Outcome(
            False,
            f"{mention(own)} is the assistant's own pane (this conversation runs there): swap with another done or "
            "idle quarter of that window instead",
        )
    tm("swap-pane", "-d", "-s", first["id"], "-t", second["id"])
    for pane in pair:
        tidy_window(pane["session"], pane["window"])
    now = {p["id"]: p for p in list_panes()}
    return Outcome(
        moves=[_move_row(p, now.get(p["id"], p)) for p in pair],
        windows={p["window"] for p in pair},
        sessions={p["session"] for p in pair},
    )


def move(order: Order) -> Outcome:
    pane = one_pane(order.panes, order.target, order.session)
    refusal = _pane_refusal(order, pane)
    if refusal:
        return refusal
    found = window_of(order.panes, order.to, order.named_session or pane["session"])
    if found is None:
        where = f" in session {order.named_session}" if order.named_session else ""
        return Outcome(False, f"no window {order.to!r}{where}; e.g. to='2', to='1:2', to='the dog window'")
    destination = window_panes(order.panes, *found)
    refusal = _window_refusal(order, pane, destination)
    if refusal:
        return refusal
    return _carry_out(order, pane, destination)


def _pane_refusal(order: Order, pane: dict | None) -> Outcome | None:
    if pane is None:
        return Outcome(False, f"no pane {order.target!r} (or the name matches several)")
    if pane["state"] == "pet":
        return Outcome(False, f"{mention(pane)} is the window's pet: never moved")
    if order.needs_force(pane):
        return Outcome(
            False,
            f"{mention(pane)} is {pane['state']}; last line: {last_line(pane, 160)}. An order that names it is the "
            "yes: force=True, confirmed=True, and say what was cut off",
            needs_force=True,
        )
    return None


def _window_refusal(order: Order, pane: dict, destination: list[dict]) -> Outcome | None:
    """why the pane cannot go into that window, or into that quarter of it"""
    slot = order.slot
    pet_window = destination[0]["state"] == "pet"
    window = _window_name(destination[0])
    same = pane["win_id"] == destination[0]["win_id"]
    if same and not slot:
        return Outcome(False, f"{mention(pane)} is already in window {window}; use swap or slot=")
    quarters = quarter_names(destination[0])[1:] if pet_window else [p["name"] for p in destination]
    if slot and pet_window and slot == quarter_names(destination[0])[0]:
        return Outcome(
            False,
            f"{slot} is the pet's quarter; nothing moved. Window {window} has the quarters {', '.join(quarters)}: pass "
            "one of those as slot",
        )
    if slot and slot not in quarters:
        return Outcome(
            False,
            f"no quarter named {slot!r} in window {window}; nothing moved. Its quarters are {', '.join(quarters)}: "
            "pass one of those as slot, or leave slot empty for the next free one",
        )
    if not same and pet_window and len(destination) >= 4 and not any(map(is_shell, destination[1:])):
        free = list_free_quarters(order.panes)
        return Outcome(
            False,
            f"window {window} is full; nothing moved. Free quarters: {and_list(free) if free else 'none'}. Move it to "
            "one of those, or exchange it with a pane of that window (action='swap')",
        )
    return None


def _window_name(pane: dict) -> str:
    return f"{pane['session']}:{pane['window']}"


def _carry_out(order: Order, pane: dict, destination: list[dict]) -> Outcome:
    outcome = Outcome(sessions={pane["session"], destination[0]["session"]})
    same = pane["win_id"] == destination[0]["win_id"]
    try:
        if not same:
            outcome.terminals += _into_window(pane, destination[0])
        now = _into_quarter(pane, destination[0], order.slot)
    except RuntimeError as e:
        row = pane_by_id(pane["id"])
        where = f"in {row['pane']}" if row else "gone"
        outcome.done, outcome.reason = (
            False,
            f"the move of {who(pane)} failed ({e}); it is {where}. {READ_AGAIN.capitalize()}",
        )
        return outcome
    if now is None:
        outcome.done, outcome.reason = False, f"{who(pane)} is gone after the move; {READ_AGAIN}"
        return outcome
    outcome.moves.append(_move_row(pane, now, pane["state"]))
    outcome.windows = {now["window"]} | ({pane["window"]} if now["session"] == pane["session"] else set())
    if now["win_id"] != destination[0]["win_id"] or order.slot not in ("", now["name"]):
        quarter = f"the {order.slot} quarter of " if order.slot else ""
        outcome.done = False
        outcome.reason = (
            f"{who(pane)} is in {now['pane']} as {now['name']}, not {quarter}window {_window_name(destination[0])}; "
            f"nothing else was changed. {READ_AGAIN.capitalize()}"
        )
    elif not same:
        _put_source_in_order(pane["session"], pane["win_id"], outcome)
    return outcome


def _into_window(pane: dict, top_left: dict) -> list[dict]:
    """into the window of `top_left`; the terminal windows opened for a pane that lost its place there"""
    session, window = top_left["session"], top_left["window"]
    if top_left["state"] == "pet":
        join_into(pane["id"], session, window)
        return ensure_quarters(session, window_index(pane["id"]), keep=pane["id"])[1]
    if test_fail("ASSISTANT_TEST_FAIL_MOVE", pane["id"]):
        raise RuntimeError("tmux join-pane failed: the pane did not move")
    tm("join-pane", "-d", "-s", pane["id"], "-t", last_pane_id(session, window))
    tidy_window(session, window_index(pane["id"]))
    return []


def _into_quarter(pane: dict, top_left: dict, slot: str) -> dict | None:
    """exchange it with whoever is in the quarter `slot`, but for the pet and the assistant: the pane as it is then"""
    panes = list_panes()
    now = next((p for p in panes if p["id"] == pane["id"]), None)
    if not now or not slot or now["name"] == slot or now["win_id"] != top_left["win_id"]:
        return now
    holder = next((p for p in panes if p["win_id"] == top_left["win_id"] and p["name"] == slot), None)
    if holder is None or holder["state"] == "pet" or holder["id"] == self_pane():
        return now
    tm("swap-pane", "-d", "-s", pane["id"], "-t", holder["id"])
    tidy_window(now["session"], now["window"])
    return next((p for p in list_panes() if p["id"] == pane["id"]), None)


def _put_source_in_order(session: str, win_id: int, outcome: Outcome) -> None:
    """the window the pane left closes when only its pet and shells are there, else its gap is filled"""
    try:
        outcome.closed += close_empty_pet_windows(session, [win_id])
        window = window_number(win_id)
        if window is not None:
            outcome.terminals += ensure_quarters(session, window)[1]
    except RuntimeError as e:
        outcome.say.append(f"the window it left was not put back in order ({e})")


def _move_row(before: dict, after: dict, state: str = "") -> Move:
    return Move(
        pane_id=before["id"],
        from_name=before["name"],
        from_pane=before["pane"],
        to_name=after["name"],
        to_window=after["window"],
        state=state,
        line=moved_line(before, after),
    )
