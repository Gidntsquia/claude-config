# Code audit: report-writer (check.py, build.py, cards.mjs) and weekly-roundup (gather_data.py)
Answers: where check.py, build.py, cards.mjs and gather_data.py have dead code, duplicates, giant functions, stale comments, waste and bugs; how to split each file; what their callers and tests pin and must not change.

Found 2026-12-19, 12:32 ET, by a researcher who read the files; nothing was run but counts and `ruff check`. Fault letters: A comments, B size, C density, D duplication, E swallowed errors, F dead code, G waste, H wrong tool, I names and layout, J bugs. check.py = `agents/evals/report-writer/check.py`; build.py, cards.mjs = `agents/report-writer/`; gather_data.py = `skills/weekly-roundup/`.

## How each program starts

- `python3 -I` from agents/report-writer.md: `preflight.py` (:38), `build.py` (:127, :369, :390), `check.py ... --mode phone --prose` (:390), `checker_usage.py` (:420). `cards.mjs` is started by `build.py measure()` and `preflight.py --find`.
- test/skills.bats:8 runs `build.py --no-cards`, `check.py --mode phone --prose`, `node --check cards.mjs`.
- skills/weekly-roundup/SKILL.md starts `gather_data.py` (:93), `embed_pool.py` (:180, :187), `daychart.py` (:251), `build_archive.py` (:499) with plain `python3`.
- `run.sh` and `make-fixture.sh` (agents/evals/report-writer/) are started by hand only. `make-fixture.sh` copies into `fixture/`, which no longer exists. Nothing in this repo starts `check.py` without `--prose`.

## Dead code (F)

- check.py's non-prose form, about 420 lines, 15 functions: check_traps 456, check_first_screen 481, check_sections 522, check_first_screen_fits 585, charts 610, check_chart_reading 627, check_problem_first 715, check_wrong_short 758, check_first_once 785, check_axis_note 806, decision_rows 853, check_most_runs 862, check_modes_match 887, check_checker_line 911, check_checked_line 940, SPREAD_WORDS 624, main's second branch (2617-2639), `--other`, report.json. Keep parse_traps and parse_expected_n.
- With it: cards.mjs `first_screen`, `desktop_first_screen` and the whole desktop page load (all null in golden B's measure.json).
- Unused: derive's `N` (237), no_checker_ok (1590), check_expected's outdir (1643), find_screenshot's since_iso (263), `used = []` (build.py:910).
- `make_r5.py` (389 lines) is used by nothing and cannot run as it stands; `golden/r5/A` has no other reader. `golden/r5/B` is live. `cases/focus` and `cases/slips` are started by no tracked file.
- Unverified: whether the harness outside this repo, `~/files/agent-eval-experiment/report-writer/*.py`, imports check.py or build.py, starts check.py without `--prose`, or reads `golden/r5/A` or `cases/`. One grep settles it, before any of the above is deleted.

## The other faults, worst places

- **A** check.py:1-60 is a 59-line docstring about the old form; round and date history at check.py:716, 735, 786, 958, 1042, 1128, 1259, 1275, 1309, 1379, 1711, 1819, 1882, 2237, 2268. Stale: build.py:46, cards.mjs:3, check.py:1925, gather_data.py:5 and 155. Reasons to keep: check.py:232, 388-398, 734, 1208, 1658; build.py:711, 855, 893, 921; gather_data.py:41-45, 75-82, 318, 352, 377, 971; the browser comments in cards.mjs.
- **B** 21 functions over 40 lines: gather_data.report 275 (686), check.check_style 141 (1427), gather_data.main 126 (977), check.main 95 (2545), gather_data.scan_project_dir 81 (307), check.check_visuals 76 (1736), build.build 75 (868), check.check_numbers_match_sources 74 (285, 6 levels deep), check.check_focus_findings 74 (2161).
- **C** 246 lines over 120 characters, 25 variables named `l`, 12 semicolon lines, 7 named lambdas. Worst: check.py:233, 1450-1461, 1480, 1660, 1870, 2231-2234; build.py:312, 376-394, 518, 850.
- **D** check.py:95-265 and build.py:82-233 hold the same resolve_path, _match, aggregate, load_file, derive (about 165 lines twice, small differences: diff before merging). Also twice: _utf8_streams (67 / 59), prose_words (1888 / 810), report_sections and section_words (1903 / 823), notes_section and notes_form (1720 / 755), FORMS and block kinds (1712 / 733, 807), ledger path (1814 / 732), precision (233 / 294). Inside check.py: body_sentences 2088 = _section_prose_sentences 2375; _built 2245 = 2210-2214; findings.json loaded four times; about 40 "if probs: bad else ok" tails. gather_data.py: token and cost sums at 558, 697, 713, 735, 856; the percent formula about 8 times.
- **E** check.py:212, 310, 342 `except Exception`; a bad ledger line is dropped at check.py:1830 and build.py:796 and the ledger is then rewritten without it; check.py:2055 swallows four exception types; gather_data.py `git()` (:222) ignores the return code; :323 skips an unreadable transcript silently.
- **G** gather_data.py lists the projects folder again for every repo (242, 422); golden_values runs check_style twice; report.md and NOTES.md are read again by each check; cards.mjs opens the unused desktop page on every measure.
- **H** HTML read with regular expressions all over check.py; flags parsed by hand (check.py:2546-2572, build.py:946-953); median, mean, stdev by hand (a swap to `statistics` may change the last digit).
- **I** Globals changed by functions: fails, out_lines, PROSE, QUESTION, GOLDEN_VALUES, STYLE_VALUES, OUTDIR; `load_file` uses a mutable default as its cache; build_archive.py and embed_pool.py work at import with no `main()`; the author's own projects and people are in gather_data.py:110 and 164-189.

## Bugs (J)

1. build.py:304-329: a null figure with a unit prints "not measured s" in prose and "not measured" in a table (the bug in ARCHITECTURE.md "Next"). Fix: `text_value` returns `fmt_value(e)` alone when the value is null.
2. build.py:415: `::bars` on a null raises TypeError, which :887 does not catch. Raise BuildError.
3. check.py: STOP is defined at 1380 and again at 2238, so arm_names and check_style use the second list. Renaming the second can change `style` results.
4. gather_data.py:281: `--since=<date>` with no time means that date at the current clock time (17 commits against 30 at 12:32 ET). Add ` 00:00:00`.
5. build.py:275-282 can print one "unknown key" note six times.
6. golden_values computes the golden's figures with the current study's question.

## The split

`python3 -I` leaves the script's folder off `sys.path`, so build.py and check.py each need one commented `sys.path.insert(0, <folder of realpath(__file__)>)`; check.py adds `../../report-writer`. install.sh:536 links both folders whole, so new files need no install change. gather_data.py uses plain sibling imports.

- Shared, in agents/report-writer/: `figures.py` (resolve_path, _match, aggregate, load_file, derive, precision), `report_text.py` (the `{key}` pattern, prose_words, report_sections, notes_section, FORMS, block kinds, ledger path, utf8 streams).
- build.py keeps its docstring (read by command at report-writer.md:45), fill_values, write_words, build, an argparse main. Out: `blocks.py` (BuildError, to_number, fmt_value, unit_of, text_value, inline, parse, tables, bars, splits, pairs, render_blocks), `page.py` (CSS, page_html, slug, measure, pack), `ledger.py` (title_shape, notes_form, first_sentence, write_ledger).
- check.py stays as a short main calling the checks in today's order; folder `checks/`: `results.py` (one Results object), `page.py`, `numbers.py`, `traps.py`, `cards.py`, `voice.py`, `thread.py`, `style.py`, `outline.py`, `checker.py`, `notes.py`, `slips.py` (lines 2309-2542).
- gather_data.py keeps main and still exposes `slug_for` and `PRICING`; out: `pricing.py`, `people.py`, `transcripts.py`, `repos.py`, `pool.py`, `week_report.py`. MOVED_FROM can become a JSON file (SKILL.md:396 changes with it).
- Leave whole: preflight.py, checker_usage.py, daychart.py. Text to update: docs/ai-tells.md:83, agents/README.md:22-25, ARCHITECTURE.md:13 and 54, report-writer.md:48.

## What must not change

- check.py: `PASS <name>: ...` / `FAIL <name>: ...`, the last line `check.py: PASS (prose: <n> checks, <m> figures)` or `check.py: FAIL (<n> failing: <names>)`, exit 1 on a fail, the check names (report-writer.md:390-432, agents/USAGE.txt), flags `--data --traps --expected --mode --prose`, order of checks.
- build.py: output lines `numbers:`, `build:`, `words:`, `ledger:`, errors `build.py: ...`; flags `--data --md --numbers --no-cards`; numbers.json (indent 1, non-ASCII kept), report.html's classes, ids, `data-key`, `data-block`; cards/measure.json's keys; ledger.jsonl's fields; REPORT_LEDGER, PLAYWRIGHT_DIR, CARD_SCALE, REPORT_WRITER_HOME.
- cards.mjs arguments `<outdir> <mode> <html>` and `--find` (the stand-in test/fixtures/report-writer/bin/node accepts exactly these); preflight.py cuts its message at `install it:`; checker_usage.py prints `tokens=N seconds=N agents=N`.
- golden/r5/B keeps its bytes. gather_data.py: the JSON keys in SKILL.md:115-130, pool.json's shape, every flag in SKILL.md:93-103, the page blocks `roundup-data` and `weeks-data`.
- Cover is thin: one bats test runs build.py and check.py on a 5-figure study. Save the full output of both for golden/r5/B, cases/focus and cases/slips (copies, REPORT_LEDGER at a scratch file) before any edit, and compare after each step.

## Already good

The small pure functions in gather_data.py, the sourced price table, daychart.py's functions, preflight.py, one result line per check, explicit encodings.
