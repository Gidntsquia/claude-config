"""The report-checker's findings: closed in NOTES.md, and the line about them at the end of the page."""

import os
import re

from report_text import report_sections

from checks.outline import middle_sections
from checks.page import one_line, visible_text
from checks.results import bad, ok, settle
from checks.visuals import plain_words

FOCUS_KINDS = ("advances", "restates", "tours", "mechanism", "data-shape")
CLOSED = re.compile(r"fixed\b|rejected:\s*\S", re.I)
HEADING_CHARS = 30  # a ## Focus row may shorten its section's heading to this


def check_checker_line(report):
    """the page ends with the checker's status line, and checker/ holds what it stands on"""
    m = re.search(r'<p[^>]*id="checked"[^>]*>(.*?)</p>', report.page, re.S)
    if not m:
        bad("checker_line", "no checker line (::checker in report.md)")
        return
    line = visible_text(m.group(1)).strip()
    after = visible_text(report.page[m.end() :]).strip()
    missing = [word for word in ("loop", "raised", "fixed", "open", "tokens", "wall") if word not in line]
    absent = [name for name in ("findings.json", "cold.md") if not os.path.exists(report.path("checker", name))]
    if after:
        bad("checker_line", f"not the last line: {after[:40]!r}")
    elif line == "checker: off":
        ok("checker_line", line)
    elif missing:
        bad("checker_line", f"lacks {missing}: {line[:80]!r}")
    elif absent:
        bad("checker_line", f"checker/{absent[0]} missing")
    else:
        ok("checker_line", line[:90])


def check_checker_rows(report):
    """a claim finding is closed when its row of NOTES.md ## Checker has a cell that starts "fixed" or "rejected: <reason>";
    an open `high` one fails"""
    if report.findings is None:
        return  # the checker did not run, or focus_findings says that its file is not JSON
    findings = [finding for finding in report.findings if "focus" not in finding]
    if not findings:
        ok("checker_rows", "no claim findings")
        return
    rows = _checker_rows(report.notes_section("Checker") or "")
    high, others = [], 0
    for finding in findings:
        mine = [row for row in rows if _is_about(row[1], finding)]
        if any(CLOSED.match(cell) for row in mine for cell in row):
            continue
        if str(finding.get("severity", "")).lower() != "high":
            others += 1
            continue
        name = _key_of(finding) or str(finding.get("claim", ""))[:40]
        fault = "row has no 'fixed' / 'rejected: <reason>' cell" if mine else "no ## Checker row"
        high.append(f"{name!r}: {fault}")
    if high:
        bad("checker_rows", f"{len(high)} high finding(s) open: " + "; ".join(high[:4]))
    else:
        counts = f"{len(findings)} claim findings, 0 high open, {others} medium/low without a closing cell"
        ok("checker_rows", counts)


def _checker_rows(table):
    """The cells of every row under the table's header."""
    lines = [line.strip() for line in table.splitlines() if line.strip().startswith("|")]
    lines = [line for line in lines if not re.match(r"^\|[\s:|-]+\|?$", line)]
    rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines[1:]]
    return [row for row in rows if len(row) > 1]


def _key_of(finding):
    key = finding.get("key")
    return "" if key in (None, "None") else str(key)


def _is_about(cell, finding):
    """True when a row's second cell names the finding's figure, or starts with or stands in its claim."""
    cell, claim, key = (" ".join(plain_words(str(text))) for text in (cell, finding.get("claim", ""), _key_of(finding)))
    if key and f" {key} " in f" {cell} ":
        return True
    return bool(claim) and (claim[:30] in cell or (len(cell) > 8 and cell in claim))


def check_focus_findings(report):
    """no section that the checker found off the ask is still in the report; every middle section has its focus finding and,
    once built, its NOTES.md ## Focus row; no paragraph opens as a summary; NOTES.md ends with the outline's recap"""
    if report.source is None:
        bad("focus_findings", "no report.md")
        return
    middle = [one_line(heading) for heading, _ in middle_sections(report.source)]
    findings = report.findings or []
    focus = [finding for finding in findings if "focus" in finding]
    cut = _cut_sections(focus, report)
    problems = ["checker/findings.json is not JSON"] if report.findings_unreadable else []
    problems += _focus_problems(focus, cut, report)
    recaps = [finding for finding in findings if str(finding.get("claim") or "").strip().lower() == "recap"]
    if "recap" not in (report.notes_section("Checker") or "").lower():
        problems += ["a 'recap' finding has no NOTES.md ## Checker row" for _ in recaps]
    unscored = [h for h in middle if h not in [_section_of(finding) for finding in focus]] if focus else []
    if unscored:
        more = f" and {len(unscored) - 1} more" if len(unscored) > 1 else ""
        problems.append(f"no focus finding for {unscored[0][:40]!r}{more}")
    problems += _summary_openers(report.source)
    if report.built:
        problems += _notes_problems(middle, report)
    settle("focus_findings", problems, _focus_summary(focus, cut, report), shown=6)


def _section_of(finding):
    return one_line(str(finding.get("section", "")))


def _cut_sections(focus, report):
    """The sections with a finding other than "advances" that are no longer in the report or its outline."""
    in_report = {one_line(heading) for heading, _ in report_sections(report.source)}
    named = [_section_of(finding) for finding in focus if finding.get("focus") != "advances"]
    return [heading for heading in named if heading not in in_report and not report.outline_row(heading)]


def _focus_problems(focus, cut, report):
    for finding in focus:
        kind, section = finding.get("focus"), _section_of(finding)
        name = repr(section[:40])
        if kind not in FOCUS_KINDS:
            yield f"finding for {name} has focus {kind!r}, not one of {', '.join(FOCUS_KINDS)}"
        if kind == "advances":
            continue
        if section not in cut:
            yield f"{name} is {kind} and still in the report"
        elif not _has_focus_row(section, report):
            yield f"{name} was cut ({kind}) but NOTES.md ## Focus has no row for it"


def _has_focus_row(section, report):
    notes = " ".join(plain_words(report.notes_section("Focus") or ""))
    return bool(notes) and " ".join(plain_words(section))[:HEADING_CHARS] in notes


def _summary_openers(source):
    for heading, body in middle_sections(source):
        for paragraph in re.split(r"\n\s*\n", body):
            m = re.match(r"\s*(Overall|In summary|In short|To recap)\b", paragraph)
            if m:
                yield f"{heading[:30]!r}: a paragraph opens with {m.group(1)!r}"


def _notes_problems(middle, report):
    if report.notes_section("Focus") is None:
        yield "NOTES.md has no ## Focus"
    else:
        without = [heading for heading in middle if not _has_focus_row(heading, report)]
        if without:
            yield f"NOTES.md ## Focus has no row for {without[0][:40]!r}"
    recap = report.outline["recap"] if report.outline else ""
    if not one_line(report.notes or "").endswith(recap):
        yield "NOTES.md does not end with outline.md's recap verbatim"


def _focus_summary(focus, cut, report):
    if focus:
        advances = sum(1 for finding in focus if finding.get("focus") == "advances")
        names = f", cut on a finding: {', '.join(heading[:30] for heading in cut)}" if cut else ""
        return f"{len(focus)} focus findings, {advances} advances{names}"
    ran = report.findings is not None
    none = "no focus entries in findings.json" if ran else "no focus findings (checker off or not run)"
    return none if report.built else f"{none}; not in the ledger, NOTES.md ## Focus not required"
