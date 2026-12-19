"""The `## Judged loop` section of the project's plans/PLAN.md."""

import dataclasses
import os
import re

from judged_loop.files import paths_in, pieces_of, read_text, short_hash

HEADING = "## Judged loop"
KEYS = ("Mode", "Wanted", "Capture", "Guard", "Time limit", "References", "Metric", "Direction", "Target")
REQUIRED = {
    "judge": ("Wanted", "Capture", "Guard", "Time limit"),
    "number": ("Metric", "Target", "Guard", "Time limit"),
}
KEY_LINE = re.compile(r"\s*(?:[-*]\s+)?(?:\*\*)?`?(" + "|".join(KEYS) + r")`?(?:\*\*)?:(?:(?:\*\*|`)(?=\s))?\s*(.*)$")
PERSON_LINE = re.compile(r"\s*(?:[-*]\s+)?(?:\*\*)?`?(Rejected|Accepted)`?(?:\*\*)?:(?:(?:\*\*|`)(?=\s))?\s*(.*)$")
ANCHOR_KINDS = {"Rejected": "wrong", "Accepted": "ref"}
SECONDS = {"d": 86400, "h": 3600, "m": 60}


class Refused(Exception):
    """The loop is not switched on, or its section cannot be used."""


@dataclasses.dataclass
class PersonItem:
    """A file or folder that a person judged: a `Rejected:` or `Accepted:` line."""

    number: int  # its place among these lines
    kind: str  # the anchor it becomes: "wrong" or "ref"
    word: str  # "rejected" or "accepted"
    path: str  # as the line gives it
    full_path: str
    words: str  # what the person said about it
    is_reference: bool  # listed under `References:` too: it stays a reference and becomes no anchor
    references: list  # the labels of its files among the references


@dataclasses.dataclass
class Section:
    mode: str
    wanted: str
    capture: str
    guard: str
    time_limit: float  # seconds
    references: list  # [(label, path)]
    person: list  # of PersonItem
    person_hash: str  # None without such lines
    metric: str
    direction: str
    target: str  # as the line gives it
    goal: float  # the target as a score, where lower is better; None in judge mode


def find_root():
    """The nearest folder, from the working folder up, that holds plans/PLAN.md; else the working folder."""
    folder = os.getcwd()
    while not os.path.isfile(os.path.join(folder, "plans", "PLAN.md")):
        parent = os.path.dirname(folder)
        if parent == folder:
            return os.getcwd()
        folder = parent
    return folder


def read_section(root):
    values, person_lines = parse(section_lines(root))
    mode = values.get("mode", "").lower()
    if mode not in REQUIRED:
        refuse(': the "Mode:" line is "judge" or "number"' if "mode" in values else ' has no "Mode:" line')
    for key in REQUIRED[mode]:
        if not values.get(key.lower()):
            refuse(f' has no "{key}:" line')
    time_limit = seconds(values["time limit"])
    if not time_limit:
        refuse(f': "Time limit: {values["time limit"]}" is not a time such as 2h or 90m')
    direction = values.get("direction", "lower").lower()
    goal = goal_of(values["target"], direction) if mode == "number" else None
    listed, references = read_references(root, values.get("references", ""))
    if mode == "number":
        person_lines = []
    return Section(
        mode=mode,
        wanted=values.get("wanted", ""),
        capture=values.get("capture", ""),
        guard=values["guard"],
        time_limit=time_limit,
        references=references,
        person=[person_item(root, number, line, listed, references) for number, line in enumerate(person_lines, 1)],
        person_hash=short_hash("\n".join("\t".join(line) for line in person_lines).encode()) if person_lines else None,
        metric=values.get("metric", ""),
        direction=direction,
        target=values.get("target", ""),
        goal=goal,
    )


def refuse(what):
    raise Refused(f'refused: the "{HEADING}" section{what}')


def section_lines(root):
    """The lines under the last such heading in the plan, so an amendment wins."""
    path = os.path.join(root, "plans", "PLAN.md")
    lines = read_text(path).splitlines() if os.path.isfile(path) else []
    headings = [i for i, line in enumerate(lines) if line.strip() == HEADING]
    if not headings:
        raise Refused(f'refused: plans/PLAN.md has no "{HEADING}" section')
    body = lines[headings[-1] + 1 :]
    end = next((i for i, line in enumerate(body) if re.match(r"#{1,2} ", line)), len(body))
    return body[:end]


def parse(lines):
    """({key: value}, [(Rejected or Accepted, path, words)]); a line without a key goes on the value above it."""
    values = {}
    person_lines = []
    key = None
    for line in lines:
        person = PERSON_LINE.match(line)
        keyed = KEY_LINE.match(line)
        if person:
            key = None
            person_lines.append(parse_person_line(person.group(1), person.group(2)))
        elif keyed:
            key = keyed.group(1).lower()
            values[key] = keyed.group(2).strip()
        elif key and line.strip():
            values[key] += "\n" + line.strip()
    return {key: unquoted(value) for key, value in values.items()}, person_lines


def parse_person_line(name, rest):
    path, _, words = rest.partition("|")
    path = path.strip().strip("`").strip()
    words = words.strip()
    if not path or not words:
        refuse(f' a "{name}:" line is "{name}: <path> | <words>"')
    return name, path, words


def unquoted(value):
    """The value without the one pair of backticks or quotes around it."""
    is_quoted = len(value) > 1 and value[0] == value[-1] and value[0] in '`"' and value.count(value[0]) == 2
    return value[1:-1].strip() if is_quoted else value


def seconds(text):
    parts = re.findall(r"(\d+(?:\.\d+)?)\s*(d|h|m)", text.lower())
    return sum(float(number) * SECONDS[unit] for number, unit in parts)


def goal_of(target, direction):
    if direction not in ("lower", "higher"):
        refuse(': "Direction:" is "lower" or "higher"')
    try:
        goal = float(target)
    except ValueError:
        refuse(f': "Target: {target}" is not a number')
    return -goal if direction == "higher" else goal


def read_references(root, line):
    """(the real path of each item listed, [(label, path)] for every file in them)"""
    listed = []
    files = []
    for path in re.split(r"[,\n]", line):
        path = path.strip().strip("`")
        if not path:
            continue
        full_path = os.path.join(root, path)
        if not os.path.exists(full_path):
            refuse(f': "References:" names {path}, which is not there')
        listed.append(os.path.realpath(full_path))
        files += paths_in(pieces_of(full_path))
    return listed, [(f"reference {i}", path) for i, path in enumerate(files, 1)]


def person_item(root, number, line, listed, references):
    name, path, words = line
    full_path = os.path.realpath(os.path.join(root, path))
    is_reference = full_path in listed
    labels = []
    if is_reference:
        labels = [label for label, file in references if is_within(os.path.realpath(file), full_path)]
    return PersonItem(
        number=number,
        kind=ANCHOR_KINDS[name],
        word=name.lower(),
        path=path,
        full_path=full_path,
        words=words,
        is_reference=is_reference,
        references=labels,
    )


def is_within(path, folder):
    return path == folder or path.startswith(folder + os.sep)
