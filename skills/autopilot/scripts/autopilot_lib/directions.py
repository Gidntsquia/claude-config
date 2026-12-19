"""The directive and the directions: what the user asked for, and the plan each builder follows in a phase."""

import os
import re
from itertools import combinations

from .files import read
from .runs import phase_round, round_rec
from .wording import clip, flat, same

DIRECTION_WORDS = 150
TOO_ALIKE = 0.5  # the share of words two directions may have in common, names taken out, before they count as one plan
STOP_WORDS = set(
    """a an the and or but nor of to in on at by for with from into onto as is are was were be been being it its
this that these those each every any all both either one two three than then so such no not only own same other
others more most less least very can will would should could may might must do does did done has have had
which who whom whose what when where while how there here their them they he she his her you your we our us
i me my if else also just about over under up down out off again once way""".split()
)


def directive_parts(run):
    """(the directive above its first `## Phase <n>` heading, {n: that phase's section})"""
    text = read(os.path.join(run, "DIRECTIVE.md"))
    heads = list(re.finditer(r"(?m)^##\s+Phase\s+(\d+)\b.*$", text))
    ends = [head.start() for head in heads[1:]] + [len(text)]
    sections = {int(head.group(1)): text[head.start() : end].strip() for head, end in zip(heads, ends)}
    return (text[: heads[0].start()] if heads else text).strip(), sections


def phase_directive(run, phase):
    """the directive as a prompt shows it to who works on one phase"""
    head, sections = directive_parts(run)
    return f"## Directive\n\n{head}\n\n{sections.get(phase) or f'## Phase {phase}'}\n\n"


def idea(run):
    """the user's idea in their words: the first quoted text of the first bullet under DIRECTIVE.md's "The user's
    words"; in a directive without that heading, its first quoted text"""
    text = read(os.path.join(run, "DIRECTIVE.md"))
    heading = re.search(r"(?im)^#+\s*The user[’']s words\s*$", text)
    if heading:
        text = re.split(r"(?m)^#+\s", text[heading.end() :], maxsplit=1)[0]
        bullet = re.search(r"(?ms)^\s*[-*]\s+(.*?)(?=^\s*[-*]\s|\Z)", text)
        text = bullet.group(1) if bullet else text
    quoted = re.search(r'["“]([^"”]+)["”]', flat(text))
    return quoted.group(1).strip() if quoted else ""


def direction(run, phase, k):
    """builder k's direction for a phase, from directions/p<phase>/b<k>.md: {"name", "direction", "text"} (the text is
    the two opening lines and at most DIRECTION_WORDS words after them); {} when the file is missing or does not open
    with a `Name:` and a `Direction:` line"""
    lines = read(os.path.join(run, "directions", f"p{phase}", f"b{k}.md")).strip().splitlines()
    opening = re.match(r"Name:\s*(\S.*)\nDirection:\s*(\S.*)$", "\n".join(lines[:2]))
    if not opening:
        return {}
    name, way = flat(opening.group(1)), flat(opening.group(2))
    rest = "\n".join(lines[2:]).strip()
    if len(rest.split()) > DIRECTION_WORDS:
        rest = " ".join(rest.split()[:DIRECTION_WORDS])
    text = f"Name: {name}\nDirection: {way}" + (f"\n\n{rest}" if rest else "")
    return {"name": name, "direction": way, "text": text}


def origin(st, k, rnd):
    """the builder whose direction build k of round rnd follows: its own in a phase's first round; after a restart
    inside the phase every build goes on from one version, so it follows the direction that version was built by"""
    while phase_round(st, rnd) > 1 and round_rec(st, rnd).get("from"):
        k, rnd = int(round_rec(st, rnd)["from"][1:]), rnd - 1
    return k


def plan_words(text, names):
    """the words that carry a direction's plan: lower case, a plural's s dropped, without numbers, the builders'
    names and the small words every sentence has"""
    words = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word.isdigit() or word in STOP_WORDS or word in names:
            continue
        is_plural = len(word) > 3 and word.endswith("s") and not word.endswith("ss")
        words.append(word[:-1] if is_plural else word)
    return words


def directions_wrong(run, phase, n):
    """'' when each of the n builders has a direction file for the phase and the directions differ in substance: no two
    `Name:` or `Direction:` lines are equal, no two `Direction:` lines differ only in the builders' names (or
    numbers), and no two directions share TOO_ALIKE of their words once the names are taken out; else what is
    wrong, in words the direction session can act on"""
    got = {k: direction(run, phase, k) for k in range(1, n + 1)}
    for k, found in got.items():
        if not found:
            return (
                f"directions/p{phase}/b{k}.md is missing, or its first two lines are not `Name: ...` "
                "and `Direction: ...`"
            )
    pairs = list(combinations(got, 2))
    return _equal_lines(got, pairs) or _equal_plans(got, pairs)


def _equal_lines(got, pairs):
    for field in ("name", "direction"):
        for i, j in pairs:
            if same(got[i][field], got[j][field]):
                return (
                    f"b{i}.md and b{j}.md have the same `{field.capitalize()}:` line ({clip(got[i][field], 80)}); "
                    "every builder needs its own"
                )
    return ""


def _equal_plans(got, pairs):
    names = {word for found in got.values() for word in re.findall(r"[a-z0-9]+", found["name"].lower())}
    for i, j in pairs:
        if plan_words(got[i]["direction"], names) == plan_words(got[j]["direction"], names):
            return (
                f"the `Direction:` lines of b{i}.md and b{j}.md differ only in their names "
                f"({clip(got[i]['direction'], 80)}); each builder needs a different plan, not a different label"
            )
    plans = {k: set(plan_words(found["text"].split("\n", 1)[1], names)) for k, found in got.items()}
    for i, j in pairs:
        either = plans[i] | plans[j]
        share = len(plans[i] & plans[j]) / len(either) if either else 0
        if share >= TOO_ALIKE:
            return (
                f"b{i}.md and b{j}.md share {round(100 * share)}% of their words once the names are taken out; each "
                "builder needs a plan of its own: where it begins, what it builds that the others do not"
            )
    return ""
