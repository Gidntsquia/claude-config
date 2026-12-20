"""One line of plan.tsv: what a pane holds once apply.sh has run."""

from dataclasses import dataclass, fields


@dataclass
class PlannedPane:
    """The fields are the columns, in order."""

    target: str  # S:W.P
    role: str  # pet | claude
    how: str  # new pane | idle shell reused | existing pet
    key: str  # the pane id, or new:<n>
    id: str = ""
    cwd: str = ""
    agent: str = ""
    model: str = ""
    mode: str = ""
    midtask: str = ""
    pet: str = ""
    name: str = ""  # a pet's line has no such column

    def line(self):
        columns = [getattr(self, field.name) for field in fields(self)]
        return "\t".join(columns[:-1] if self.role == "pet" else columns)


def read_plan(path):
    with open(path, encoding="utf-8") as lines:
        return [PlannedPane(*line.rstrip("\n").split("\t")) for line in lines]
