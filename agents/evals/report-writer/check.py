#!/usr/bin/env python3
"""Mechanical checks for a report-writer report: the report's figures against the study's files, then its wording and layout.

    python3 -I check.py <outdir> [--data <data dir>] [--traps <TRAPS.md>] [--expected <expected.json>] [--mode desktop|phone]

<outdir> holds report.md, numbers.json, NOTES.md, outline.md, report.html and cards/measure.json (from build.py). --data is
the folder that numbers.json's "file" paths are relative to (default: the folder above <outdir>). --prose is accepted and
changes nothing. Prints one line per check, "PASS <name>" or "FAIL <name>: <why>", then "check.py: PASS" or
"check.py: FAIL (<names>)" with exit 1.
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
# -I leaves the script's own folder out; the report builder's modules are what "printed the way build.py prints it" means
sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "report-writer")]

from checks.cards import (  # noqa: E402
    check_ask_quote,
    check_card1,
    check_cards,
    check_ellipsis,
    check_lead_answer,
    check_no_summary_sections,
    check_paragraphs,
    check_prose_shape,
)
from checks.checker import check_checker_line, check_checker_rows, check_focus_findings  # noqa: E402
from checks.numbers import (  # noqa: E402
    check_figures_resolve,
    check_numbers_match_sources,
    check_numbers_on_page,
    check_one_value,
)
from checks.opening import check_opening_ledger, check_opening_subject  # noqa: E402
from checks.outline import (  # noqa: E402
    check_length_from_ask,
    check_outline_budget,
    check_outline_match,
    check_outline_present,
    check_unasked_once,
)
from checks.page import NUM_RE  # noqa: E402, F401
from checks.report import Report  # noqa: E402
from checks.results import fails, out_lines  # noqa: E402
from checks.slips import check_doubled_unit, check_machinery_aside, check_split_sliver  # noqa: E402
from checks.style import check_style  # noqa: E402
from checks.thread import check_ending, check_headings_ask, check_microcosm_thread, check_terms_once  # noqa: E402
from checks.traps import check_expected, check_most_runs, check_traps  # noqa: E402
from checks.visuals import check_visuals  # noqa: E402
from checks.voice import AI_TELLS, INFLATED_RE, check_ai_tells, check_voice, check_voice_prose  # noqa: E402, F401
from report_text import utf8_streams  # noqa: E402

# AI_TELLS, INFLATED_RE, NUM_RE, check_numbers_match_sources, fails and out_lines are read from this file by test harnesses
# outside this repo, which load it by its path.

CHECKS = (
    check_numbers_on_page,
    check_one_value,
    check_figures_resolve,
    check_traps,
    check_most_runs,
    check_ellipsis,
    check_paragraphs,
    check_cards,
    check_card1,
    check_voice,
    check_voice_prose,
    check_prose_shape,
    check_no_summary_sections,
    check_ending,
    check_terms_once,
    check_ask_quote,
    check_lead_answer,
    check_headings_ask,
    check_microcosm_thread,
    check_style,
    check_ai_tells,
    check_visuals,
    check_opening_ledger,
    check_outline_present,
    check_outline_match,
    check_outline_budget,
    check_unasked_once,
    check_focus_findings,
    check_length_from_ask,
    check_doubled_unit,
    check_split_sliver,
    check_machinery_aside,
    check_opening_subject,
    check_checker_line,
    check_checker_rows,
    check_expected,
)


def main():
    if len(sys.argv) == 1:
        sys.exit(__doc__)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("outdir")
    parser.add_argument("--data")
    parser.add_argument("--traps")
    parser.add_argument("--expected")
    parser.add_argument("--mode")
    parser.add_argument("--prose", action="store_true")
    options = parser.parse_args()
    report = Report(options.outdir, options.data, options.traps, options.expected, options.mode)
    check_numbers_match_sources(report.numbers, report.data, report.outdir)
    for check in CHECKS:
        check(report)
    print("\n".join(out_lines))
    if fails:
        print(f"check.py: FAIL ({len(fails)} failing: {', '.join(dict.fromkeys(fails))})")
        sys.exit(1)
    print(f"check.py: PASS (prose: {len(out_lines)} checks, {len(report.numbers)} figures)")


if __name__ == "__main__":
    utf8_streams()
    main()
