#!/usr/bin/env python3
"""Builds a report-writer essay: report.md + numbers.json → report.html + 390 px phone cards.

    python3 -I build.py <report dir> [--data <data dir>] [--no-cards] [--md NEEDS-DATA.md --numbers needs-data.json]

<report dir> holds report.md (the essay) and numbers.json (one entry per figure). --data is the directory the
entries' "file" paths are relative to (default: the parent of <report dir>, i.e. the study's data dir when the
report lives in <data dir>/report/). Writes report.html, cards/NN-<slug>.png (2x of 390 css px) and
cards/measure.json, and fills numbers.json: a null "value" is read from its file and field, and every "derived"
value is recomputed from the keys it names (a stored value that disagrees is replaced and reported).

report.md is Markdown with a few extras:
  {key}       a figure from numbers.json → "value unit" (the only way a number may appear in prose)
  {key@}      the same, followed by the run name in grey
  [[gen 7]]   an identifier (generation, round, run index, exit code): plain text, not a figure
  > text      a blockquote; the first one is the user's ask (<q class="ask">)
  ~ text      where the ask was said (the who line), right after the quote
  ::bars k1 k2 … | hi=k7 | labels=g0 g1 … | cap=…   a bar chart whose labels are figure spans
  ::table h1 | h2 | … ;; {k} | {k} | … ;; … | cap=…   a phone-width table: header cells are words, body cells are
              {key}s, [[id]]s or words (a row's label), one row per ";;"; first column left, figure columns right; a
              column whose keys share a unit prints it once in the header; a digit typed in a cell is a build error;
              a table taller than one card is split across cards with its header repeated
  ::split total | k1 k2 … | labels=a b … | cap=…   one stacked bar for the figure `total`, a segment per key sized by
              its value, each with its label and value; the segments must sum to within 1% of `total` (build error)
  ::pair left=k1 k2 … right=k3 k4 … | labels=A B | id=… | rows=r1 r2 … | cap=…   the same unit under two arms, two
              cards side by side; each lists its keys with a label (rows=, else numbers.json "label") and value, under
              the unit's [[id]] (id=) and the arm label. For the "But" paragraph and again in the ending.
              In labels=/rows= a "_" stands for a space.
  ::checker loops=N raised=N fixed=N open=N tokens=N seconds=N   the checker line (last line of the report)
  ::checker off                                                 when the checker was skipped
  ---         a forced screenful break
Blocks are packed into <section class="card"> screenfuls of at most PACK css px, measured with cards.mjs (next to
this script); a heading, quote or who line sticks to the block after it. Stdlib only, plus Node + playwright for
the cards (cards.mjs finds playwright; set PLAYWRIGHT_DIR if it cannot).

numbers.json entry: {"label", "value", "unit", "fmt", "run", "file", "field"} or {"label", "unit", "fmt",
"derived": {"op": mean|sum|diff|ratio|pct|pct_change|spread|mul|min|max|count, "of": [keys]}}.
"file" is always a file the study shipped, relative to --data; a file inside the report dir (one the writer made, such
as a tally) is refused, because the reader must be able to check every figure against the study's own files. An
aggregate over rows is written in the field: "[?agent=opus][?status=ok].fe_worker|mean" (filters [?k=v], [?k!=v],
[?k~substring], [?k>n], [?k<n]; aggregates |mean |sum |count |min |max |median |stdev |ci95 |first |last).
Ledger: a full build of report.md (not --no-cards, not --md) replaces this <report dir>'s line in
agents/evals/report-writer/ledger.jsonl (or $REPORT_LEDGER) and appends it last: {"ts", "out", "form", "title",
"title_shape", "first_sentence_sha1"}. "form" is the opening form named on NOTES.md's "## Openings" line "pick: <form>" (moment,
log-line, break, expected-vs-got, person); "title_shape" is the title with figures as N and nouns as _ ("The _ that
cost a _"); check.py's opening_ledger fails a title shape equal to either of the two entries before it.
Focus: cards/measure.json gets "words": [{"section", "words"}], one entry per section (the # title's opening card, then
every ## section), counting prose only: block lines (::…), the quote, the who line, headings and the sources line are left
out, a {key} is one word. check.py's focus group (outline_present, outline_match, outline_budget, unasked_once,
focus_findings) compares these to the budgets in the writer's outline.md (| # | heading | ask clause | settles with |
words |) and reads ## Recap and ## Left out there. A --no-cards build updates "words" in an existing measure.json.
--md/--numbers build another Markdown + numbers pair in the same dir (a send-back NEEDS-DATA.md with needs-data.json).
fmt: 2 (two decimals), 0, 1, "int", "," (thousands), "%1" (value is a fraction, printed as a percent with one
decimal). "field": a.b[0].c, [name=x].y, list[-1], [?k=v]...|agg; for a text file, a regex with one capturing group.
"""

import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # `python3 -I` leaves the script's own folder out

from blocks import parse, render
from figures import derive, is_number, is_study_file, load_file, precision, resolve_path, to_number
from ledger import write_ledger
from page import lay_out, measure, named_cards, plain_text, write_page
from printing import BuildError, Figures
from report_text import ledger_path, prose_words, read_text, report_sections, utf8_streams


def fill_values(entries, data, outdir):
    """Read every null value from its file and recompute every derived one, in place. → what to tell the writer"""
    notes = []
    for key, entry in entries.items():
        if "derived" in entry or entry.get("value") is not None or not entry.get("file"):
            continue
        try:
            entry["value"] = _read_value(entry, data, outdir)
        except (LookupError, TypeError, ValueError) as error:
            notes.append(f"{key}: {error}")
    return notes + _derive_values(entries)


def _read_value(entry, data, outdir):
    """The value an entry cites; None when its regular expression matches nothing."""
    path, field = entry["file"], entry["field"]
    if not is_study_file(data, path, outdir):
        raise ValueError(
            f"file {path} is a writer-made data file (inside the report dir or outside --data); "
            "figures come from study files only, use [?k=v]…|mean on the raw file"
        )
    loaded = load_file(data, path)
    if loaded is None:
        raise ValueError(f"file {path} not found")
    kind, content = loaded
    try:
        if kind == "json":
            return to_number(resolve_path(content, field))
        match = re.search(field, content, re.M)
        return to_number(match.group(1)) if match else None
    except (LookupError, TypeError, ValueError, re.error) as error:
        raise ValueError(f"{path} → {field}: {error}") from error


def _derive_values(entries):
    notes, derived = [], []
    for key, entry in entries.items():
        if not entry.get("derived"):
            continue
        unknown = [k for k in entry["derived"].get("of", []) if k not in entries]
        if unknown:
            notes.append(f"{key}: derived of unknown key {unknown}")
        else:
            derived.append((key, entry))
    for _ in range(6):  # a derived figure may name another derived one
        for key, entry in derived:
            rule = entry["derived"]
            values = [to_number(entries[k].get("value")) for k in rule.get("of", [])]
            if not all(map(is_number, values)):
                continue
            try:
                stored, value = entry.get("value"), derive(rule["op"], values)
            except (ArithmeticError, LookupError, ValueError) as error:
                raise BuildError(f"{key}: cannot derive it ({error})") from error
            tolerance = 1e-6 * max(1, abs(value)) + 10 ** -(precision(entry) + 1)
            if stored is not None and abs(float(stored) - value) > tolerance:
                notes.append(f"{key}: stored {stored} replaced by recomputed {value:.6g}")
            entry["value"] = value
    return notes


def section_words(source):
    return [{"section": heading, "words": prose_words(body)} for heading, body in report_sections(source)]


def write_words(outdir, words):
    """Put the sections' word counts into cards/measure.json, when there is one."""
    path = os.path.join(outdir, "cards", "measure.json")
    text = read_text(path)
    if text is not None:
        _write_json(path, {**json.loads(text), "words": words})


def _write_json(path, content):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(content, f, indent=1, ensure_ascii=False)


def make_checker_folder(outdir, blocks):
    """The checker's folder is one of the run's outputs, even when the checker was skipped."""
    folder = os.path.join(outdir, "checker")
    os.makedirs(folder, exist_ok=True)
    skipped = any(block.kind == "checker" and block.body.startswith("off") for block in blocks)
    if skipped and not os.listdir(folder):
        with open(os.path.join(folder, "OFF.txt"), "w", encoding="utf-8") as f:
            f.write("checker: off (built with --no-checker)\n")


def unused_keys(entries, used):
    """The figures that are not on the page and that no figure on the page is derived from."""
    sources = {key for shown in used for key in entries[shown].get("derived", {}).get("of", [])}
    return sorted(set(entries) - used - sources)


def print_build(cards, measured, figures, cards_summary):
    heights = ", ".join(f"{card['slug']} {card['css_height_px']}" for card in measured["cards"])
    charts = ", ".join(f"{chart['kind']} {chart['css_height_px']}" for chart in measured.get("blocks", []))
    unused = unused_keys(figures.entries, figures.used)
    parts = [f"{len(cards)} cards ({heights})", f"{len(figures.used)} figures used of {len(figures.entries)}"]
    if unused:
        parts.append(f"unused keys: {', '.join(unused[:12])}{' …' if len(unused) > 12 else ''}")
    if charts:
        parts.append(f"blocks: {charts}")
    print("build: " + "; ".join([*parts, cards_summary]))


def build(args):
    outdir = os.path.abspath(args.outdir)
    data = os.path.abspath(args.data) if args.data else os.path.dirname(outdir)
    is_report = args.md == "report.md"  # the other file it builds is a send-back, NEEDS-DATA.md
    source = _read_input(os.path.join(outdir, args.md))
    numbers_path = os.path.join(outdir, args.numbers)
    entries = json.loads(_read_input(numbers_path))

    for note in fill_values(entries, data, outdir):
        print(f"numbers: {note}")
    _write_json(numbers_path, entries)

    blocks, figures = parse(source), Figures(entries)
    items = render(blocks, figures)
    heading = next((html.unescape(plain_text(item.html)) for item in items if item.kind == "h1"), None)
    title = os.path.basename(os.path.dirname(outdir) or outdir) if heading is None else heading
    page_path = os.path.join(outdir, "report.html" if is_report else os.path.splitext(args.md)[0] + ".html")
    if args.no_cards:
        cards = named_cards([[item for item in items if item.kind != "break"]])
    else:
        cards = named_cards(lay_out(blocks, figures, page_path, title))
    write_page(page_path, cards, title)
    if is_report:
        make_checker_folder(outdir, blocks)
    words = section_words(source)

    if args.no_cards:
        if is_report:
            write_words(outdir, words)
        used = f"{len(figures.used)} figures used of {len(entries)}"
        print(f"build: {len(cards)} card(s), {used}; no cards (--no-cards)")
        return
    measured, cards_summary = measure(page_path, "phone")
    print_build(cards, measured, figures, cards_summary)
    if is_report:
        write_words(outdir, words)
        print("words: " + ", ".join(f"{section['section'][:24]} {section['words']}" for section in words))
        row = write_ledger(outdir, blocks)
        form = row["form"] or "NO FORM (NOTES.md ## Openings lacks a pick: line)"
        print(f"ledger: {form} | {row['title_shape']} → {ledger_path()}")


def _read_input(path):
    text = read_text(path)
    if text is None:
        shown = path.replace("\\", "/")  # printed with forward slashes on Windows too
        raise BuildError(f"no {shown}")
    return text


def main():
    utf8_streams()
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("outdir")
    parser.add_argument("--data")
    parser.add_argument("--no-cards", action="store_true")
    parser.add_argument("--md", default="report.md")
    parser.add_argument("--numbers", default="numbers.json")
    try:
        build(parser.parse_args(argv))
    except BuildError as error:
        sys.exit(f"build.py: {error}")


if __name__ == "__main__":
    main()
