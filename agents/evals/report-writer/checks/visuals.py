"""Bars, tables, split bars and pairs: a section that compares has one, and its text does not repeat it."""

import re

from report_text import BLOCK_KINDS, ID_RE, KEY_RE

from checks.outline import middle_sections
from checks.results import bad, settle

BLOCK_LINE = re.compile(rf"^::({'|'.join(BLOCK_KINDS)})\b(.*)$", re.M)
FIGURES_THAT_COMPARE = 3


def check_visuals(report):
    """a middle section with three or more figures has a block, or a reason for none in its row of NOTES.md ## Visuals; the
    row names the block the section has; the sentence before a block repeats none of its figures"""
    if report.source is None:
        bad("visuals", "no report.md")
        return
    sections = middle_sections(report.source)
    table = report.notes_section("Visuals")
    problems = ["NOTES.md has no ## Visuals"] if table is None else []
    rows = _visuals_rows(table or "")
    summary, count = [], 0
    for heading, body in sections:
        figures = len(set(KEY_RE.findall(body)))
        blocks = BLOCK_LINE.findall(body)
        kinds = [kind for kind, _ in blocks]
        row = _row_for(heading, rows)
        if table is not None and row is None:
            problems.append(f"## Visuals has no row for {heading!r}")
        problems += [f"{heading!r}: {problem}" for problem in _row_problems(row, kinds, figures)]
        problems += [f"{heading!r}: {problem}" for problem in _block_problems(body)]
        summary.append(f"{figures}k/{'+'.join(kinds) or 'none'}")
        count += len(blocks)
    passed = f"{len(sections)} middle sections ({', '.join(summary)}), {count} blocks, ## Visuals row for each"
    settle("visuals", problems, passed, shown=6)


def _visuals_rows(table):
    """(section, block, reason) of every row | section | block | reason |"""
    rows = []
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        is_row = line.strip().startswith("|") and len(cells) >= 3
        if is_row and not re.match(r"^:?-+:?$", cells[0]) and cells[0].lower() != "section":
            rows.append((cells[0], cells[1].lower(), " ".join(cells[2:]).strip()))
    return rows


def plain_words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def _row_for(heading, rows):
    """The row whose section is (part of) the heading, else the one that shares at least half of the heading's words."""
    wanted = plain_words(heading)
    for row in rows:
        section, whole = " ".join(plain_words(row[0])), " ".join(wanted)
        if section and (section in whole or whole in section):
            return row
    shared = [len(set(wanted) & set(plain_words(row[0]))) for row in rows]
    if shared and max(shared) >= max(2, len(set(wanted)) // 2):
        return rows[shared.index(max(shared))]
    return None


def _row_problems(row, kinds, figures):
    _, block, reason = row or (None, "", "")
    said = next((kind for kind in (*BLOCK_KINDS, "none") if kind in block), None)
    if kinds:
        if row and said not in kinds:
            yield f"## Visuals says {block!r}, the section has {kinds}"
    elif figures >= FIGURES_THAT_COMPARE:
        if said != "none" or len(reason.split()) < 3:
            yield f"{figures} figures and no block" + (f" (## Visuals says {block!r} {reason[:40]!r})" if row else "")
    elif said not in (None, "none"):
        yield f"## Visuals says {block!r}, the section has no block"


def _block_problems(body):
    before = ""  # the last line above that is not empty
    for line in body.splitlines():
        m = BLOCK_LINE.match(line)
        if m:
            kind, spec = m.groups()
            repeated = _block_keys(kind, spec) & set(KEY_RE.findall(before))
            if repeated and not before.startswith(("::", "#")):
                yield f"the sentence before the ::{kind} repeats {sorted(repeated)}"
            if kind == "table":
                yield from _typed_cells(spec)
        if line.strip():
            before = line


def _block_keys(kind, spec):
    """The figures a block shows: written {key}, or bare where its kind takes bare keys."""
    keys = set(KEY_RE.findall(spec))
    first, *rest = spec.split("|")
    if kind in ("bars", "split"):
        keys |= set(re.findall(r"(?<![={\w])([A-Za-z][A-Za-z0-9_]*)(?=\s|$|\|)", first))
    if kind == "split" and rest:
        keys |= set(rest[0].split())
    sides = re.match(r"\s*left=(.+?)\s+right=([^|]+)", spec) if kind == "pair" else None
    if sides:
        keys |= set(f"{sides.group(1)} {sides.group(2)}".split())
    return keys


def _typed_cells(spec):
    for row in spec.split(";;")[1:]:
        for cell in map(str.strip, row.split("|")):
            if not cell.startswith("cap=") and re.search(r"\d", ID_RE.sub("", KEY_RE.sub("", cell))):
                yield f"table cell {cell!r} is not a {{key}}, [[id]] or words"
