"""Follows every resumed pane until its session is back, past the summary menu and, if it was cut off in the middle of
a task, told to continue. Nothing else is ever typed into a pane.
"""

import time
from dataclasses import dataclass

from live_claude import running_claudes, runs_in
from live_tmux import LivePane, list_panes, tmux
from planned_pane import PlannedPane
from resumed_pane import capture, input_box, shows_menu, why_not_back
from session_names import label

LOOK_EVERY = 0.5  # seconds, as all below
BACK_WITHIN = 15
IDLE_WITHIN = 60
IDLE_AFTER_SUMMARY = 120
MENU_ANSWERS_IN = 2
PROMPT_TAKEN_IN = 5
CONTINUE = "Continue"


@dataclass
class Watched:
    """One reopened session. Times are seconds since the watch began."""

    row: PlannedPane
    pane_id: str
    live: LivePane = None
    back: bool = False
    done: bool = False
    now: str = ""  # the name of another session that has taken the pane
    problem: str = ""
    note: str = ""  # continued | mid-task, not continued
    menu_keys: int = 0  # how often the summary menu was answered
    menu_at: float = 0
    was_idle: bool = False  # at the look before this one, with an empty box
    sent_at: float = None  # when Continue was typed
    sent_again: bool = False

    def keys(self, *keys):
        tmux("send-keys", "-t", self.pane_id, *keys)

    def fail(self, problem):
        self.problem, self.done = problem, True

    def finish(self, note=""):
        self.note, self.done = note, True

    def look(self, at, panes, processes):
        self.live = panes.get(self.pane_id)
        here = [process for process in processes if self.live and runs_in(process, self.live)]
        mine = next((process for process in here if process.session == self.row.id), None)
        self.now = here[0].shown_name if here and not mine else ""
        if self.done:
            return
        screen = capture(self.pane_id) if self.live else []
        if self.now:
            self.done = True
        elif shows_menu(screen):
            self._answer_menu(at)
        elif mine:
            self.back = True
            self._after_start(at, mine, input_box(screen))
        elif self.back:
            self.finish()  # the user has ended it
        elif at >= BACK_WITHIN or not self.live:
            self.fail(f"not back: {label(self.row)} ({why_not_back(self.live, screen)})")

    def _answer_menu(self, at):
        if self.menu_keys and at - self.menu_at < MENU_ANSWERS_IN:
            return
        if self.menu_keys == 2:
            self.fail(f"blocked on the summary menu: {label(self.row)}")
            return
        self.keys("1" if self.menu_keys else "Enter")
        self.menu_keys, self.menu_at = self.menu_keys + 1, at

    def _after_start(self, at, process, typed):
        """`typed` is what stands in the input box, None while none is drawn."""
        if self.menu_keys and at - self.menu_at < MENU_ANSWERS_IN:
            return
        if self.sent_at is not None:
            self._after_continue(at, process, typed)
        elif self.row.midtask != "yes":
            if typed is not None or at >= BACK_WITHIN:
                self.finish()
        elif typed:
            self.finish()  # the user is at it already
        elif process.status == "idle" and typed == "":
            if self.was_idle:
                self.keys(CONTINUE, "Enter")
                self.sent_at = at
            self.was_idle = True
        elif at >= (IDLE_AFTER_SUMMARY if self.menu_keys else IDLE_WITHIN):
            self.finish("mid-task, not continued")
        else:
            self.was_idle = False

    def _after_continue(self, at, process, typed):
        if process.status != "idle":
            self.finish("continued")
        elif at - self.sent_at >= PROMPT_TAKEN_IN:
            self.finish("mid-task, not continued")
        elif typed == CONTINUE and at - self.sent_at >= 1 and not self.sent_again:
            self.keys("Enter")
            self.sent_again = True


def watch(sessions, speed=1):
    """Looks at every session until each has its outcome, and once more at the end. A test's clock runs at `speed`."""
    began = time.monotonic()
    while True:
        panes, processes = {pane.id: pane for pane in list_panes() or []}, running_claudes()
        finished = all(session.done for session in sessions)
        for session in sessions:
            session.look((time.monotonic() - began) * speed, panes, processes)
        if finished:
            return
        time.sleep(LOOK_EVERY / speed)
