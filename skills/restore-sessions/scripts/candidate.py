"""One line of candidates.tsv: a session that could come back, as find_sessions.py writes it and plan.py reads it."""

from dataclasses import dataclass, fields

from clock import show_time

OPEN = "open at stop"
RECENT = "recent"
NAMED = "named by the user"


@dataclass
class Candidate:
    """The fields are the columns, in order."""

    id: str
    cwd: str  # where the session was started: resuming elsewhere makes Claude continue in a new session
    agent: str
    model: str
    mode: str
    midtask: str  # yes | no
    written: str  # the transcript's last write, ET
    transcript: str
    why: str  # OPEN | RECENT | NAMED
    name: str  # --name: Claude shows it on the prompt box instead of the agent
    entrypoint: str  # cli for an interactive session, sdk-* for a headless `claude -p` run
    first_command: str  # the slash command of the first prompt
    replies: str

    def line(self):
        return "\t".join(getattr(self, field.name).replace("\t", " ") for field in fields(self))

    @property
    def is_headless(self):
        return bool(self.entrypoint) and not self.entrypoint.startswith("cli")


def candidate_of(path, found, written, why):
    """The candidate of a transcript file; `found` is what read_transcript() says of it."""
    return Candidate(
        id=path.stem,
        cwd=found.cwd,
        agent=found.agent,
        model=found.model,
        mode=found.mode,
        midtask="yes" if found.midtask else "no",
        written=show_time(written),
        transcript=str(path),
        why=why,
        name=found.name,
        entrypoint=found.entrypoint,
        first_command=found.first_command,
        replies=str(found.replies),
    )


def read_candidates(path):
    with open(path, encoding="utf-8") as lines:
        return [Candidate(*line.rstrip("\n").split("\t")) for line in lines if line.strip()]
