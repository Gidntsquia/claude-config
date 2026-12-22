# Spec: clean up terminal-pet's source so it reads as hand-written, with every pet's frames unchanged

## Ask

First message: "I want the source code of this project to be cleaned up in the same way that we did the deadlock street brawl helper project in a recent session"

- Parts: "Refactor overhaul (Recommended), Remove all comments, AGENTS.md rewrite, Code judge loop". "Remove all comments" was replaced by the Comments answer below.
- Who it is for: "A person reading GitHub"
- How he tells it is right: "Same frames, all 4 pets (Recommended), Counts hit zero"
- Scripts: "Everything (Recommended)"
- File and function size: "Split by seam, no number"
- Where the history goes: "Wiki", reading confirmed with "Yes, that reading (Recommended)"
- Beyond the refactor: "Remove debug env hooks, Trim the dog tests, Bad --seed is an error"
- Which env hooks: "All three"
- Judge standard: "This one shouldn't need anything from me. It has the standard already-- if not, look through my past sessions", then "No pilot. I want you to research best practices for coding. I want it to look human made in general, though we don't need to follow Deadlock modding guidelines", reading confirmed with "Yes, that reading (Recommended)"
- Comments: "Few, reasons only"
- Repo signs: "Rewrite past commit subjects, Rename round-named files, Short commit subjects" (plain README headings was not picked: the README stays)
- Time limit: "8h (Recommended)"
- Plan order: "Lead with source cleanup (Recommended)"

Standing instruction: look things up before asking him.

Open: a hand-written Rust file for the judges to compare with (`References:`) — planner's default: none, because each path needs his yes; candidates are in `plans/research/rust-best-practices.md` "Measured hand-written projects".
Open: v0.1.0 points at 00cddf2 locally and 15f2e11 on GitHub — planner's default: leave both tags alone.

## What to build

"I want the source code of this project to be cleaned up in the same way that we did the deadlock street brawl helper project in a recent session": a refactor of the Rust source and `scripts/` that a person reading GitHub takes as hand-written, with all four pets drawing the same frames as at a6f9ed0.

## Done when

1. The all-pets pin of the final tree equals a6f9ed0's (432 lines, `cmp` silent) and `scripts/check.sh` exits 0 (R1–R3).
2. `scripts/check.sh` prints 0 for history comments, banners and round-numbered names in `src/` and `scripts/`, and no file is over 3% comments (R4–R13).
3. A fresh splice reproduces `src/capybara_frames.rs`; the 7 uncalled scripts are gone (R14–R18).
4. The wiki shows `Capybara-Drawing-History` and the Code-Notes pages; AGENTS.md is under 6,000 characters with no "round" (R19–R22).
5. The judge loop reports PASS or its 8h end, and GitHub's `main` shows no subject after v0.2.0 that names a round, candidate or judge (R23–R27).

## Facts

Research ran before round 1 (a repo with files and an EVAL) and again after rounds 3 and 4 (his answers asked for it); tier `repo` with open questions.

- The earlier cleanup ran in `/home/jaxon/files/deadlock-street-brawl-mod`; its steps and his complaints ("The rounds took far too long"): `plans/research/cleanup-recipe.md` "Steps in order", "What the user was unhappy with".
- Pin method and commands, using `plans/research/pin_tmp.rs`; the squid golden test is the only pin in the repo: `plans/research/rust-source-audit.md` "Proving no pet's output changed".
- Split seams per file, duplicates (`hash`, `tri`, `shade`, `smooth`), tells with line numbers: same file, "Split seams", "Duplication", "Tells in src/".
- What to follow and what not to apply mechanically (casts, function length, lint groups): `plans/research/rust-best-practices.md` "Practices in order of visibility", "Not to apply mechanically".
- Scripts: 7 uncalled, section order without import cycles, what `capy_panel.py` reads by name and path: `plans/research/python-shell-best-practices.md` "Where capy_parts.py splits", "What capy_panel.py reads from the other files"; `plans/research/scripts-comments-audit.md` "Dead or stale scripts".
- Env hooks, the 10 drawing-assert dog tests by name, `--seed` parsing: `plans/research/hooks-tests-flags.md`.
- AGENTS.md's standing instructions and stale statements; wiki layout: `plans/research/scripts-comments-audit.md` "AGENTS.md", "Wiki, CI, README".
- Judge skill rules (a `wrong-*` anchor is required, files cut at 60,000 characters, carried verdicts need the mod's `plans/loop/judge.py`), prompt changes: `plans/research/code-judge-standard.md`; sources of the Wanted text: `plans/research/human-made-code-standard.md`.
- Rewording: 131 of 256 subjects match; tags sit at or before 2fd8f67; tool and proof: `plans/research/commit-subject-rewrite.md`.
- Unverified: whether today's `src/capybara_frames.rs` equals a fresh splice (`capy_parts.py splice` not run: 7 minutes, rewrites a tracked file); R16 builds both outcomes.
- Renaming a constant hides its tried values from `capy_panel.py`'s 5% guard, which matches by name (assumed acceptable: that loop passed).

## Requirements

Parts from: "I want the source code of this project to be cleaned up in the same way that we did the deadlock street brawl helper project" and "Refactor overhaul (Recommended), Remove all comments, AGENTS.md rewrite, Code judge loop"

**A. No change in what the pets draw: serves done-check 1**

1. (user, "Same frames, all 4 pets") Before any edit, save the pin output and the `dump_frames` and `dump_panel` folders of a6f9ed0 under `plans/judge/before/`.
2. (user) Every commit's pin output equals the saved one; `pin_tmp.rs` stays outside the repo and only its `use` paths may change.
3. (default) `pub` items stay `pub`, because the pin calls them.

**B. Rust source: serves done-check 2**

4. (user, "Split by seam, no number") Split `dog.rs`, `dog_art.rs`, `capybara.rs`, `capybara_art.rs`, `social.rs`, `app.rs` at the audit's seams as `name.rs` plus `name/`; test modules move to sibling `tests.rs` files; capybara dump tools to `capybara/dumps.rs`.
5. (user, "Refactor overhaul") One shared module holds `hash`, `tri`, `shade` and `smooth`, parameterised where the copies differ; the squid's rng call order is untouched.
6. (user, "Rename round-named files") `HEAD_028`, `NOSE_028`, `PIVOT_028` become `HEAD_TRACE`, `NOSE_TRACE`, `PIVOT_TRACE` in Rust and Python; no identifier carries a round, photo number or plan step (names assumed).
7. (user, "All three") Remove `SQUID_MOUSE_LOG`, `TERM_PET_BLOCKS` and `CAPY_IDLE`; delete `scripts/capy_record.py` and `scripts/capy_demo.sh`; remove their lines from `wiki/Capybara.md`.
8. (user, "Bad --seed is an error") `--seed` with a missing or non-numeric value prints one error line to stderr and exits 2; `--seed 5` works as before.
9. (user, "Trim the dog tests") Delete the 10 drawing-assert dog tests and the helpers only they use; the 5 snapshot tools and 15 behaviour tests stay (assumed: kind (b) only).
10. (default) Capybara constants stay in files `capy_panel.py`'s `PARAM_FILES` lists; when a split moves one, add the new file to that list.
11. (default) Cargo.toml gains `[lints.clippy]` with `allow_attributes_without_reason`, `redundant_closure_for_method_calls` and `unwrap_used` (tests allowed in clippy.toml); non-test `unwrap()` becomes `expect("<reason>")`.

**C. Comments: serves done-check 2**

12. (user, "Few, reasons only") A comment stays only where it gives a reason the code cannot show; none restates code, none names a round, judge, date, the owner or an earlier value; no banners; each hand-written file at most 3% comment lines.
13. (user, "Counts hit zero") `scripts/check.sh` fails when R12's history words, a banner, a round-numbered name or a file over 3% is found in `src/` or `scripts/`, and prints each count.

**D. Scripts: serves done-check 3**

14. (user, "Everything") Delete `capy_roto.py`, `capy_walk.py`, `trace_capy.py`, `capy_lying.py`, `capy_sheet.py`, `capy_judge.sh`, `capy_gif.sh`, the `measure` stub and `head_half_width`.
15. (user) `capy_parts.py` becomes a `scripts/capy_parts/` package in the research file's layer order; `capy_panel.py` splits at its banner sections; both take sub-commands through argparse; `splice` and `preview DIR` keep their names.
16. (user) Splice a6f9ed0 in a scratch copy first. If it equals the committed frames file: every later splice equals it but for the header. Else: save that output as `plans/judge/before/frames.rs` and later splices equal that.
17. (user, "Rename round-named files") `capy_r13_report.py` becomes `capy_panel_report.py`, `capy_r9cut.py` becomes `capy_calibration_frames.py`, `R12`/`R13` become `OLD_PANEL_DIR`/`PANEL_DIR`; `SOURCES` and `capy_panel.sh` follow; `plans/r12`, `plans/r13` stay (names assumed).
18. (default) Each script: one-line module docstring, usage in argparse help, descriptive names for single letters other than `x`, `y`, `i`, `with open`, no work at import, the unused import and the pass-only `except` gone, the generated header without a round.

**E. Wiki and AGENTS.md: serves done-check 4**

19. (user, "Wiki") Wiki page `Capybara-Drawing-History` holds AGENTS.md's capybara round history and every removed history comment, word for word, with file and symbol.
20. (user, "Wiki") One `Code-Notes-<folder>` wiki page per source folder holds what removed comments said about today's code: facts only, no round numbers, at most 40 words a symbol; `Development.md` links both.
21. (user, "AGENTS.md rewrite") AGENTS.md keeps the standing instructions as short lines, drops the stale statements, names the wiki pages in one line, under 6,000 characters, no "round".
22. (default) `wiki/Adding-a-pet.md` cites functions by name, not line numbers.

**F. Judge loop, commits and push: serves done-check 5**

23. (user, "Yes, that reading") Build `plans/judge/capture.sh` (each hand-written non-test `src` file, numbered lines, pieces under 60,000 characters, one folder per module, no `capybara_frames.rs`) and `plans/judge/guard.sh` (`scripts/check.sh`, then R2's comparisons).
24. (user) Save `git show a6f9ed0:src/capybara.rs` as `plans/judge/before/capybara.rs`; add the planted-fault and off-subject anchors and the prompt changes from the judge research file; carry verdicts for unchanged pieces with a copy of the mod's `judge.py`.
25. (user, "Short commit subjects") Every commit of this work: one change, imperative subject under 72 characters, the reason in the body, no round or parameter list; Co-Authored-By lines stay.
26. (user, "Rewrite past commit subjects") After the loop ends: with `git filter-repo --refs main`, reword each subject after 2fd8f67 that names a round, candidate or judge or exceeds 72 characters; the old subject becomes the body's first line; old `main` stays as local branch `backup/main-before-reword` (long subjects assumed).
27. (default) Update `a05fd1a` in the panel script to its new hash; push `main` with `--force-with-lease=main:a6f9ed0`, no tags; push the wiki's `master`.

also, built after the above: imports at the top of each file; the 5 identical match arms merged; shell scripts quote variables and set `-euo pipefail`.

## Judged loop

Mode: judge
Wanted: Source code that a person reading this repository on GitHub would take as written and maintained by a careful programmer, with nothing in it that shows it was made with AI help. In every Rust file: comments are few and say only why, never what the code does or how it came to be, and a missing comment is not a fault; nothing is built for a case this program does not meet or a feature nobody asked for; a helper or constant used in one place stays inline unless its name explains something; no two functions do the same job; no failure is turned into a default or silence where the caller or user needs to tell it apart; no check guards a value the types already guarantee, while checks on what the terminal, a file, a socket, the command line or the user hands in stay; no probe, dump switch or debug output is left from trial runs; names say what a thing is in today's code, follow one scheme, and carry no version, round, photo number or plan step; a tuned number is a named constant; each function does one job and each file holds one subject. A fault is major when that reader would point to it as a sign the code was generated and not cleaned up. Following a line where it would make the code harder to follow is not a fault. Name the file and line numbers and quote the line.
Capture: bash plans/judge/capture.sh
Guard: bash plans/judge/guard.sh
Time limit: 8h
Rejected: plans/judge/before/capybara.rs | I want the source code of this project to be cleaned up

## Constraints

Rust with crossterm, ratatui and rand 0.9, as the repo; Python 3.12 from `plans/r8/venv/bin/python -I`, standard library plus what the scripts import today; no new linter or formatter. Cargo runs as `env -u CARGO_HOME -u CARGO_NET_OFFLINE cargo`. The squid golden test stays untouched and passing. No fill under the capybara's jaw.

## Acceptance criteria

- [ ] Done 1 / R1–R3: `cmp plans/judge/before/pin.txt <final pin>` is silent; `diff -r` of both dump folders is empty; `scripts/check.sh` exits 0.
- [ ] Done 2 / R4–R6, R12–R13: `scripts/check.sh` prints the four counts as 0; `ls src` shows the split folders; `grep -rn '028' src scripts` finds nothing.
- [ ] R7–R9: `grep -rnE 'CAPY_IDLE|TERM_PET_BLOCKS|SQUID_MOUSE_LOG' src scripts wiki` finds nothing; `terminal-pet --seed x; echo $?` prints an error and 2; `cargo test` lists 10 fewer dog tests.
- [ ] R10–R11: `cargo clippy --all-targets -- -D warnings` passes with the `[lints]` table present.
- [ ] Done 3 / R14–R18: the 7 files are absent; a splice then `git diff --stat src/capybara_frames.rs` shows the outcome R16 names; `capy_parts splice -h` prints argparse help.
- [ ] Done 4 / R19–R22: the wiki on GitHub lists the new pages; `wc -c AGENTS.md` under 6,000; `grep -ci round AGENTS.md` prints 0.
- [ ] Done 5 / R23–R24: the loop's report shows PASS or the 8h end with the kept best's score.
- [ ] R25–R27: `git log 2fd8f67..origin/main --format=%s | grep -ciE 'round|candidate|judge'` prints 0 and no subject there exceeds 72 characters; trees, authors, dates and trailers equal `backup/main-before-reword`'s by the research file's proof; both tags unmoved.
