"""Finding the pane a launch goes into, and making room for it when the user's order allows that."""

from dataclasses import dataclass, field

from closing import Takeover, cut_off_line, end_pane, takeover
from folders import project_name
from panes import held_before, list_panes, mention
from pets import free_pet
from project_panes import project_panes
from quarters import check_free, finished_pane, list_free_quarters, pick_slot
from wording import and_list, with_article


class NotLaunched(Exception):
    """carries the fields of the LaunchResult that say why, and what to do instead"""

    def __init__(self, **fields: object) -> None:
        super().__init__(fields.get("note", ""))
        self.fields = fields


@dataclass
class Seat:
    kind: str  # bash: an empty shell, split: a window with a quarter missing, new: a new window
    target: str = ""  # the pane id or the window
    held: dict = field(default_factory=dict)  # what the pane held before, as held_before gives it
    replaced: list[str] = field(default_factory=list)  # the project's own panes that were ended
    losses: list[str] = field(default_factory=list)  # the reply's clauses for live work that was ended
    refused: list[str] = field(default_factory=list)  # panes passed over, and why
    took: str = ""  # another project's finished pane that was closed to make room
    took_from: str = ""  # whose it was: `shop's finished worker`


def find_seat(folder: str, session: str, prefer: str, window: str, may_take: bool) -> Seat:
    """One project has one agent: the project's own pane gives its quarter up, when `may_take`. Otherwise the first
    empty quarter, unless a new window is asked for and a pet is left for one; with every quarter full a new window, or
    with no pet left a finished pane."""
    own = _replace_own_panes(folder, may_take)
    if own.slot:
        seat = Seat("bash", own.slot["id"], held_before(own.slot))
    elif window == "auto" or not free_pet():
        slot = pick_slot(session, folder, prefer)
        seat = Seat(slot.kind, slot.target, refused=slot.skipped)
    else:
        seat = Seat("new")
    seat.replaced, seat.losses = own.replaced, own.losses
    _check_again(seat, folder, session, prefer)
    if seat.kind == "new" and not free_pet():
        _take_finished_pane(seat, folder, may_take)
    return seat


def _replace_own_panes(folder: str, may_take: bool) -> Takeover:
    panes = list_panes()
    own = project_panes(panes, folder)
    if not own:
        return Takeover(None, [], [], "")
    if not may_take:
        free = list_free_quarters(panes, folder)
        has = and_list([f"{with_article(p['state'] + ' ' + (p['agent'] or 'agent'))} in {p['name']}" for p in own])
        raise NotLaunched(
            free_quarters=free,
            say=f"not launched: {project_name(folder)} already has {has}, and a launch goes only into an empty shell; "
            f"free quarters: {and_list(free) if free else 'none'}",
            note="Instead: when that pane is done or idle and the order is to start this project's next agent, call "
            "again with force=True, confirmed=True (the pane is replaced, its transcript stays resumable). "
            "A running or waiting pane is replaced only when the user's order names it. One project holds "
            "one agent, so the free quarters are for other projects.",
        )
    taken = takeover(folder)
    if taken.stuck:
        raise NotLaunched(
            replaced=taken.replaced,
            note=f"not launched: {taken.stuck} did not close (still not an idle shell); tell the user which pane and "
            "its state",
        )
    return taken


def _check_again(seat: Seat, folder: str, session: str, prefer: str) -> None:
    """read the shell again right before typing: when something started there since the pick, take another"""
    passed_over: list[str] = []
    while seat.kind == "bash":
        pane, why = check_free(seat.target, folder)
        if not why:
            seat.held = seat.held or held_before(pane)
            return
        seat.refused.append(f"{mention(pane) if pane else seat.target}: {why}; nothing typed there")
        passed_over.append(seat.target)
        slot = pick_slot(session, folder, prefer, tuple(passed_over))
        seat.kind, seat.target, seat.held = slot.kind, slot.target, {}
        seat.refused += [line for line in slot.skipped if line not in seat.refused]


def _take_finished_pane(seat: Seat, folder: str, may_take: bool) -> None:
    """every quarter is in use and all four pets have a window: reuse a finished pane, never a live one"""
    finished = finished_pane(folder)
    whose = f"{project_name(finished['cwd'])}'s" if finished else ""
    if not may_take:
        instead = "; no pane is finished, so nothing can be taken"
        if finished:
            instead = (
                ", or, when the user's order says to make room, call again with force=True, confirmed=True: "
                f"{mention(finished)}, {whose} {finished['state']} {finished['agent'] or 'agent'}, would be closed and "
                "reused"
            )
        raise NotLaunched(
            refused=seat.refused,
            say="not launched: every quarter is in use and all four pets have a window; free quarters: none",
            note="Instead: close a finished pane on the user's order (assistant_layout close) and launch again"
            + instead,
        )
    if not finished:
        why = (
            "all four pet windows are full and no pane is done or idle with an empty box (running, waiting and trust "
            "panes are not taken)"
        )
    else:
        route, ended = end_pane(finished, reset=True)
        seat.took = f"{cut_off_line(finished)}; {route}"
        seat.took_from = f"{whose} finished {finished['agent'] or 'agent'}"
        why = "" if ended else f"{mention(finished)} did not close"
    if why:
        raise NotLaunched(
            replaced=seat.replaced,
            refused=seat.refused,
            note=f"not launched: {why}; say so and name what each window holds",
        )
    seat.kind, seat.target, seat.held = "bash", finished["id"], held_before(finished)
