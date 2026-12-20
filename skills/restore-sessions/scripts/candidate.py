"""One line of candidates.tsv: a session the stop killed, as find_sessions.py writes it and plan.py reads it."""

from dataclasses import dataclass, fields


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
    why: str = ""  # recent | open at stop
    name: str = ""  # --name: Claude shows it on the prompt box instead of the agent
    entrypoint: str = ""  # cli for an interactive session, sdk-* for a headless `claude -p` run
    first_command: str = ""  # the slash command of the first prompt
    replies: str = ""

    def line(self):
        return "\t".join(getattr(self, field.name).replace("\t", " ") for field in fields(self))


REQUIRED_COLUMNS = 8


def read_candidates(path):
    candidates = []
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            columns = line.rstrip("\n").split("\t")
            if len(columns) >= REQUIRED_COLUMNS and columns[0]:
                candidates.append(Candidate(*columns[: len(fields(Candidate))]))
    return candidates
