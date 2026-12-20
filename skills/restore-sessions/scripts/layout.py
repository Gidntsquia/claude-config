"""Which pane every session goes into: windows of 2x2 panes, a pet in the top-left one. Nothing here changes tmux."""

from dataclasses import dataclass, field
from typing import Optional

from candidate import Candidate
from corrections import CorrectionError
from live_tmux import SHELLS, child_commands, pet_in

PETS = ["squid", "dog", "cat"]
TARGETS = ["0", "1"]  # the tmux sessions that are filled, in this order
WINDOW_PANES = 4


@dataclass
class Pane:
    key: str  # the pane id, or new:<n> for a pane apply.sh will make
    index: int
    command: str = ""
    pet: Optional[str] = None
    idle: bool = False  # a shell with nothing running in it
    is_own: bool = False  # the restore is typed in it: it stays where it is
    is_new: bool = False
    role: Optional[str] = None  # pet | pet-existing | claude
    candidate: Optional[Candidate] = None

    @property
    def free(self):
        return self.idle and not self.role


@dataclass
class Window:
    session: str
    index: int
    exists: bool
    panes: list = field(default_factory=list)
    steps: list = field(default_factory=list)  # the splits and swaps it needs: (op, pane key, ...)
    has_pet: bool = False

    @property
    def name(self):
        return f"{self.session}:{self.index}"

    @property
    def is_filled(self):
        return any(pane.role == "claude" for pane in self.panes)

    @property
    def is_changed(self):
        return bool(self.steps) or any(pane.is_new or pane.role in ("pet", "claude") for pane in self.panes)

    @property
    def is_full(self):
        return len(self.panes) >= WINDOW_PANES

    def in_order(self):
        return sorted(self.panes, key=lambda pane: pane.index)

    def swap(self, one, other):
        self.steps.append(("swap", one.key, other.key))
        one.index, other.index = other.index, one.index


def session_order(name):
    return (TARGETS.index(name) if name in TARGETS else len(TARGETS), name)


class Layout:
    def __init__(self, live_panes, base_index, rng, own_pane=""):
        self.base_index = base_index
        self.rng = rng
        self._own_pane = own_pane
        self.sessions = {}  # name -> {window index -> Window}
        self.new_sessions = []
        self.new_windows = []
        self.notes = []
        self._new_panes = 0
        for live in live_panes:
            self._add_live(live)
        self.used_pets = {
            pane.pet for windows in self.sessions.values() for window in windows.values() for pane in window.panes
        } - {None}

    def _add_live(self, live):
        windows = self.sessions.setdefault(live.session, {})
        window = windows.setdefault(live.window, Window(live.session, live.window, exists=True))
        children = child_commands(live.pid)
        idle = live.command in SHELLS and not children
        window.panes.append(
            Pane(live.id, live.index, live.command, pet_in(live, children), idle, live.id == self._own_pane)
        )

    def _next_key(self):
        self._new_panes += 1
        return f"new:{self._new_panes}"

    def _split(self, window):
        pane = Pane(self._next_key(), max(pane.index for pane in window.panes) + 1, is_new=True)
        window.panes.append(pane)
        window.steps.append(("split", pane.key))
        return pane

    def _open_window(self, session, index=None):
        """A window that is not there yet; without an index the one after the session's last."""
        if session not in self.sessions:
            self.new_sessions.append(session)
            if index not in (None, self.base_index):
                first = f"its first window is {session}:{self.base_index}"
                self.notes.append(f"{session}:{index} asked for, but tmux session {session} is new, so {first}")
            index = self.base_index
        elif index is None:
            index = max(self.sessions[session]) + 1
        window = Window(session, index, exists=False)
        # its first pane comes with it, as an empty shell
        window.panes.append(Pane(self._next_key(), self.base_index, "bash", idle=True, is_new=True))
        self.sessions.setdefault(session, {})[index] = window
        if session not in self.new_sessions:
            self.new_windows.append(window.name)
        return window

    def _pick_pet(self):
        """Another kind in every window until all are used."""
        kinds = [kind for kind in PETS if kind not in self.used_pets]
        if not kinds:
            self.used_pets.clear()
            kinds = PETS
        kind = self.rng.choice(kinds)
        self.used_pets.add(kind)
        return kind

    def _give_pet(self, window):
        """A pet in the top-left pane; what runs there now moves to the pane the pet came from. A window keeps what it
        has when its top-left pane is the one the restore is typed in, or when a pet would be its fifth pane."""
        if window.has_pet:
            return
        window.has_pet = True
        top_left = window.in_order()[0]
        pet = next((pane for pane in window.in_order() if pane.pet), None)
        if pet:
            pet.role = "pet-existing"
        elif top_left.is_own or (window.is_full and not top_left.idle):
            return
        else:
            pet = top_left if top_left.idle else self._split(window)
            pet.role, pet.pet = "pet", self._pick_pet()
        if pet is not top_left and not top_left.is_own:
            window.swap(pet, top_left)

    def _free_pane(self, window):
        """An idle shell, else a new pane while the window has fewer than four, else None: it is full."""
        self._give_pet(window)
        idle = next((pane for pane in window.panes if pane.free), None)
        if idle or window.is_full:
            return idle
        return self._split(window)

    def _asked_window(self, session, index):
        """The window a correction names; a session without a window means its first one with room."""
        windows = self.sessions.get(session, {})
        if index is not None:
            return windows.get(index) or self._open_window(session, index)
        for window in (windows[index] for index in sorted(windows)):
            self._give_pet(window)
            if not window.is_full or any(pane.free for pane in window.panes):
                return window
        return self._open_window(session)

    def _asked_pane(self, session, index, pane_index):
        name = f"{session}:{index}"
        window = self.sessions.get(session, {}).get(index)
        if not window:
            first_free = self.base_index + 1  # its first pane gets the pet
            if pane_index != first_free:
                raise CorrectionError(
                    f"{name} is not there yet: its first free pane will be {first_free}, not {pane_index}"
                )
            return self._free_pane(self._open_window(session, index))
        self._give_pet(window)
        pane = next((pane for pane in window.panes if pane.index == pane_index), None)
        if not pane:
            following = max(pane.index for pane in window.panes) + 1
            if pane_index != following:
                raise CorrectionError(f"{name} has no pane {pane_index} (the next new one is {following})")
            if window.is_full:
                raise CorrectionError(f"{name} is full: it has {WINDOW_PANES} panes")
            return self._split(window)
        if pane.role:
            raise CorrectionError(f"{name}.{pane_index} already holds {pane.role}")
        if not pane.idle:
            raise CorrectionError(f"{name}.{pane_index} is busy ({pane.command}), pick an idle pane or a window")
        return pane

    def _asked_place(self, session, index, pane_index):
        if pane_index is not None:
            return self._asked_pane(session, index, pane_index)
        window = self._asked_window(session, index)
        pane = self._free_pane(window)
        if not pane:
            raise CorrectionError(f"{window.name} is full: it has {WINDOW_PANES} panes")
        return pane

    def _next_place(self):
        for session in TARGETS:
            if session not in self.sessions:
                self._open_window(session)
            for _, window in sorted(self.sessions[session].items()):
                pane = self._free_pane(window)
                if pane:
                    return pane
        return self._free_pane(self._open_window(TARGETS[-1]))

    def place(self, candidates, places):
        """Puts every candidate into a pane, the ones the user gave a place first. Returns what could not be done."""
        for session in TARGETS:
            for _, window in sorted(self.sessions.get(session, {}).items()):
                self._give_pet(window)
        placed, errors = set(), []
        for candidate in candidates:
            if candidate.id in places:
                try:
                    self._fill(self._asked_place(*places[candidate.id]), candidate)
                    placed.add(candidate.id)
                except CorrectionError as error:
                    errors.append(str(error))
        for candidate in candidates:
            if candidate.id not in placed:
                self._fill(self._next_place(), candidate)
        return errors

    @staticmethod
    def _fill(pane, candidate):
        pane.role, pane.candidate = "claude", candidate

    def changed_windows(self):
        names = sorted(self.sessions, key=session_order)
        return [window for name in names for window in self.sessions[name].values() if window.is_changed]
