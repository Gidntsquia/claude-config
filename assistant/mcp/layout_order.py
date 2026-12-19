"""What every layout action gets, and what it hands back."""

from dataclasses import dataclass, field
from typing import NamedTuple

from folders import project_name
from models import Move
from panes import is_busy, mention
from tmux import pane_rows


class Order(NamedTuple):
    panes: list[dict]  # every pane when the call came in
    target: str
    to: str
    slot: str
    other: str
    force: bool
    include_self: bool
    dry_run: bool
    named_session: str  # the session the call names; '' for none
    own_session: str  # the assistant's

    @property
    def session(self) -> str:
        return self.named_session or self.own_session

    @property
    def sessions(self) -> list[str]:
        """the sessions an order for all windows covers"""
        return [self.named_session] if self.named_session else sorted({p["session"] for p in self.panes})

    def needs_force(self, pane: dict) -> bool:
        return is_busy(pane) and not self.force


@dataclass
class Outcome:
    done: bool = True
    reason: str = ""  # why it was refused
    needs_force: bool = False
    moves: list[Move] = field(default_factory=list)
    closed: list[str] = field(default_factory=list)
    windows: set[int] = field(default_factory=set)  # touched; empty for all of `sessions`
    sessions: set[str] = field(default_factory=set)
    ambiguous: list[str] = field(default_factory=list)
    pets: list[str] = field(default_factory=list)
    terminals: list[dict] = field(default_factory=list)  # terminal windows opened for panes that had no room
    skipped_self: str = ""
    say: list[str] = field(default_factory=list)  # the reply's clauses
    losses: list[str] = field(default_factory=list)  # its clauses for live work that was cut off


def window_exists(session: str, window: int) -> bool:
    return any(row["window"] == window for row in pane_rows(session))


def who(pane: dict) -> str:
    """the pane as a reply names it: `shop's worker (kelp)`"""
    if pane["process"] == "claude":
        return f"{project_name(pane['cwd'])}'s {pane['agent'] or 'agent'} ({pane['name']})"
    return f"the {pane['process'] or 'pane'} in {pane['name']}"


def moved_line(before: dict, after: dict) -> str:
    return f"{mention(before)} → {after['name']} ({after['pane']})"
