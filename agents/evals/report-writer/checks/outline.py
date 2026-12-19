"""outline.md, the plan written before the prose: its rows, and the report's sections, budgets and left-out items against it."""

import re

from report_text import KEY_RE, NOT_PROSE, markdown_section, prose_words, report_sections

from checks.page import one_line, sentences
from checks.results import bad, ok, settle

LENGTH_CAP = {"short": 600, "long": 1100}  # words of the middle sections together
OVER_BUDGET = 1.15
LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+(?=\S)")
NUMBER_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def parse_outline(text):
    """{"recap", "rows": [{n, heading, clause, keys, words}], "left_out": [(name, reason)], "has_left_out", "has_title"}"""
    left_out = markdown_section(text, "Left out")
    return {
        "recap": one_line(markdown_section(text, "Recap") or ""),
        "rows": _outline_rows(markdown_section(text, "Sections") or ""),
        "left_out": _left_out_items(left_out or ""),
        "has_left_out": left_out is not None,
        "has_title": bool(re.search(r"^# Outline\s*$", text, re.M)),
    }


def _outline_rows(table):
    rows = []
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        is_row = line.strip().startswith("|") and len(cells) >= 5
        if not is_row or re.match(r"^:?-+:?$", cells[0]) or cells[1].lower() == "heading":
            continue
        budget = re.search(r"\d+", cells[4])
        rows.append(
            {
                "n": cells[0],
                "heading": _unquoted(cells[1]),
                "clause": _unquoted(cells[2]),
                "keys": re.findall(r"\{([A-Za-z0-9_]+)\}", cells[3]) or re.findall(r"[A-Za-z][A-Za-z0-9_]*", cells[3]),
                "words": int(budget.group(0)) if budget else None,
            }
        )
    return rows


def _left_out_items(text):
    items = []
    for item in re.findall(r"^\s*[-*]\s+(.+)$", text, re.M):
        name, *reason = re.split(r"\s+(?:—|–|-)\s+|:\s+", item, maxsplit=1)
        items.append((_unquoted(name), reason[0].strip() if reason else ""))
    return items


def _unquoted(cell):
    return cell.strip().strip("`").strip().strip('"“”').strip()


def body_sentences(source):
    """Every sentence of the report's prose: the quote, who line, headings, blocks, sources and checker lines left out."""
    found = []
    for paragraph in re.split(r"\n\s*\n", source):
        lines = [line for line in paragraph.splitlines() if line.strip() and not line.strip().startswith(NOT_PROSE)]
        found += sentences(" ".join(lines))
    return found


def middle_sections(source):
    """(heading, body) of the sections between the opening card and the ending"""
    return report_sections(source)[1:-1]


def _length_word(report):
    """The word NOTES.md's ## Length starts with, short or long, else None."""
    m = re.match(r"\W*(short|long)\b", (report.notes_section("Length") or "").lower())
    return m.group(1) if m else None


def quantities(report):
    """The quantities of question.txt as NOTES.md's ## Length lists them, one per "- " or "1. " line."""
    lines = (report.notes_section("Length") or "").splitlines()
    return [LIST_ITEM.sub("", line).strip() for line in lines if LIST_ITEM.match(line)]


def _missing_file(report):
    """Why a check of the report against its outline cannot run, else None."""
    if report.outline is None:
        return "no outline.md"
    return "no report.md" if report.source is None else None


def check_outline_present(report):
    """a recap of three sentences with a figure, a row per section with its clause of the ask, its keys and its word budget,
    and a reason for everything left out"""
    outline = report.outline
    if outline is None:
        bad("outline_present", "no outline.md in the report dir")
        return
    problems = [] if outline["has_title"] else ["no '# Outline' line"]
    recap_sentences = len(sentences(outline["recap"]))
    if recap_sentences != 3:
        problems.append(f"## Recap has {recap_sentences} sentences (needs exactly three)")
    if not any(key in report.numbers for key in re.findall(r"\{([A-Za-z0-9_]+)\}", outline["recap"])):
        problems.append("## Recap names no {key} from numbers.json (the deciding figure)")
    quoted = [line[2:] for line in (report.source or "").splitlines() if line.startswith("> ")]
    ask = one_line(" ".join(quoted))
    if not ask:
        problems.append("report.md has no quoted ask (> …) to match clauses against")
    rows = outline["rows"]
    if len(rows) < 3:
        problems.append(f"## Sections has {len(rows)} rows (opening, middle sections and ending need at least three)")
    problems += [problem for row in rows for problem in _row_problems(row, ask, report.numbers)]
    middle = rows[1:-1]
    for row in middle:
        if row["words"] is not None and not 60 <= row["words"] <= 180:
            problems.append(f"middle row {row['heading'][:40]!r}: budget {row['words']} words (60-180)")
    length = _length_word(report)
    total = sum(row["words"] or 0 for row in middle)
    if length and total > LENGTH_CAP[length]:
        problems.append(f"middle budgets sum to {total} words, over the {length} cap of {LENGTH_CAP[length]}")
    if not outline["has_left_out"]:
        problems.append("no ## Left out section")
    for name, reason in outline["left_out"]:
        if not 1 <= len(reason.split()) <= 8:
            problems.append(f"## Left out {name!r}: reason must be 1-8 words (has {len(reason.split())})")
    cap = f"cap {LENGTH_CAP[length]}, {length}" if length else "NOTES.md has no ## Length, cap not checked"
    settle(
        "outline_present",
        problems,
        f"recap 3 sentences, {len(rows)} rows with clauses from the ask, middle budgets {total} words ({cap}), "
        f"{len(outline['left_out'])} left out",
        shown=6,
    )


def _row_problems(row, ask, numbers):
    name = f"row {row['n']} {row['heading'][:40]!r}"
    clause = one_line(row["clause"])
    if not clause:
        yield f"{name}: empty ask clause"
    elif ask and clause not in ask:
        yield f"{name}: clause {clause[:50]!r} is not a verbatim fragment of the quoted ask"
    elif len(clause.split()) > 12:
        yield f"{name}: clause is {len(clause.split())} words (at most 12)"
    if not 1 <= len(row["keys"]) <= 2:
        yield f"{name}: {len(row['keys'])} settling keys (needs one or two)"
    missing = [key for key in row["keys"] if key not in numbers]
    if missing:
        yield f"{name}: keys not in numbers.json: {missing}"
    if row["words"] is None:
        yield f"{name}: no word budget"


def check_outline_match(report):
    """the report's title and section headings are the outline's heading column, one to one and in order"""
    missing = _missing_file(report)
    if missing:
        bad("outline_match", missing)
        return
    headings = [heading for heading, _ in report_sections(report.source)]
    planned = [row["heading"] for row in report.outline["rows"]]
    for i in range(max(len(headings), len(planned))):
        has = headings[i] if i < len(headings) else None
        wants = planned[i] if i < len(planned) else None
        if has is None or wants is None or one_line(has) != one_line(wants):
            unplanned = has is not None and one_line(has) not in map(one_line, planned)
            note = " (a section with no outline row)" if wants is None or unplanned else ""
            where = "title" if i == 0 else f"section {i}"
            bad("outline_match", f"{where}: report.md has {has!r}, outline.md row {i + 1} has {wants!r}{note}")
            return
    sections = len(headings) - 1
    ok("outline_match", f"{len(headings)} headings (title + {sections} sections) equal the outline rows in order")


def check_outline_budget(report):
    """a middle section's prose is at most 15 % over its row's budget, and all of them together are within the Length cap"""
    missing = _missing_file(report)
    if missing:
        bad("outline_budget", missing)
        return
    counted = {one_line(heading): prose_words(body) for heading, body in report_sections(report.source)}
    measured = {one_line(w["section"]): w["words"] for w in (report.measure or {}).get("words", [])}
    words = measured or counted
    origin = "measure.json" if measured else "report.md (measure.json has no words)"
    problems, pairs, total = [], [], 0
    for heading, _ in middle_sections(report.source):
        heading = one_line(heading)
        name, count = repr(heading[:40]), words.get(heading)
        if count is None:
            problems.append(f"{name}: no word count in {origin}")
            continue
        if counted[heading] != count:
            problems.append(f"{name}: measure.json says {count} words, report.md has {counted[heading]} (rebuild)")
        budget = (report.outline_row(heading) or {}).get("words")
        if budget is None:
            problems.append(f"{name}: no outline row with a budget")
        elif count > budget * OVER_BUDGET:
            problems.append(f"{name}: {count} words over budget {budget} x 1.15 = {int(budget * OVER_BUDGET)}")
        pairs.append(f"{count}/{budget}")
        total += count
    length = _length_word(report)
    if length and total > LENGTH_CAP[length]:
        problems.append(f"middle prose is {total} words, over the {length} cap of {LENGTH_CAP[length]}")
    cap = f" (cap {LENGTH_CAP[length]})" if length else ""
    passed = f"middle sections words/budget {', '.join(pairs)}, total {total}{cap}, from {origin}"
    settle("outline_budget", problems, passed, shown=6)


def check_unasked_once(report):
    """an arm, mechanism or figure named under ## Left out stands in at most one sentence of the body"""
    missing = _missing_file(report)
    if missing:
        bad("unasked_once", missing)
        return
    body = body_sentences(report.source)
    problems, counts = [], []
    for name, _ in report.outline["left_out"]:
        named = [sentence for sentence in body if names_item(sentence, name)]
        counts.append(f"{name} {len(named)}")
        if len(named) > 1:
            shown = " | ".join(sentence[:50] for sentence in named[:3])
            problems.append(f"{name!r} in {len(named)} sentences: {shown}")
    settle("unasked_once", problems, ", ".join(counts) or "## Left out is empty", shown=5)


def names_item(sentence, name):
    """True when the sentence holds the name as a whole word, or the figure when the name is a {key}."""
    key = re.fullmatch(r"\{([A-Za-z0-9_]+)\}", name)
    if key:
        return key.group(1) in KEY_RE.findall(sentence)
    return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", KEY_RE.sub("N", sentence), re.I) is not None


def check_length_from_ask(report):
    """NOTES.md ## Length lists the quantities question.txt names, says how many, and says long for four or more; the outline
    has one middle row per quantity, in order, except for those marked cut or folded"""
    listed = quantities(report)
    if not listed and not report.built:
        ok(
            "length_from_ask",
            "NOTES.md ## Length has no quantity list and the report is not in the ledger (written before this rule), skipped",
        )
        return
    text = report.notes_section("Length")
    if text is None:
        bad("length_from_ask", "NOTES.md has no ## Length")
        return
    word, count = _length_word(report), len(listed)
    problems = []
    if not count:
        problems.append(
            "## Length lists no quantities (one '- <quantity> — {key}' line per measurable thing question.txt names)"
        )
    if word is None:
        problems.append("## Length does not start with short or long")
    elif count and word != ("long" if count >= 4 else "short"):
        problems.append(f"## Length says {word} for {count} quantities (four or more is long, fewer is short)")
    if count and not _says_count(text, count):
        problems.append(f"## Length does not say the count ({count})")
    kept = [item for item in listed if not re.search(r"\((?:cut|folded)\b", item, re.I)]
    if report.outline is None:
        problems.append("no outline.md")
    else:
        problems += _quantity_row_problems(kept, report.outline["rows"][1:-1], cut=count - len(kept))
    settle("length_from_ask", problems, f"{count} quantities listed, {word}, {len(kept)} middle rows", shown=5)


def _says_count(text, count):
    prose = " ".join(line for line in text.lower().splitlines() if not LIST_ITEM.match(line))
    said = re.findall(r"\b\d+\b", prose)
    said += [str(NUMBER_WORDS.index(word)) for word in re.findall(r"[a-z]+", prose) if word in NUMBER_WORDS]
    return count in map(int, said)


def _quantity_row_problems(kept, rows, cut):
    if len(rows) != len(kept):
        note = f" ({cut} cut)" if cut else ""
        yield f"outline.md has {len(rows)} middle rows, ## Length lists {len(kept)} quantities{note}"
    for i, (item, row) in enumerate(zip(kept, rows), 1):
        keys = re.findall(r"\{([A-Za-z0-9_]+)\}", item)
        if keys and not set(keys) & set(row["keys"]):
            heading = row["heading"][:40]
            yield f"quantity {i} {item[:40]!r} names {keys}, row {heading!r} settles with {row['keys']}"
