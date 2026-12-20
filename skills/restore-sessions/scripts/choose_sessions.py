"""Which of the candidates come back, and why each of the others does not."""

import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from clock import HOUR, show_time
from transcript import started_in

TEMPORARY_FOLDER = re.compile(r"plans|experiments|evals?|eval_.*")


def short_path(path):
    home = str(Path.home())
    return "~" + path[len(home) :] if path == home or path.startswith(home + os.sep) else path


@dataclass
class Choice:
    """The candidates, sorted into the ones that come back and (candidate, reason) for the others."""

    chosen: list = field(default_factory=list)  # oldest first
    refused: list = field(default_factory=list)  # running, without a folder, or dropped by the user
    set_aside: list = field(default_factory=list)  # left out by the rules below: `keep` brings one back

    @property
    def skipped(self):
        return self.refused + self.set_aside


def running_claudes():
    """The command line of every running claude, split into words."""
    listing = subprocess.run(
        ["pgrep", "-af", "claude"], check=False, capture_output=True, text=True, errors="replace"
    ).stdout
    commands = [line.split()[1:] for line in listing.splitlines()]
    return [words for words in commands if words and os.path.basename(words[0]) == "claude"]


def written_after(candidate, boot):
    """When the transcript was last written, if that was after this boot."""
    try:
        written = os.stat(candidate.transcript).st_mtime
    except FileNotFoundError:
        return None
    return written if boot and written > boot else None


def why_refused(candidate, running, boot):
    for words in running:
        if any(word == candidate.id or word.endswith(f"={candidate.id}") for word in words):
            return f"already running: {' '.join(words)}"
    written = written_after(candidate, boot)
    if written:
        return f"already running: transcript written at {show_time(written)}, after this boot started"
    if not os.path.isdir(candidate.cwd or "/nonexistent"):
        return f"cwd no longer exists: {candidate.cwd or '(none)'}"
    return None


def why_set_aside(candidate):
    if candidate.entrypoint and not candidate.entrypoint.startswith("cli"):
        return f"headless run (claude -p, entrypoint {candidate.entrypoint})"
    if candidate.first_command == "/restore-sessions":
        return "a /restore-sessions run"
    if candidate.replies == "0":
        return "empty: no Claude reply in it"
    for part in Path(os.path.relpath(candidate.cwd, Path.home())).parts:
        if TEMPORARY_FOLDER.fullmatch(part):
            return f"test/temporary folder ({part}/ in its path)"
    return None


def project_of(cwd):
    """The top of the git repo a folder is in, else the folder."""
    real = Path(cwd).resolve()
    if not any(os.path.lexists(folder / ".git") for folder in (real, *real.parents)):
        return cwd
    asked = subprocess.run(
        ["git", "-C", cwd, "rev-parse", "--show-toplevel"], check=False, capture_output=True, text=True
    )
    if asked.returncode:
        print(f"plan.sh: {cwd} counts as a project of its own: {asked.stderr.strip()}", file=sys.stderr)
    return asked.stdout.strip() or cwd


def keep_newest(candidates):
    """One session per project comes back. Returns them, and the older ones with the reason."""
    projects = {cwd: project_of(cwd) for cwd in {candidate.cwd for candidate in candidates}}
    newest = {projects[candidate.cwd]: candidate for candidate in candidates}
    kept, older = [], []
    for candidate in candidates:
        project = projects[candidate.cwd]
        if newest[project] is candidate:
            kept.append(candidate)
        else:
            why = f"older session in {short_path(project)} (newest there: {newest[project].id[:8]})"
            older.append((candidate, why))
    return kept, older


def choose(candidates, boot):
    """`candidates` are oldest first, `boot` is when this boot started (0: not known)."""
    running = running_claudes()
    choice = Choice()
    for candidate in candidates:
        refused = why_refused(candidate, running, boot)
        set_aside = None if refused else why_set_aside(candidate)
        if refused:
            choice.refused.append((candidate, refused))
        elif set_aside:
            choice.set_aside.append((candidate, set_aside))
        else:
            choice.chosen.append(candidate)
    choice.chosen, older = keep_newest(choice.chosen)
    choice.set_aside += older
    return choice


def ended_earlier(projects, start, stop, candidates):
    """(id, cwd, reason) of the newest session of each project that ended in the stopped boot before the last hour."""
    known = {candidate.id for candidate in candidates}
    ended = []
    for project in sorted(path for path in projects.iterdir() if path.is_dir() and path.name != "memory"):
        times = {path: path.stat().st_mtime for path in project.glob("*.jsonl") if path.is_file()}
        earlier = [path for path in times if start <= times[path] < stop - HOUR and path.stem not in known]
        if earlier:
            newest = max(earlier, key=times.get)
            why = f"ended earlier: last write {show_time(times[newest])}, more than 60 min before the stop"
            ended.append((newest.stem, started_in(newest), why))
    return ended
