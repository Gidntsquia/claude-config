"""One thread through the report: the unit of its opening (one run, one generation, one clock time) comes back."""

import re

from checks.page import (
    NOT_WHO_PARAGRAPH,
    NUM_RE,
    body_paragraphs,
    card_sections,
    has_figure,
    headings,
    is_but,
    prose_paragraphs,
    visible_text,
)
from checks.results import bad, ok, settle

DEFINITION = re.compile(
    r"(?:, the | \(that is, |, meaning |, which is |, which means |, i\.e\. )([a-z][a-z' -]+(?: [a-z][a-z' -]+){3,})"
)


def _microcosm_marks(page):
    """What the opening's unit is called on the first card: its [[identifiers]], a run ID in parentheses, a clock time."""
    for body in NOT_WHO_PARAGRAPH.findall((card_sections(page) or [""])[0]):
        text = visible_text(body).strip()
        if is_but(text) or not has_figure(body):
            continue
        marks = [_identifier(m) for m in re.finditer(r'(?:([A-Za-z]+)\s+)?<span class="id">(.*?)</span>', body)]
        marks += re.findall(r"\(((?:[a-z0-9]+[-_])+[a-z0-9]+)\)", text)
        marks += re.findall(r"\b\d\d?:\d\d\b", text)
        marks = [mark for mark in marks if mark]
        if marks:
            return marks
    return []


def _identifier(m):
    """A bare number ("[[7]]") is a name only with the word before it: "generation 7", never "7"."""
    word, identifier = m.group(1), visible_text(m.group(2)).strip()
    if not re.fullmatch(r"\d{1,3}", identifier):
        return identifier
    return f"{word} {identifier}" if word else None


def _first_named(marks, text):
    for mark in marks:
        words = r"\s+".join(re.escape(word) for word in mark.split())
        if re.search(rf"(?<![\w-]){words}(?![\w-])", text, re.I):
            return mark
    return None


def check_ending(report):
    """the last four paragraphs name the microcosm's unit again"""
    marks = _microcosm_marks(report.page)
    if not marks:
        bad(
            "ending",
            "could not find the microcosm's identifiers on card 1 (an [[ident]], a run ID in parentheses or a clock time)",
        )
        return
    tail = " ".join([text for text, _ in body_paragraphs(report.page)][-4:])
    named = _first_named(marks, tail)
    if named:
        ok("ending", f"ending returns to the microcosm ({named!r})")
    else:
        bad("ending", f"the last paragraphs do not name the microcosm's unit ({marks[:4]}): {tail[:80]!r}")


def check_microcosm_thread(report):
    """a middle section names the microcosm's unit, so the sections follow it instead of surveying the arms"""
    marks = _microcosm_marks(report.page)
    if not marks:
        bad("microcosm_thread", "no microcosm identifiers on card 1")
        return
    middle = re.split(r"<h2[^>]*>", report.page)[1:-1]
    if not middle:
        bad("microcosm_thread", "fewer than two sections")
        return
    named = sum(1 for section in middle if _first_named(marks, visible_text(section)))
    if named:
        where = f"{named} of {len(middle)} middle sections"
        ok("microcosm_thread", f"the microcosm's unit ({marks[0]!r}) returns in {where}")
    else:
        bad(
            "microcosm_thread",
            f"none of the {len(middle)} middle sections names the microcosm's unit ({marks[:3]})",
        )


def check_headings_ask(report):
    """every section heading but the last asks the question its section settles, and no two ask the same"""
    heads = headings(report.page)
    if len(heads) < 2:
        bad("headings_ask", f"{len(heads)} section heading(s); a thread needs at least two sections")
        return
    *asking, last = heads
    flat = [h for h in asking if not h.endswith("?")]
    if flat:
        bad(
            "headings_ask",
            f"{len(flat)} of {len(asking)} section headings state a topic instead of asking the next question: {flat[:3]}",
        )
    elif len({re.sub(r"[^a-z ]", "", h.lower()).strip() for h in asking}) < len(asking):
        bad("headings_ask", "two sections ask the same question")
    else:
        ok("headings_ask", f"{len(asking)} question headings, then {last!r}")


def check_terms_once(report):
    """a defining clause (", the stretch after…", "(that is, …") stands once: its first six words twice is a term defined twice"""
    clauses = [
        " ".join(m.group(1).split()[:6]).lower()
        for text, _ in prose_paragraphs(report.page)
        for m in DEFINITION.finditer(NUM_RE.sub(" ", text))
    ]
    twice = [clause for i, clause in enumerate(clauses) if clause in clauses[:i]]
    problems = [f"defined twice: {twice[:4]}"] if twice else []
    settle("terms_once", problems, f"{len(clauses)} defining clauses, each once")
