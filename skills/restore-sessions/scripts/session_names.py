"""What the user calls a session: its project and agent, and which session a few typed words mean."""

import re
from pathlib import Path

from candidate import NAMED, candidate_of
from transcript import read_beginning, read_transcript, transcripts

# words around a name: "also open the web shop worker session too"
FILLER = set(
    "a add again agent also an and another as be bring called except for from i in keep me my not of on one open please "
    "project regardless reopen repo restore resume session sessions should that the there this to too want well with".split()
)


def project_of(cwd):
    """The top of the git repo a folder is in, else the folder."""
    real = Path(cwd).resolve()
    return next((folder for folder in (real, *real.parents) if (folder / ".git").exists()), real)


def label(session):
    """`<project> <agent>` of a candidate, a planned pane or a transcript; `<project> claude` without an agent."""
    return f"{project_of(session.cwd).name} {session.agent or 'claude'}"


def words_of(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def is_named(session, words):
    """Every word is one of the project, the agent or the session's --name, or a piece of the project's name."""
    project = project_of(session.cwd).name
    known = set(words_of(f"{label(session)} {session.name}"))
    joined = "".join(words_of(project))
    return all(word in known or (len(word) > 3 and word in joined) for word in words)


def best_named(sessions, text):
    """The session the words mean: the first with exactly that label, else the first they fit. None: no such one."""
    words = [word for word in words_of(text) if word not in FILLER]
    fitting = [session for session in sessions if words and is_named(session, words)]
    exact = (session for session in fitting if words_of(label(session)) == words)
    return next(exact, fitting[0] if fitting else None)


class Library:
    """Every session with a transcript, whenever it ended."""

    def __init__(self, projects):
        self._projects = projects

    def _files(self):
        """Newest first."""
        found = transcripts(self._projects) if self._projects.is_dir() else ()
        return sorted((path for _, path in found), key=lambda path: path.stat().st_mtime, reverse=True)

    def by_id(self, prefix):
        return [self._candidate(path) for path in self._files() if path.stem.startswith(prefix)]

    def by_name(self, text, leave_out):
        """The newest interactive session with a reply the words name. `leave_out`: ids it may not be."""
        sessions = []
        for path in self._files():
            beginning = read_beginning(path) if path.stem not in leave_out else None
            if beginning and not beginning.is_headless and beginning.cwd and Path(beginning.cwd).is_dir():
                sessions.append(beginning)
        while sessions:
            named = best_named(sessions, text)
            if named is None:
                return None
            candidate = self._candidate(Path(named.path))
            if candidate.replies != "0":
                return candidate
            sessions.remove(named)
        return None

    @staticmethod
    def _candidate(path):
        return candidate_of(path, read_transcript(path), path.stat().st_mtime, NAMED)
