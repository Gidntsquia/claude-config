# Worker notes: hands-off workflow ends with the app shown (PLAN 2026-12-07)

Previous notes (including the usage-limit handoff this session resumed from): `plans/archive/WORKER_NOTES-2026-12-06-first-unattended-run.md`.

## Criteria (checked 2026-12-07, this session)
- Done 3 / R1, R2, R6: met. Scratch copy `/tmp/claude-1000/s/502905473424/scratchpad/proj` of mcps-assignment-creator; `autopilot.sh report --run 1206-ebd5` printed `report: 10 screens ...; $13.12, 18.21 million tokens`. grep counts in REPORT.md: "…" 0, c1 0, b3 0, /wt/ 0. Looked at screens 1, 3, 10 and the gallery page: readable, plain. Fixed this session: the four legacy gallery screens all carried the same first sentence and were titled "Output N"; now titled by the captured file ("Output 2: g7 lab handout") with each item's own sentences; a line longer than a screen now splits after a clause and the rest starts "Continued:" (was mid-phrase); legacy gallery caption labelled "What to look for".
- R3–R5: met. Test "a failed criterion is listed by its short line, and a discarded build adds nothing to the report" passes.
- Done 2 / R8, R9: met. Test "after the merge the gallery is captured on main, input above output, and the evaluator starts with auto <run-id>" passes; fake run-agent records `--relaunch evaluator "auto <rid>"`.
- Done 1 / R10: met. Test "try prints the allow rule ..." passes; director.md step 11 prints the rule on a refused start and hands over with no `at`.
- Done 5 / R11, R12: met. Tests "one build passed while the others are unfinished: status says stop-others ..." and "no build passes: every branch starts the next round at the best build's commit ..." pass.
- R13: met. Test "a check that asks a model passes when it fails once in three runs and fails when it fails twice" passes.
- R7, R14: met. `git diff ff1c386 -- agents/` has 0 `model:`/`effort:` lines; `docs/agent-style.md` has 19 numbered rules; rules 7 and 8 cite the memory page quote.
- Done 4 / R15, R16: met. Test "the last screen shows dollars, tokens, the three times and the builds, each beside the baseline run's" passes; on the scratch copy with the proof baseline the last screen reads "Cost: $13.12 (was $13.12) ... Working: 28 min (was 29 min) ... (was 3, 0, 1)".
- R17: met. `/home/jaxon/files/mcps-assignment-creator-2`: one commit `5fd1a7d Start: README`, `plans/auto/baseline.json`, `plans/START.md` (allow rule, `claude --agent director`, idea sentence, old answers quoted from 1206-ebd5's DIRECTIVE.md). `plans/` is in `.git/info/exclude`.
- Tests: `test/run` ends `PASS 26 tests`; `test/run --only autopilot` ends `PASS 35 tests`.

## Fixed on the way
- The three failing greps from the handoff were not wrong agent text: `test/helpers/assert-fallback.bash`'s `refute_output <text>` failed on any output. It now fails only when the output equals the text, as bats-assert does.

## How to show it
- Report of the old run, new format: `/tmp/claude-1000/s/502905473424/scratchpad/proj/plans/auto/1206-ebd5/REPORT.md`, screens in `report/`, gallery `gallery/index.html` (scratch copy; the real project was not touched).
- Proof run: follow `/home/jaxon/files/mcps-assignment-creator-2/plans/START.md` (`cd /home/jaxon/files/mcps-assignment-creator-2 && claude --agent director`). The worker started no unattended run (constraint).

## For the evaluator
- R10's "test with a refused start": a permission refusal stops the Bash call before autopilot runs, so the script cannot print anything then. The answer is `try` printing the allow rule beforehand (tested) and director.md step 11 printing it after a refusal.
- A legacy run (1206-ebd5) shows whole criterion text in "What was checked"; one criterion is over a screen, so it continues on the next screen after a comma ("Continued: ..."). Its gallery takes the first 4 screen captures.
- Dollars cover headless jobs only (the interactive sessions' logs carry no cost); tokens add the interactive sessions. Old run's tokens read 18.21 M here vs the research's 18.55 M (baseline file uses 18.55 M as the plan says).
- `helper-mcp/check-wiki-quotes`: 31/36; the 5 missing quotes (planner, evaluator) predate this work; the evaluator.md diff only adds a section.

## EVAL 2026-12-07 fixes (this session)
- Amendment 1 (no written sentences): met. `S report` on a fresh scratch copy (`/tmp/claude-1000/s/185021704208/scratchpad/proj`, run 1206-ebd5) printed `report: 7 screens of 780x1688`. Screens: "Start it" (Start / On main / Checks 13 of 13 pass), four gallery screens (title + output picture, no caption), "What was checked" (Pass: Check 1..13), "The run" (numbers beside "was"). Looked at report/01.png, 03.png, 06.png: no sentence on any. grep counts in REPORT.md for "…", c1, b3, /wt/: 0.
- Amendment 2 (md pictures): met. Cause: the page is built in a `mktemp -d` folder, so `report/01.png` resolved there. Fix: `<base href>` of the .md's folder. `phone-shot.sh <out> md plans/auto/1206-ebd5/REPORT.md` gave 12 parts; looked at `/tmp/claude-1000/s/185021704208/scratchpad/ph/report-p1.png`: screen 1's picture is under its heading. Test first: `test/quick/phone-md.bats` failed, then passed.
- Earlier criteria re-checked after the change: Done 3 (7 screens, grep 0), R3-R5 (test 5: Fail line by `short`, nothing from the discarded build), Done 4 (test 7), Done 2 (test 2) all pass in `test/machine/autopilot-report.bats` 10 of 10. `git diff -- agents/` has no model/effort line.
- Tests: `test/run` PASS 51; `--only autopilot` PASS 35; `--only phone-pictures` PASS 12; `--only evaluator-tools` PASS 63.

## For the evaluator (this round)
- The user's amendment wins over R1/R3/R4/R5 wording: the "Does not work yet" screen is gone. Failed checks lead "What was checked"; the kept build's checker findings and not-done lines are prose, so screen 1 shows only their count ("Open notes: N"); the lines stay in the run's files.
- A check's `short` is kept as its title (director.md now says "a title, not a sentence"). A run without `short` (1206-ebd5) shows "Check 1".."Check 13": its only names were whole sentences.
- 1206-ebd5 recorded no start command, so screen 1 reads "Start: not recorded".
- The gallery item's input is no longer on the report screen; it stays on the gallery page (R8). The gallery page lost its one sentence and the older run's "What to look for" caption.
- Show it: `/tmp/claude-1000/s/185021704208/scratchpad/proj/plans/auto/1206-ebd5/REPORT.md` and `report/01..07.png`.

## PLAN 2026-12-07, group A (this session): criteria
Scratch copy: `/tmp/claude-1000/s/844225251744/scratchpad/copy/mcps-assignment-creator` (run 1206-ebd5; start, 13 `short`s and 4 gallery items with input `not recorded` filled in; gallery recaptured with `S gallery --restart`). Real project: `git status --short` empty, its run folder unchanged.
- Done 1 / R1–R6, R11: met. `S report` printed `report: 9 screens, each 780 px wide and as tall as its lines ...; $13.12, 16.12 million tokens`. REPORT.md greps: quoted idea 1, `- Start: sh tools/package.sh` 1, named checks 13, "Open notes" screen 1 (`Open notes: none`), "not recorded" 4 lines, all 4 `- Input: not recorded`, "Check 1" 0.
- Done 2 / R7, R8: met. `report/01..09.png` are 780 wide, heights 738, 1584, 1474, 1432, 1346, 1428, 738, 320, 692. Looked at all nine: screens 2–5 end under a whole table row, then `More: gallery item <n>`; no blank strip.
- Done 2 / R9, R10: met. `phone-shot.sh /tmp/claude-1000/s/844225251744/scratchpad/ph/report md REPORT.md` gave 9 parts; looked at all nine: each handout once (inside its screen picture), no text line or picture split; first and last pixel row of every part blank.
- R4: met. Test "a run whose criterion has no short is not reported: the line names the first such criterion" passes (`c2 has no short`).
- R5, R6: met. Test "a finding with a title is listed by its title, one without is counted as Untitled notes" passes; `agents/checker.md` steps 6–7 carry `finding: <title> | <detail>` and `note: <title> | <detail>`.
- Done 3–5 / R12–R16, R19: met. `test/run --only autopilot` ends `PASS 39 tests`.
- R17, R18, R20: met. 0 `model:`/`effort:` lines changed since cabccb8; `docs/agent-style.md` has 19 rules; `/home/jaxon/files/mcps-assignment-creator-2` has 1 commit, `plans/auto/baseline.json`, `plans/START.md`.
- Tests: `test/run` PASS 51; `--only autopilot` PASS 39; `--only phone-pictures` PASS 16; `--only evaluator-tools` PASS 63. `./install.sh --check`: all checks passed (linked the new `phone-cuts.js` by hand with `ln -s`).
- Commits: 82f0b30 (capture), f45984d (report); wiki 2ffac72 (stamp). `check-wiki-quotes` 31/36, the same 5 as before.

## How to show it (this round)
- Screens: `/tmp/claude-1000/s/844225251744/scratchpad/copy/mcps-assignment-creator/plans/auto/1206-ebd5/report/01.png` to `09.png`; text `.../1206-ebd5/REPORT.md`.
- Phone pictures of REPORT.md: `/tmp/claude-1000/s/844225251744/scratchpad/ph/report-p1.png` to `report-p9.png`.
- Redo: `cd <scratch copy> && AUTOPILOT_HOME=/tmp/claude-1000/s/844225251744/scratchpad/aphome ~/.claude/skills/autopilot/scripts/autopilot.sh report --run 1206-ebd5`.

## For the evaluator (this round)
- `Open notes: none` is printed only when there are no titles, no untitled lines and no not-done lines; with only counts the screen shows the counts.
- `report` exits non-zero when the merged build recorded no start command or DIRECTIVE.md quotes no idea (R1: no "not recorded" but Input); `validate` now refuses a directive without a quoted idea, and director.md step 8 writes it under `## The user's words`.
- A run with no gallery items still shows its first 4 screen captures, each `Input: not recorded`; those old captures have no cut numbers, so the scratch copy got gallery items and a fresh capture instead.
- Screen heights are estimated in Python on the safe side, so an output screen can stop a row or two before the screen is full (1346 to 1584 of 1688 px here) and 13 checks took two screens.
- Each handout's own top margin shows as about 55 css px of white above its title; that is the handout, not the report.
- In the REPORT.md phone pictures a screen's bullets can sit at the end of one part and its screen picture at the top of the next (split between lines, as R10 allows).
- The scratch copy has no `plans/auto/baseline.json`, so "The run" shows no "(was ...)"; the baseline comparison is covered by the test "the last screen shows dollars, tokens, the three times and the builds, each beside the baseline run's".
- Short pages from `phone-shot.sh` are now as tall as their content (120 css px at least), no longer a full 844. `phone-bidi.py` (Mac) was changed the same way and compiles; not verifiable here (no Mac): `test/run machine --release` on a Mac would verify it.

## EVAL 2026-12-07 (banner in the middle, two titles): fixed this session
Cause: `REPORT.md` held a heading and bullets above each screen picture, and the picture already carries the banner, title and lines; two short pictures could also share one phone part.
Fix: `REPORT.md` now shows only the screen pictures. Each screen's title and `- Label: value` lines stay in the file as text inside an HTML comment over its picture; `md2html.py` hides comments, a lone picture is full width, and a `<!-- part -->` line makes `phone-cuts.js` start a new part there.
- Amendment 1 (banner at the top, nothing above it): met. `phone-shot.sh /tmp/claude-1000/s/540841891631/scratchpad/ph/report md REPORT.md` on the scratch copy gave 9 parts of 780x738, 1584, 1474, 1432, 1346, 1428, 738, 320, 692: the same sizes as `report/01..09.png`. Looked at all nine: each begins with its blue banner at the top row, edge to edge.
- Amendment 2 (each title and line once): met. Same nine pictures: one title per screen, each line once; `md2html.py REPORT.md` prints 9 picture lines and nothing else.
- Done 1 / R1-R6, R11: met. `S report` printed `report: 9 screens ...; $13.12, 16.12 million tokens`. In REPORT.md (comments): the quoted idea, `- Start: sh tools/package.sh`, 13 `- Pass:` names, `- Open notes: none`; "not recorded" 4 lines, all `- Input: not recorded`; "Check 1" 0. Real project `git status --short` empty.
- Done 2 / R7, R8: met. `report/01..09.png` 780 wide, heights as above (max 1584). Looked at screens 2-5 (as parts 2-5): each ends under a whole table row, then `More: gallery item <n>`.
- Done 2 / R9 (as amended), R10: met. Each handout once; no line or picture split; no part over 1688.
- R4; R5, R6: met (tests 3 and 4 of `test/machine/autopilot-report.bats` pass).
- Done 3-5 / R12-R16, R19: met. `test/run --only autopilot` ends `PASS 39 tests`.
- R17, R18, R20: met. 0 `model:`/`effort:` lines in `git diff -- agents/` (no agent file edited); agent-style.md 19 rules; proof folder 1 commit, baseline.json, START.md.
- Tests: `test/run` PASS 26 after the last edit (ARCHITECTURE.md only; PASS 40 with the code change); `--only autopilot` PASS 39; `--only phone-pictures` PASS 18; `--only evaluator-tools` PASS 63. New tests failed first: phone-md.bats test 2, phone-cuts.bats "part comment", autopilot-report.bats test 1.

## How to show it (this round)
- Phone pictures of REPORT.md: `/tmp/claude-1000/s/540841891631/scratchpad/ph/report-p1.png` to `report-p9.png`.
- Scratch copy (unchanged path): `/tmp/claude-1000/s/844225251744/scratchpad/copy/mcps-assignment-creator/plans/auto/1206-ebd5/REPORT.md`, `report/01..09.png`.
- Redo: `cd <scratch copy> && AUTOPILOT_HOME=/tmp/claude-1000/s/844225251744/scratchpad/aphome ~/.claude/skills/autopilot/scripts/autopilot.sh report --run 1206-ebd5 && ~/.claude/local-tools/phone-shot.sh <out> md plans/auto/1206-ebd5/REPORT.md`.

## For the evaluator (this round)
- "Label:value lines stay as text too" and the amendment's "appears once in that scroll" are both kept by putting the text in a comment: it is in the file (grep works, lines still start `- `) and is not drawn. The file has no visible title: the banner carries the project name. Opened as raw text, the comment and the picture link both show.
- The phone parts of REPORT.md are now pixel-for-pixel the screen pictures (full width, no page margin), so showing `report/NN.png` or the `md` parts gives the same scroll.
- The scratch copy has no `plans/auto/baseline.json`, so "The run" shows no "(was ...)"; the baseline comparison is covered by the test "the last screen shows dollars, tokens, the three times and the builds, each beside the baseline run's".
- A lone picture in any `.md` shown through `phone-shot.sh md` is now full width (was inset 12 px). `phone-bidi.py` (Mac) reads the same `phone-cuts.js`; not verifiable here (no Mac): `test/run machine --release` on a Mac would verify it.
- Commits: 5d711b9 (report and capture), then the ARCHITECTURE.md wording fix (the records check failed on the path-like name in 5d711b9).

## Audit 1207-aa23 — worker, 2026-12-07 3:30 PM ET

Files: `plans/audit/1207-aa23/` (`recompute.py`, `build.py`, `check.py`, `AUDIT.md`, `audit-p1.png`..`audit-p16.png`, `recompute.out`).
Show: open the 16 pictures in order. Redo: `cd plans/audit/1207-aa23 && python3 build.py && ~/.claude/local-tools/phone-shot.sh "$PWD/audit" md AUDIT.md && python3 check.py`.

Criteria (all observed this session):
- met: 16 screens, banner `AUDIT 1207-aa23 - <n> of 16`, title, `Answer:` first; all 16 pictures read by eye in the current build.
- met: every line `- Label: value`, values 12 words at most (`check.py` PASS, 228 lines); only sentences are the quoted asks.
- met: pictures 780 wide, tallest 1490 (limit 1688).
- met: `grep -c "read 2026-12-07" AUDIT.md` = 70; no "UTC".
- met: `python3 recompute.py` prints $13.91 and interactive tokens 443,788 (reported 418,500, MISMATCH 25,288); AUDIT.md has 2 `Mismatch:` lines.
- met: last picture shows changes 1-10, `Open from last eval: test/run --only autopilot not run by the evaluator`, last line `Built: none`.
- met: `git status --short` empty in this clone and in /home/jaxon/files/mcps-assignment-creator-2; no model session started.

For the evaluator:
- Plain markdown headings, not autopilot's blue-bar screens: the plan's literal banner and line checks need them.
- write-report / report-writer not used: the plan wants Label: value screens, no prose, no model session.
- $1.37 (recomputed k2+k3 estimate) replaces the plan's $1.36. Token total shown is the recomputed 20.93 million.
- Research figures 173 s / 129 s / 12.5 min replaced by recomputed 1,608 s (7 runs of 18 commands) / 110 s / 588 s. Research's "b1 gap 619 tokens" could not be reproduced; job tokens match state.json.
- `Answer:` comes first, then `Asked:`. The "Other systems" answer line is mine.
- Systems 3 and 4 (Run5CodingAgentsInParallel, Joche Ojeda fan-out) say "no address recorded": the research files hold none and two web searches found none.
- "read 2026-12-07" wraps at a hyphen in some pictures.
- Extra lines beyond the plan: definitions (Run, Builder, Checker, Check), Evidence J/K, On-quotes.

## Stopped at usage limit — 2026-12-07 4:55 PM ET
Done: no acceptance criterion met yet. Written, uncommitted, never run: test/helpers/autopilot.bash (kept/finished/again helpers, phases, approaches), test/fixtures/autopilot/claude (budget, answer, left, open, test controls), new tests test/machine/autopilot-phases.bats and autopilot-findings.bats, and skills/autopilot/scripts/autopilot.py patched in 4 parts (phases, caps, protected files, checker tests, findings json, clean builds, judge, phase subcommand, merge gated on the report, init --from, report --against, run screen lines, stop-others removed, unknown subcommand line). It parses (ast) but no test has been run against it.
In progress: autopilot.py is untested. Known test fix: in autopilot-phases.bats caps test the expected line should be '- Phase 1: rounds 2, best b1, set aside b2: 1 of 2, round 2 from b2'. Existing tests still use the old flow (merged helper, stop-others, On main: yes, next: merge) in test/machine/autopilot-run.bats, autopilot-report.bats, autopilot-recover.bats, autopilot.bats, test/quick/autopilot.bats. No subagent is running.
Next: run 'cd /home/jaxon/files/claude-config && test/run --only autopilot', fix autopilot.py until the two new files pass, then rewrite the old autopilot tests to kept/finished/phase (criteria need "phase": 1 and DIRECTIVE a '## Phase 1' section). Then: report tests (--against with a no-result log, Left out line), quick tests (one-clause descriptions, checker model fable/effort medium, finding format only in checker.md); autopilot.sh header and SKILL.md (drop stop-others); agents director/orchestrator/builder/checker/judge/evaluator rewrite; 7 patches in test/faults/autopilot/ and bin/release/faults autopilot --release; ARCHITECTURE.md, CHANGELOG.md, AGENTS.md, docs/test-speed.md, wiki restamp; commits; plans/WORKER_NOTES.md (doubts: ANSWERS.md is committed with the product, no-result sessions priced by estimate, caps count as exercised when the flag was passed, self-check copies protected/ into the worktree).
Uncommitted/dirty: skills/autopilot/scripts/autopilot.py, test/fixtures/autopilot/claude, test/helpers/autopilot.bash, test/machine/autopilot-findings.bats, test/machine/autopilot-phases.bats
Relaunch: 5:50 PM ET (job #81)

## PLAN "Autopilot runs in phases" — worker, 2026-12-07 6:49 PM ET

No live model run was started (the plan forbids it; the proof run is the user's). Everything below was seen this
session with the stand-in claude (`test/fixtures/autopilot/claude`); usage-guard launches used: 0 of 30.

Criteria:
- Done 1 / R1–R5, R17: built; proof-run part not verifiable here. Seen: `autopilot.sh stop-others` prints
  `unknown subcommand: stop-others` (tests in autopilot-phases and autopilot-run). A stand-in run of 2 phases, 3
  builders, reported with the real phone-shot, shows on its run screen `Phase 1: rounds 2, best b2, set aside b1: 1 of
  1, b3: 1 of 1, round 2 from b1`, `Phase 2: rounds 1, best b2, set aside b1: 2 of 2, b3: 2 of 2`, `Not exercised:
  none` (picture read by eye: /tmp/claude-1000/s/853153023162/scratchpad/view/run/report/05.png). Verified by: the
  proof run's report screen "The run".
- Done 2 / R6–R10: built; proof-run part not verifiable here. Seen: `Findings: found 1, fixed 1, left 0, open 0` on
  that screen; `checker-tests/p1/k2-answer.sh` in the run folder; `grep '^model:' agents/checker.md` prints
  `model: fable` (effort medium; builder and judge opus). Verified by: the proof run's `Findings:` line and
  `ls <run>/checker-tests/*`.
- Done 3 / R11–R12: built; proof-run part not verifiable here. Seen: `rounds 2 ... round 2 from b1`; the tests
  "reseed choice" and "no build passes: every branch starts the next round at the best build's commit" compare each
  branch's `git rev-parse` with the best build's commit. Verified by: a proof-run phase line with `rounds 2` and
  `git rev-parse auto/<run-id>/b<k>` against `rounds[].seed` in state.json.
- Done 4 / R13–R16: met for the stand-in, proof-run part not verifiable here. Seen: before `merge`,
  `git merge-base --is-ancestor <kept> main` fails; after it, succeeds and status reads `b2 merged into main at
  be17671a9a`. `bin/release/faults autopilot --release` printed `caught 7 of 7`, each fault caught by the test of
  its own part (phase seed, findings send-back, checker tests, reseed choice, judge, merge wait, caps).
- Done 5 / R18–R19: met for the stand-in. Seen: six `(was …)` values against the real folder
  /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23: `Cost (was $15.05)`, `Tokens (was 20.90
  million)`, `Asking you (was 14 min)`, `Waiting (was 1 min)`, `Working (was 31 min)`, `Whole run (was 45 min)`.
  $15.05 holds k2 and k3, which ended without a result line, priced from their tokens. `agents/director.md` step 3
  sends a `from <run folder>` launch to step 8: the menus left are phases, approaches, caps, start. The menus
  themselves need a live director session: not verifiable here.
- R20 and all: met. `test/run` ends `PASS 40 tests`; `test/run --only autopilot` `PASS 54 tests`;
  `--only agent-prompts` `PASS 12`, `--only installed-text` `PASS 4`, `--only helper` `PASS 13`. The five
  descriptions are one clause each (test in test/quick/autopilot.bats, with one-sentence steps).
- Also: `Left out:` line on the run screen (it wraps to a screen "The run (2)" when the run screen is full);
  `PYTHONWARNINGS=error` report and validate print no warning (`re.split(..., maxsplit=1)`).
- Docs: ARCHITECTURE.md, CHANGELOG.md, AGENTS.md, README.md. Wiki restamped and committed inside `wiki/` (98546ab);
  `helper-mcp/check-wiki-quotes` prints `35/35`.

How to show it:
- Proof run (the user starts it, in a fresh clone of the app's repo):
  `claude --agent director "from /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23"`.
- Without a model: `bats test/machine/autopilot-phases.bats test/machine/autopilot-findings.bats`; the kept stand-in
  report is /tmp/claude-1000/s/853153023162/scratchpad/view/run/REPORT.md with pictures in `report/` beside it.

For the evaluator:
- The builder count is not a menu of its own: the approaches question's chosen set has one line per builder, so the
  director's menus stay phases, approaches, caps, start.
- The checker got the `Write` tool for its tests. Whether a headless checker in auto mode may write into
  `<run>/checker-tests/`, outside its checkout, is only shown by a live run.
- `ANSWERS.md` is committed with the build. A session without a result line is priced at the run's dollars per token
  on the same model. The cost cap counts as exercised when the flag was passed to a session.
- A build with only a `note:` is no longer clean, so the old report test "the kept build's checker note" now reads the
  closest build's open note.
- A run without gallery items takes its output pictures from the kept build's checks (they came from main's checks
  when the merge ran before the report).
- The phase line names builders (`best b2`), as the plan words it; it is the one place a builder id shows.
- `test/quick/agent-prompts.bats` now accepts a script under `skills/autopilot/scripts/`: the evaluator names
  `autopilot.sh` for the merge.
- Five wiki quotes of planner.md and evaluator.md were stale before this plan (31 of 36 found); brought up to the
  agent files' words.
- `docs/test-speed.md` is left as it is: it records an earlier move of tests by their names at that time, and no
  test reads it.

## PLAN "Autopilot runs in phases": checked against the user's proof run — worker, 2026-12-08

Proof run: 1207-0a35 in /home/jaxon/files/mcps-assignment-creator-3 (started by the user, from 1207-aa23). Report:
`plans/auto/1207-0a35/REPORT.md`, run screen pictures `report/09.png` and `report/10.png` (both read by eye today).
- Done 1: met. Phase 1 rounds 1 best b1; Phase 2 rounds 3 best b3; Phase 3 rounds 2 best b1, each with its set-aside
  builds; `Not exercised: none`. `autopilot.sh stop-others` prints `unknown subcommand: stop-others`.
- Done 2: met. `Findings: found 3, fixed 3, left 0, open 0`; `checker-tests/p2/` holds 20+ scripts;
  `model: fable` in agents/checker.md.
- Done 3: met. Phase 3 `round 2 from b3`; state.json round 6 seed 05be04b, and `git merge-base --is-ancestor 05be04b`
  holds for b1, b2 and b3, each with one commit after it.
- Done 4: before the yes met (`kept-not-on-main`; status `merge: waiting for the yes`). After the yes: the user has
  not said it yet; it is the evaluator's question. Seen with the stand-in last session. `bin/release/faults autopilot
  --release` today: `caught 7 of 7`.
- Done 5: six `(was …)` values on screen 9: met. Menus: NOT met in the proof run. The director's session
  (~/.claude/projects/-home-jaxon-files-assistant-agent/ce0ed22f-….jsonl) asked Project, Phases, Publish to,
  Approaches, Session cap, Rounds, Start: two extra. Fixed in agents/director.md ("A run from a folder": only the four;
  a doubt about a copied line goes into the Start question's text), test added first in test/quick/autopilot.bats
  and seen failing. A live director session is needed to see the fix: not verifiable here (no live run by the build).
- R20 and all: `test/run` PASS 41; `--only autopilot` PASS 54 (before the director edit; the quick file passes after).

For the evaluator:
- "Project" was asked because the director was started in assistant-agent, not a fresh repo; "Publish to" because
  the copied directive pushes to a public repo that already exists. Both were sensible doubts, but the plan allows
  four menus, so they now ride in the Start question. If the user prefers the extra question, that is a plan change.
- The run took 20 h 38 min wall time ("Working: 20 h 21 min"): state.json shows `restarts: 2` and a gap between
  round 4 (Dec 7) and round 5 (Dec 8); the times count the stopped hours as working. Cost $54.32 against $15.05.
- Show it: the ten pictures in /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/report/.

## PLAN "A review of autopilot run 1207-0a35 as two phone-screen reports" — worker, 2026-12-08, 6:05 PM ET

Files: `plans/audit/1207-0a35/` — `A.md` (15 screens, `a-p1.png`..`a-p15.png`), `B.md` (34 screens, `b-p1.png`..
`b-p34.png`), `build.py`, `recompute.py` (+ `recompute.out`), `rerun.py` (+ `rerun.json`), `check.py`.
Redo: `cd plans/audit/1207-0a35 && python3 build.py && ~/.claude/local-tools/phone-shot.sh "$PWD/a" md A.md &&
~/.claude/local-tools/phone-shot.sh "$PWD/b" md B.md && python3 check.py` (`rerun.py` only to repeat the 9 live runs).
- Criterion 1: met. All 15 REPORT A pictures read by eye: Phases, Findings, Checker tests, Reseed, Judge and
  approaches, Caps and merge each open with the plan's Answer value; "What the report got wrong" has 7 items.
- Criterion 2: met. "Re-run today" (a-p14): findings 1-3 pass, `Checker tests: 54 of 54 passed`, c13, c16, c17
  each `passed 3 of 3`. From `rerun.json`: clone of `auto/1207-0a35/kept` at f39161f in the scratch folder; the 9 live
  runs took 10 to 16 s each and their output was read (real model output; 2 c17 runs had a rewrite round).
- Criterion 3: met. All 34 REPORT B pictures read by eye; every screen's first line is `Answer:`; six `(was …)`
  figures on Aims; 4 gallery items; 14 choice lines; 16 systems (check.py counts each).
- Criterion 4: met. `recompute.py` prints `1207-0a35 dollars: $54.3236 = $54.32; reported $54.32`;
  `grep -c "read 2026-12-0" B.md` = 163.
- Criterion 5: met. 49 pictures, all 780 wide, tallest under 1688; `grep -ci "proposed\|should merge"` 0 and 0;
  `git status --short` empty in claude-config and in mcps-assignment-creator-3. `check.py` ends `PASS`.

For the evaluator:
- report-writer not used: the plan fixes the form (`Label: value` screens built by build.py) and allows no model
  call but the 9 live runs.
- R4 `Round 3: $9.97, nothing kept`: b1's round 3 commit 3900bad is in main (points and due dates refused in
  fields), so the line reads `Round 3: $9.97, no fix of a finding kept`, with a `Kept from r3:` line under it.
- R9 dollars: by result lines the last run is $13.91; the run's report says $15.05 (it adds a $1.14 estimate for
  2 killed checkers). Shown as `$54.32 (was $13.91)` plus a Mismatch line; 3.9 times, or 3.6 against $15.05.
- Tokens: recomputed 38,978,066 against the report's 38,563,072: the director session (395,187) is in the
  assistant-agent project folder and was not counted. Six Mismatch lines, one per MISMATCH line of recompute.py.
- Waiting recomputes to 23 s (research file said 24). Idle 69,037 s = 19 h 11 min.
- The research file placed "On main: no" on REPORT.md screen 2; it is on screen 1. The item cites REPORT.md only.
- "Re-run today" does not redo a checker's reading of the c16 and c17 pages (no checker session allowed); the
  check commands themselves ran 3 times each. `rerun.json` is cited as a source though R17's list does not name it.
- A continued screen repeats its part's Answer line so that every screen opens with `Answer:`. "Caps and merge" and
  "Other systems" had no Answer wording in the plan; theirs are mine.
- Systems 13 and 14 have no link label (no address recorded on 2026-12-07); their lines end `no label, read 2026-12-07`.
- Show it: the pictures in plans/audit/1207-0a35/ (a-p1.png first, then b-p1.png).

## Rewrite in plain words (EVAL.md 2026-12-08, Amendment 2026-12-08)

Both reports rewritten from scratch; the old ones (A.md, B.md, build.py, check.py, pictures) are in
`plans/audit/1207-0a35/v1/`. Sources are `A.src.md` / `B.src.md`; `number.py` fills each `# REPORT X - n of N` banner.
Rebuild: `cd plans/audit/1207-0a35 && python3 number.py && rm -f a-p*.png b-p*.png && ~/.claude/local-tools/phone-shot.sh "$PWD/a" md A.md && ~/.claude/local-tools/phone-shot.sh "$PWD/b" md B.md && python3 check.py`
Show it: `plans/audit/1207-0a35/a-p1.png` to `a-p11.png`, then `b-p1.png` to `b-p27.png`.

- Amendment (plain words): met. All 38 pictures read by eye this session (a-p1..a-p11, b-p1..b-p27). No builder,
  checker, check, round, job or label ids on screen: builders are named by way of working (Schema, Template,
  Test-first), checks by their name or number in the list of 18, problems as Problem 1-3, outside pages by title
  and read date. A-1 explains builder, checker, judge, phase, round. Every screen opens `**Answer:**` in a sentence
  and the rest is sentences and lists. check.py's "no shorthand ids on screen" rule finds none.
- Fix found by eye: md2html numbers every list from 1, so lists continued on the next screen (choices 8-14, advice
  5-8, systems 4-16) showed 1-7 again. number.py now writes those items as bullets with the bold number;
  check.py rule "every numbered list on screen starts at 1" guards it. Also reworded three unclear B lines.
- Done 1: met. A shows Phases, Problems (2 screens), Hidden tests, Restarting, Judge, Ways of working, Limits and
  merge, each with its Answer; "What the run's own report got wrong" has 7 numbered items (a-p11).
- Done 4: met. a-p10: Problem 1/2/3's test: pass; 54 of 54 passed; three live checks "passed 3 of 3".
- Done 2: met. Each of 27 B screens opens with Answer; six "(last time …)" figures on b-p1; 4 Requests (b-p4);
  14 choices with verdicts 10/1/3 (b-p13, b-p14); 16 systems (b-p17..b-p21).
- Done 3: met. recompute.py prints `1207-0a35 dollars: $54.3236 = $54.32`; `grep -c "read 2026-12-0" B.md` = 87.
- Done 5: met. 38 pictures, all 780 wide, tallest 1654 (A) and 1688 (B); "proposed"/"should merge" 0 and 0;
  `git status --short` empty in claude-config and mcps-assignment-creator-3. check.py ends PASS.

For the evaluator:
- R17 says each line ends with its source. To keep screens readable, each claim's source label is in an HTML
  comment on its line (`<!-- src: ... -->`, not shown) and outside pages show title + read date in the text.
  check.py requires a src comment or read date on every claim line.
- Answer lines are plain sentences, not the plan's exact `Answer:` strings (the amendment replaces the Label: value
  form); the meaning is the same.
- Cursor's link is docs.grok.com/...: that is the address recorded in plans/research/autopilot-review-outside.md
  (cursor.com redirects there); not re-fetched (no new outside reads in this rewrite).
- No model calls in this rewrite; the 9 live runs are the ones in rerun.json.

## PLAN "Builders get different directions; REPORT A's style is the base report style" — worker, 2026-12-08, 11:19 PM ET

Criteria (what I saw this session):
- (a) directions before launch, one file per builder, own direction in each prompt: met. `test/machine/autopilot-directions.bats`
  test 1 passes (2 phases: `next: directions` after `worktrees` and after `phase`; `directions/p1/b1..b3.md` with Names
  Plain, Tabled, Tested; each `prompt.b<k>` holds its own Direction line).
- (b) two equal directions twice ends `stopped: directions`: met (same file, tests 2 and 3; the report of the stopped run says so).
- (c) met: `bin/release/faults autopilot --release` ends `caught 9 of 9` (phase-seed, reseed-choice and the two new ones,
  directions-equal and answer-checks, among them; output in plans/tmp/faults.txt); `test/run --only autopilot` ends
  `PASS 65 tests`. The phase and restart tests pass; their steps are unedited,
  but lines that asserted the approach text or the old `Label: value` report lines now assert the direction text and the new sentences.
- (d) "Directions tried" screen per phase in the phone pictures: met. Real phone-shot, two-phase run, 8 pictures viewed:
  screens 3 and 4 are "Directions tried, phase 1" and "phase 2".
- (e) every screen starts with `Answer:`; no id outside comments: met. All 8 pictures viewed; `sed 's/<!-- src:.*-->//' REPORT.md |
  grep -E "\b[bkc][0-9]+\b"` finds nothing (rc 1).
- (f) evaluator question and EVAL.md open with a plain sentence: built in `agents/evaluator.md` (Questions, EVAL.md format) and
  tested by text in `test/quick/autopilot.bats` test 7. Not verifiable here: a real evaluator session asking a question;
  the next evaluator run shows it.
- (g) `agents/direction-setter.md`: `effort: medium`, 5 numbered steps; `test/run --only agent-prompts` ends `PASS 12 tests`.
- (h) `test/run` ends `PASS 31 tests`.

How to show it: `AUTOPILOT_KEEP_REPORT=<dir> bats test/machine/autopilot.bats` leaves `<dir>/REPORT.md` and
`<dir>/report/01.png .. 08.png` (the two-phase fixture run; test 2 writes last). `docs/report-style.md` is the style page.

For the evaluator:
- "Existing tests pass unedited": the test helper `ap` now runs `directions` by itself after `worktrees` and `phase`, so
  the old test bodies keep their steps. Assertions on approach lines and on old report labels had to change, because R6 and
  R9–R11 replace both.
- The plan's Answer strings are used as written, with two additions: "1 problem is still open" in the singular, and a failed-check
  Answer names at most 3 checks, then "and <n> more."
- "The run" needs two screens even for a small run (14 sentences); both open with the same Answer.
- Cost and whole-run time appear as lines only beside an earlier run's figures; alone they are already in the Answer.
- A run started before this change (approaches, no directions) reports without a "Directions tried" screen and names builders
  "the first builder", "the second builder" (tested).
- "Directions tried" lists what only its checker raised for every builder, the kept one included.
- The Mac capture path was not run (no Mac here).

## EVAL 2026-12-08 fixes and Amendment 2026-12-09 ("Yes, require it") — worker, 2026-12-09, 2:10 AM ET

EVAL.md "Fix next", in order:
1. No real run: done. Real run `1209-be6e` on the trial project `plans/trial/wordstat` (a Markdown word-stats CLI, then an
   `--html` page): real direction-setter, builder, checker, judge and gallery sessions, 3 builders, 2 phases, no stand-ins.
   It began at 1:29 AM ET and ended at 1:48 AM ET, cost $4.32, and passed all 7 checks; the SVG chart version is kept as
   branch `auto/1209-be6e/kept` (not merged).
2. The differ check compared text only: fixed (16762c5). `Direction:` lines that are equal once the builders' names are
   taken out are refused, and so are two directions sharing half their words (small words aside). Two new tests in
   `test/machine/autopilot-directions.bats`; fault patch `directions-name-only` makes the first one fail.
3. "I didn't ask for this" (the `**Answer:**` line in EVAL.md): removed from `agents/evaluator.md` (a848880).
   `test/quick/autopilot.bats` test 7 now checks that line 2 of the format is `Verdict:` and that no Answer line is there.

Criteria, as of now:
- Amendment: met. Phase 1 directions: "Single file" (one wordstat.py), "Library first" (a package with `analyze()`),
  "Edge cases" (test notes first). Phase 2: "Template file" (string.Template + CSS bars), "SVG chart", "Native meters"
  (`<meter>` in a table). The first versions differ in their files and their design. I made each phase 2 build's page and
  looked at it on a phone screen: grey div bars, blue SVG bars, green meter bars (`<run>/worker-check/phase2-b*-page.png`).
  Report screens 4 to 9 ("Directions tried", phases 1 and 2), which I viewed: every builder has something that only it had.
  Phase 1: "kept all its code in one file, wordstat.py with 50 lines" / its package files / "tests/notes/ (10 files)".
  Phase 2: the template files / tests/test_page.py / tests/test_cli.py. The judge's quote names the design differences
  (an SVG bar chart vs the browser's gauges).
- (a)–(e), (g): still met. `test/run --only autopilot` ends `PASS 68 tests`. The real report: 13 screens, every one opens
  with `Answer:` (viewed 01–13), `plain-report.py` exits 0, and no id appears outside the comments (grep count 0).
- (c) faults: met. `bin/release/faults autopilot --release` printed `caught 10 of 10` at 9:28 AM ET on 2026-12-09, run against
  commit 4703896: phase-seed, reseed-choice and directions-name-only are among the 10 caught. The first try, at 1:59 AM, was lost
  when the machine restarted, so I ran it again. Afterwards, with nothing else running, `test/run` ended `PASS 31 tests` and
  `test/run --only autopilot` ended `PASS 68 tests`.
- (f): EVAL.md no longer has an Answer line (the user's words win over R13). The rule that each evaluator question opens
  with a plain sentence stays.
- (h) `test/run` ends `PASS 31 tests`. An earlier run failed 2 usage-guard tests. They count the real headless sessions
  running on the machine, and 2 of my checkers were running then. The rerun with none running passed.

Changed in the report while checking the real run (tests first, each seen failing):
- A version with no file of its own was "nothing only it had" (the Single file version shares wordstat.py and .gitignore).
  Now it is told apart by its count of code files or lines when no other version matches it (f82161b).
- Compiled files (`__pycache__`, `.pyc`) are left out of the list of files. Three or more files in one folder show as
  "folder/ (n files)".
- An id the judge put at the start of a sentence became "the X builder's version" in lower case. It now starts with a capital.
- The run screen's "The checkers found 0 problems" sat beside a checker's note on the Directions tried screen. It now says
  "On the versions kept, the checkers found ...".

How to show it: the report is `plans/trial/wordstat/plans/auto/1209-be6e/REPORT.md` with `report/01.png .. 13.png`. Screens
4–9 are "Directions tried". The directions are in `directions/p1/` and `directions/p2/`.

For the evaluator:
- I drove the run myself, one subcommand at a time (directions, launch, check, judge, phase, gallery, report, cleanup), with
  `AUTOPILOT_CLAUDE_FLAGS="--max-budget-usd 2.50 --max-turns 60"` and never more than 2 sessions at once. That kept the
  usage guard's limit of 2 headless sessions. There was no director or orchestrator session; the sessions that build were
  the real ones. 16 sessions were started (2 directions, 6 builders, 6 checkers, 2 judges), plus the gallery job.
- I chose the trial project and wrote its DIRECTIVE.md and criteria. The first bullet under "The user's words" is the
  user's own sentence about directions, so "The app" screen quotes it as "You asked for this". It describes the workflow,
  not wordstat.
- R7 says "nothing only it had" when a builder has no finding and no file of its own. The Amendment wants something only
  each version had. So the code-file/line sentence comes before that fallback. The fallback is left for versions that
  match on both counts.
- In phase 2 the SVG chart version's only file of its own is a test file. The screen shows its design through the judge's
  quote, not through a picture. The report does not show the builders' pages that were set aside; I viewed them myself
  (paths above).

## EVAL 2026-12-09 (EVAL.md as phone screens; fault run with no saved output) — worker, 2026-12-09, 12:41 PM ET

EVAL.md "Fix next", in order:
1. EVAL.md as screens: done. Commits 1488470 (tool), fcad4f7 (evaluator), 75cf3fe (records), bc8de30 (feature prefixes);
   wiki 2236e5b.
   - `agents/evaluator.md`, EVAL.md format: each heading starts a screen whose first line is `**Answer:**` and one plain
     sentence; every line under it is a full sentence with plain names. Requirement numbers, paths, sizes and helper lines go
     in an HTML comment after the line they back. The `Verdict:` line (line 2), the headings and the `[x]` / `[ ]` marks
     stay. The file speaks to the user as "you".
   - Step 8: after writing, `python3 ~/.claude/local-tools/md2screens.py --check plans/EVAL.md` prints
     `screens: <n>, each opening with its Answer` or `not screens: <why>`, naming the screen and the line to fix.
   - Phone path: `~/.claude/local-tools/phone-shot.sh plans/phone/<NN>-eval screens plans/EVAL.md` gives one picture per
     screen (banner "Eval <date> - k of n", title, Answer), and the next message holds one Read per part.
   - New `local-tools/common/md2screens.py` (linked by `./install.sh`; `./install.sh --check`: all checks passed).
2. Fault run with no saved output: rerun, see the "Faults" line below (output saved in `plans/tmp/`).

Criteria (Amendment 2026-12-09, "EVAL.md as phone screens"):
- EVAL.md written as screens in the report's style, Verdict line and headings kept: met. `test/quick/autopilot.bats` test 7
  checks the format block. Line 2 is `Verdict:`, and each of the 4 headings is followed by an Answer line (5 in all). It
  also checks that the check and the phone command are named. `test/quick/phone-screens.bats` (4 tests) checks the drawn
  page: 4 screens, each with its bar, title and Answer; ✓/✗ marks; nothing from the comments or the Verdict line shown. It
  also checks the split screen "Criteria (2)", which keeps its Answer. Five malformed files are each refused with one
  `not screens:` line, and with no page made.
- Phone path shows the screens as pictures: met as far as it can be checked here. `test/machine/phone-screens.bats` makes
  real pictures (Playwright on WSL): one per screen, each 780 px wide, at most 1688 tall, starting with the banner colour.
  I drew a sample EVAL.md (this round's EVAL rewritten as screens) with the installed tool: 6 pictures (780x692, 858,
  1374, 1056, 588, 950). I looked at all 6. Each has the banner, title and Answer. "Criteria (2)" repeats the Answer, and
  the marks line up with the text under them (fixed this round: a space after the mark pushed the first row right).
  Sample: `/tmp/claude-1000/s/196930176711/scratchpad/sample/plans/EVAL.md`, pictures in `.../sample/ph/`.
  The tool changed after those pictures (the encoding fix at 12:36 PM ET), so I redrew them at 1:53 PM ET with the
  installed tool on dda2257. `--check` printed `screens: 6, each opening with its Answer`, and the 6 pictures came out
  780x692, 858, 1374, 1056, 590 and 950 (`.../sample/ph2/`). I looked at all six again, with the same result as above.
- Earlier criteria: unchanged by this round, except R13 and the "no Answer line" rule, which the amendment replaces.

Tests (all ran this session):
- `test/run --only phone-pictures`: `PASS 23 tests` (11 macOS-only tests skipped; the real-picture test ran, 6.6 s).
- `test/run --only autopilot`: `PASS 68 tests`; `test/run --only evaluator-tools`: `PASS 63 tests` (12 skipped), both
  12:40 to 12:46 PM ET on the committed tree (bc8de30).
- Faults: `bin/release/faults autopilot --release`, run alone on bc8de30 (0 uncommitted paths), 12:46:31 PM to
  1:42:44 PM ET: `caught 10 of 10`, `phase-seed` and `reseed-choice` among them; each fault ran the 68 tests tagged
  feature:autopilot (8 files), and the run without a fault passed them. Output as printed, with the command, commit and
  times: `plans/tmp/faults-autopilot-2026-12-09-1246-ET.txt`; the tests that failed for each fault:
  `plans/tmp/catches-autopilot-2026-12-09-1246-ET.txt`. This replaces the 9:28 AM claim, which had no saved output
  (`plans/tmp/faults.txt` is an older 9 of 9 run, left as it was).
- New tests seen failing first: autopilot.bats test 7 (old format), phone-screens.bats test 1 (space after the mark),
  test 4 (UnicodeEncodeError on ✓ with cp1252 output, as on Windows).
- Fault patches `phone-pictures/screen-split-loses-answer` and `screen-shows-ids`: with each applied by hand,
  phone-screens.bats test 2, resp. test 3, fails; both pass without them.
- Faults, phone-pictures: `bin/release/faults phone-pictures --release` on bc8de30, 1:42 to 1:44 PM ET, printed
  `caught 2 of 3` and exited 1. Both new patches were caught, but the old patch failed with `error
  phone-pictures/short-page-blank-tail: the patch does not apply: error: patch failed:
  local-tools/macos/phone-bidi.py:151` (`plans/tmp/faults-phone-pictures-2026-12-09-1342-ET.txt`). Cause: since
  82f0b30 (2026-12-07) a short page's height is measured in `local-tools/common/phone-cuts.js`, not in phone-bidi.py.
  Fixed in c9b7006: the same fault (a short page takes scrollHeight, never under the screen's height) is planted in
  phone-cuts.js. Rerun on c9b7006, 1:46 to 1:48 PM ET: `caught 3 of 3`, exit 0. `short-page-blank-tail` is now caught
  on Linux too, by `test/machine/phone-cuts.bats` "a short page's picture is as tall as its content ...".
  `range-line-numbers-restart` and `terminal-colours-lost` print `mac-only` (their tests skip off macOS). Output:
  `plans/tmp/faults-phone-pictures-2026-12-09-1346-ET.txt`, with the catches beside it. dda2257: CHANGELOG line, and
  `docs/test-speed.md`'s Mac-only line now names two phone-pictures faults.
- R14: `test/run --only agent-prompts` gave `PASS 12 tests` (1:49 PM ET). `agents/direction-setter.md` line 5 reads
  `effort: medium`, and it has 5 numbered steps.
- `test/run` (plain) on the final tree: met. It gave `PASS 31 tests` in 5 s at 1:51 PM ET on c9b7006, clean, and again
  for the dda2257 change (core files only; no feature claims CHANGELOG.md or docs/).
- Change runs, one per commit: the commit's files were laid uncommitted over its parent in a scratch worktree, then
  plain `test/run` ran there (script: `/tmp/claude-1000/s/196930176711/scratchpad/change-runs.sh`).
  - First try, about 12:30 to 12:40 PM ET: three of four failed on time alone (12 s, 11 s and 18 s).
  - Rerun at 1:49 PM ET, with no fault run going:
    - 1488470: `PASS 49 tests`;
    - fcad4f7: `PASS 43 tests`;
    - 75cf3fe: `PASS 31 tests`;
    - c9b7006: `PASS 31 tests`;
    - bc8de30 (test/features.txt, one line): not done. Command: `test/run` in that worktree. Error:
      `FAILED time: run took 13 s (limit 10 s)` / `FAIL 1 of 63`, at 1:49 and again at 1:50 PM ET (18 s at 12:39 PM
      ET). Every test passed; no `not ok` line.
  - Why bc8de30 is slow: a change to test/features.txt is a test-runner change, so the run holds the test-runner's
    quick files. `test/quick/release-tools.bats` alone took 5.47 s here on HEAD (10 s inside the run). Any change to
    that file runs this same set of files, whatever the edit.
  - This WSL has 4 processors (`processors=4` in `C:\Users\Jaxon\.wslconfig`; the 10 s limit came in with 04743f2,
    measured on 12), and Deadlock is open (`game-guard.sh`: `game: deadlock`).
  - `docs/test-speed.md` says the fix for a busy machine is to wait, not to raise the limit, so I left the limit and
    the job count unchanged.
  - The line itself is needed: without it a change to md2screens.py or md2html.py would not run phone-screens.bats.

Every criterion of PLAN.md, as of 1:53 PM ET on dda2257:
- Done 1 / R1–R4, Done 1 / R3: met. `test/run --only autopilot` gave `PASS 68 tests` (12:40 PM ET, bc8de30); it
  includes test/machine/autopilot-directions.bats.
- Done 2 / R5: met. The phase and restart tests are unedited this round and passed in the same run. The saved fault run
  caught `phase-seed` and `reseed-choice` (10 of 10).
- Done 3 / R7, Done 4 / R8–R11: met. The same run passed "a two-phase run's report from the real phone-shot has a
  Directions tried screen per phase, and every screen opens with Answer:" and the plain-report checks.
- Done 5 / R12: met; autopilot.bats test 7 checks the question format. R13 is replaced by the amendment below.
- R14: met (`PASS 12 tests`, above).
- `test/run` ends `PASS <n> tests`: met on the final tree (`PASS 31 tests` on dda2257, clean, 1:53 PM ET). One change run, bc8de30's, is not done:
  13 s against the 10 s limit, with every test passing (above).
- Amendment "Yes, require it" (a real run): passed in the last EVAL (run 1209-be6e); this round did not touch it.
- Amendment, EVAL.md as screens: met. Amendment, the phone path shows them as pictures: met as far as it can be
  checked here. The instructions and real pictures were checked; no evaluator session ran (it needs you).

How to show it: `cd <scratch> && ~/.claude/local-tools/phone-shot.sh <out> screens plans/EVAL.md` on any EVAL.md written
in the new format (the sample above works); `python3 ~/.claude/local-tools/md2screens.py --check plans/EVAL.md` for the
check alone. The current `plans/EVAL.md` is in the old format and gets `not screens: ...` (expected: it predates this).

For the evaluator:
- `examples/first-project/plans/EVAL.md` stays in the old format: it is the record of a real eval from 2026-10-11, and
  ARCHITECTURE.md says the sample changes only with the wiki walkthrough.
- A real evaluator session that writes EVAL.md and shows its screens was not run (it needs a user to answer). What is
  checked: the instructions (test 7), the check, the drawing and the real pictures.
- The banner reads "Eval <date> - k of n" (from plans/EVAL_NOTES.md: label and page on each picture).
- On the desktop path the evaluator runs the same `--check` but shows no pictures; the amendment asks for pictures on the
  phone path only.
- A split screen is cut by the same conservative height estimate as the run report, so a picture can end with white space
  (screen 3 of the sample: 687 of 844 css px).
- I fixed `phone-pictures/short-page-blank-tail`, an older fault patch outside this round's ask, because the
  phone-pictures fault run I needed for the two new patches exited 1 on it. The patch kept its first line. Only the
  place moved, to `phone-cuts.js`, where the short-page height is measured now.
- `wiki/AI-Tells.md` is untracked in the wiki repo. It is not from this session, so I left it as it is.
- How to see the rerun faults: `cat plans/tmp/faults-autopilot-2026-12-09-1246-ET.txt` and
  `cat plans/tmp/faults-phone-pictures-2026-12-09-1346-ET.txt` (command, commit, start and end in ET, and every line
  `bin/release/faults` printed).
