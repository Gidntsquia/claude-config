"""Which of the candidates come back, which are offered, and why each of the others does neither."""

import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from candidate import OPEN
from clock import show_time
from live_claude import running_claudes
from session_names import label

OFFERED = 5  # the most recent sessions named to the user
ASSISTANT = "assistant"


def short_path(path):
    home = str(Path.home())
    return "~" + path[len(home) :] if path == home or path.startswith(home + os.sep) else path


@dataclass
class Choice:
    """The candidates, sorted into the ones that come back and (candidate, reason) for the others."""

    chosen: list = field(default_factory=list)  # oldest first
    recent: list = field(default_factory=list)  # not open at the stop, but the user may want one; oldest first
    running: list = field(default_factory=list)  # open now, or opened and ended again since the boot
    set_aside: list = field(default_factory=list)  # never reopened unasked; `keep` brings one back

    def offered(self):
        """The newest of the recent ones, each name once."""
        by_name = {}
        for candidate in reversed(self.recent):
            by_name.setdefault(label(candidate), candidate)
        return list(by_name.values())[:OFFERED]

    def others(self):
        """(candidate, reason) of every one that is neither open, reopened nor offered."""
        offered = self.offered()
        return self.set_aside + [(one, "ended before the stop") for one in self.recent if one not in offered]


class RunningSessions:
    """What runs now: by the process files, and by the command lines that resumed a session."""

    def __init__(self):
        self._open = {process.session for process in running_claudes()}
        listing = subprocess.run(
            ["pgrep", "-af", "claude"], check=False, capture_output=True, text=True, errors="replace"
        ).stdout
        commands = [line.split()[1:] for line in listing.splitlines()]
        self._words = {
            word.rpartition("=")[2]
            for words in commands
            if words and os.path.basename(words[0]) == "claude"
            for word in words
        }

    def __contains__(self, session):
        return session in self._open or session in self._words


def written_after(candidate, boot):
    """When the transcript was last written, if that was after this boot."""
    try:
        written = os.stat(candidate.transcript).st_mtime
    except FileNotFoundError:
        return None
    return written if boot and written > boot else None


def why_running(candidate, running, boot):
    if candidate.id in running:
        return "already running"
    written = written_after(candidate, boot)
    return f"already running: transcript written at {show_time(written)}, after this boot started" if written else None


def why_set_aside(candidate):
    if candidate.is_headless:
        return f"headless run (claude -p, entrypoint {candidate.entrypoint})"
    if not os.path.isdir(candidate.cwd or "/nonexistent"):
        return f"cwd no longer exists: {candidate.cwd or '(none)'}"
    if candidate.first_command == "/restore-sessions":
        return "a /restore-sessions run"
    if candidate.replies == "0":
        return "empty: no Claude reply in it"
    return None


def choose(candidates, boot, running, typed_in):
    """`candidates` are oldest first, `boot` is when this boot started (0: not known), `typed_in` the agent of the
    session the restore is typed in: an assistant does not reopen another one."""
    choice = Choice()
    for candidate in candidates:
        is_running, set_aside = why_running(candidate, running, boot), why_set_aside(candidate)
        second_assistant = candidate.agent == typed_in == ASSISTANT
        if is_running:
            choice.running.append((candidate, is_running))
        elif set_aside:
            choice.set_aside.append((candidate, set_aside))
        elif candidate.why == OPEN and not second_assistant:
            choice.chosen.append(candidate)
        else:
            choice.recent.append(candidate)
    return choice
