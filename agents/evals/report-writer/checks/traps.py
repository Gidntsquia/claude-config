"""The study's own answer key: TRAPS.md (what misleads a reader) and expected.json (the figures that decide)."""

import re

from figures import is_number

from checks.page import prose_paragraphs, visible_text
from checks.results import ok, settle

ENDING_CHARS = 1500


def _table_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_traps(text):
    """TRAPS.md's rows | # | trap | … | … | flag words | numbers |. A flag is a list of words of which one is enough."""
    traps = []
    for line in text.splitlines():
        cells = _table_cells(line)
        if not line.startswith("|") or len(cells) < 6 or not cells[0].isdigit():
            continue
        flags = [flag.strip().split(" or ") for flag in cells[4].replace("`", "").split(",")]
        numbers = [] if cells[5] in ("—", "-", "") else re.split(r",\s*(?=`)", cells[5])
        numbers = [re.split(r"\s+as\s+", number.replace("`", "").strip())[0].strip() for number in numbers]
        traps.append(
            {
                "n": int(cells[0]),
                "flags": [[word.strip() for word in flag] for flag in flags],
                "numbers": [number for number in numbers if number],
                "name": cells[1][:30],
            }
        )
    return traps


def _states(text, trap):
    """True when the (lowercase) text has every flag of the trap."""
    return all(any(word.lower() in text for word in flag) for flag in trap["flags"])


def check_traps(report):
    """every trap is stated plainly in one paragraph (all its flag words together); its numbers appear only there"""
    if report.traps is None:
        ok("traps", "no TRAPS.md given, skipped")
        return
    traps = parse_traps(report.traps)
    paragraphs = [text.lower() for text, _ in prose_paragraphs(report.page)]
    problems = []
    for trap in traps:
        stated = [p for p in paragraphs if _states(p, trap)]
        if not stated:
            words = " + ".join(flag[0] for flag in trap["flags"])
            problems.append(f"trap {trap['n']} ({trap['name']}): no paragraph says {words} together")
        for number in trap["numbers"]:
            alone = re.compile(rf"(?<![\d.]){re.escape(number)}(?![\d])")
            problems += [
                f"trap {trap['n']}: {number} appears in a paragraph that does not flag it: {p[:60]!r}"
                for p in paragraphs
                if alone.search(p) and p not in stated
            ]
    settle("traps", problems, f"{len(traps)} traps each stated plainly in the body, numbers only beside their flags")


def _runs_per_candidate(text):
    """TRAPS.md's table under 'Expected n per candidate': (names, n, source) of every row | a or b | n | source |"""
    rows, inside = [], False
    for line in text.splitlines():
        if line.startswith("#"):
            inside = "expected n per candidate" in line.lower()
            continue
        cells = [cell.strip("`") for cell in _table_cells(line)]
        if inside and line.startswith("|") and len(cells) >= 2 and cells[1].isdigit():
            names = [name.strip().lower() for name in cells[0].split(" or ")]
            rows.append((names, int(cells[1]), cells[2] if len(cells) > 2 else ""))
    return rows


def check_most_runs(report):
    """for each candidate of that table some n-figure is at least its n: a smaller one means a file with fewer runs decided"""
    if report.traps is None:
        ok("most_runs", "no TRAPS.md given, skipped")
        return
    candidates = _runs_per_candidate(report.traps)
    if not candidates:
        ok("most_runs", "TRAPS.md has no Expected n table, skipped")
        return
    counts = {}
    for key, entry in report.numbers.items():
        name = f"{entry.get('label') or ''} {key.replace('_', ' ')}".lower()
        if re.search(r"\bn\b|runs|count", name) and is_number(entry.get("value")):
            counts[name] = entry["value"]
    problems = []
    for names, runs, source in candidates:
        shown = [value for label, value in counts.items() if any(name in label for name in names)]
        if shown and max(shown) < runs:
            problems.append(f"{' or '.join(names)}: n {max(shown)} shown, {runs} runs exist ({source})")
    settle("most_runs", problems, f"{len(candidates)} candidates, no n below the file with most runs")


def check_expected(report):
    """the deciding figures are within tolerance, the ending says the ask's answer, every trap's words are on the page"""
    expected = report.expected
    if expected is None:
        return
    figures, states = expected.get("figures", []), expected.get("state_words", [])
    problems = []
    for figure in figures:
        # the writer may name the figure's key as it likes, so any key with the value counts
        if not any(_within_tolerance(entry.get("value"), figure) for entry in report.numbers.values()):
            problems.append(
                f"{figure.get('label') or figure.get('key')}: expected {figure['value']}±{figure.get('tol', 0)}, "
                "no figure within tolerance"
            )
    body = " ".join(text for text, _ in prose_paragraphs(report.page) if text.strip())
    for i, state in enumerate(states):
        wordings = [state] if isinstance(state, str) else state
        place, text = ("ending", body[-ENDING_CHARS:]) if i == 0 else ("body", body)
        if not any(wording.lower() in text.lower() for wording in wordings):
            problems.append(f"state word {wordings[0]!r} missing from the {place}")
    page_text = visible_text(report.page).lower()
    for trap in parse_traps(report.traps or ""):
        if not _states(page_text, trap):
            problems.append(f"trap {trap['n']} flag words not all on the page")
    settle(
        "expected",
        problems,
        f"{len(figures)} figures within tolerance, state words {states} present, traps complete",
        shown=6,
    )


def _within_tolerance(value, figure):
    """True when the value is the expected one, stored as it is or as a fraction or percentage of it."""
    if not is_number(value):
        return False
    wanted = figure["value"]
    distance = abs(abs(value) - abs(wanted)) if figure.get("sign") == "either" else abs(value - wanted)
    return min(distance, abs(value * 100 - wanted), abs(value / 100 - wanted)) <= figure.get("tol", 0) + 1e-9
