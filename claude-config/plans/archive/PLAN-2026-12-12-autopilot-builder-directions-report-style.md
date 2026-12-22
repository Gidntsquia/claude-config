# Spec: Autopilot builders get different directions at each phase start, and REPORT A's style becomes the base report style

## Ask
"Replan based on plans/EVAL.md"

From `plans/EVAL.md` (archived as `plans/archive/EVAL-2026-12-08-review-of-run-1207-0a35.md`), the user: "This looks good. Here's what I want: it seems the system worked, but we have an issue where our pruning and rebasing approach leads to the end results being nearly identical which somewhat defeats the purpose of having multiple runs at all. The report you made here is good; I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one. Let's send back to the planner now"

- Builder design: "None of these; I like the idea of pruning and then rebasing; I simply want the different builders to go in different directions once they start each phase so that we explore the build space more". Reading confirmed: "Yes, but someone else sets the directions" (restarts stay as now; at the start of every phase one separate session writes three clearly different directions and hands one to each builder).
- How to tell it worked: "Yes, that screen (Recommended)" (one "Directions tried" screen per phase: each builder's direction in one plain sentence, which the judge kept and why, what only one builder's version had or caught).
- Who picks the kept version: "Judge picks, as now"
- Which reports follow the style: "Autopilot's end-of-run report (Recommended)", "Evaluator's questions and EVAL.md"
- REPORT B: "Leave it, not part of this plan (Recommended)"
- Research: "expand your research" (standing instruction; done in two passes)
- Focus: "Yes, lead with directions per phase (Recommended)"

## What to build
"Replan based on plans/EVAL.md", "our pruning and rebasing approach leads to the end results being nearly identical which somewhat defeats the purpose of having multiple runs at all. The report you made here is good; I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one." The purpose, in the user's words: "I simply want the different builders to go in different directions once they start each phase so that we explore the build space more", with pruning and rebasing kept, and REPORT A's style as the base for both workflows' reports.

## Done when
1. In a run, before any builder of a phase starts, one separate session has written a different direction for each builder, and each builder's prompt carries its own (R1–R4).
2. Restarts behave as before: every builder starts a phase from the kept version and restarts from the round's best after a round with no clean version (R5).
3. The user scrolls the end-of-run report and finds one "Directions tried" screen per phase (R7).
4. Every screen of the end-of-run report opens with a plain-sentence `Answer:` and names builders, checks and rounds in plain words (R8–R11).
5. An evaluator question and an `EVAL.md` each open with a plain sentence a reader who never saw the work understands (R12–R13).

## Facts
Research ran after round 1 (the builder design needed options the user could not pick from memory) and again after round 2 on "expand your research"; tier repo and external, five researchers in all.
- How autopilot seeds builders, sends findings back and feeds the judge, with line numbers: `plans/research/builder-diversity.md`, "How autopilot seeds builders today".
- Report code, its tests and fault patches, and the evaluator lines on questions and `EVAL.md`: same file, "Where the reports are written".
- In run 1207-0a35 the builders were about 1,000 lines apart in a phase's first round and 40 to 70 after each restart: same file, "What three builders bought in the two runs".
- Different plans make attempts differ; wording alone gives little: same file, "When rival attempts pay".
- The user's earlier words on builders, restarts and approaches: same file, "The user's earlier words on several builders".
- The approved style is `plans/audit/1207-0a35/A.md` (11 screens; user: "This looks good").
- `agents/judge.md` and `agents/builder.md` name `model: opus`, `effort: medium` (read 10:20 PM ET, 2026-12-08).
- No shared report style file exists; `docs/agent-style.md` holds the rules for agent files.

## Requirements
Parts from: "our pruning and rebasing approach leads to the end results being nearly identical ... I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one."

A. Different directions each phase: serves done-checks 1, 2, 3
1. (user, "someone else sets the directions") `status` prints `next: directions` at the start of every phase, before `launch`; `autopilot.py directions` starts one headless session of a new agent, `agents/direction-setter.md`, and prints one line.
2. (user) That session reads the directive, the phase's criteria and the kept version, and writes `<run>/directions/p<phase>/b<k>.md` per builder: line 1 `Name: <one or two words>`, line 2 `Direction: <one sentence>`, then at most 150 words.
3. (default) `directions` passes when every builder has a file and no two `Name:` or `Direction:` lines are equal; otherwise it starts the session once more; a second failure ends the run `stopped: directions`.
4. (user) In a phase's first round, builder k's prompt carries its file under "## Your direction". After a mid-phase restart every prompt carries the seed version's direction and the problems to fix (assumed).
5. (user, "I like the idea of pruning and then rebasing") `phase` and `round` reset branches exactly as today; the `phase-seed` and `reseed-choice` fault patches are still caught.
6. (default) Directions replace the per-run one-line approaches: the director stops asking for them, `start` needs no `approaches/`, and the judge (user, "Judge picks, as now") receives each clean version's direction file.
7. (user, "Yes, that screen") The report has one "Directions tried" screen per phase: each builder's `Direction:` sentence; the version kept, with the judge's reason quoted; per builder, problems only its checker raised and files only its first-round version had; with none, "nothing only it had".

B. Base report style, autopilot: serves done-check 4
8. (user) `docs/report-style.md` states the style once: each screen opens with `**Answer:**` and one plain sentence; plain names; full sentences; sources in HTML comments; times in ET; one screen of `A.md` quoted as the example.
9. (user) Every screen `report` writes opens with an `Answer:` sentence built from the run's data: "What was checked" reads "All <n> checks passed." or "<f> of <n> checks failed: <names>."; "Open notes" reads "No problems are open." or "<n> problems are still open on the kept version."
10. (default) "The run" opens "The run took <time> and cost $<x> over <p> phases and <r> rounds."; a capped run opens "The run stopped at its round limit in phase <p> and kept no version."; a gallery screen opens "Given <input>, the app produced this."
11. (user) Screens name a builder "the <Name> builder" for the phase, a check by its `short`, a round "round <n>"; ids such as b1 or c13 appear only in the HTML comments; lines under the Answer are full sentences.

C. Base report style, evaluator: serves done-check 5
12. (user, "Evaluator's questions and EVAL.md") `agents/evaluator.md` has each criterion question open with one plain sentence on what was run and seen, naming things in plain words, then the question; it cites `docs/report-style.md`.
13. (user) `EVAL.md` keeps its headings and `Verdict:` line and gains an `**Answer:**` sentence under the title; each criterion line says in plain words what was checked before any requirement number.

D. Records: serves all
14. (default) `agents/direction-setter.md` fits `docs/agent-style.md`: one-clause description, `model: opus`, `effort: medium`, numbered steps, a reason with each rule, a last-step line. `agents/orchestrator.md`, `builder.md`, `director.md`, `judge.md` say what requirements 1–6 changed.
15. (default) The direction session's cost and time count in the report's totals and fall under the session cap.

## Constraints
- Stack: what the repo uses: Python 3 standard library in `skills/autopilot/scripts/autopilot.py`, bash, bats; no new dependency.
- Tests first, per `TESTING.md`, tagged `feature:autopilot`; one new fault patch each for requirements 3 and 9 under `test/faults/autopilot/`; a change is done at `PASS <n> tests` from plain `test/run` and `test/run --only autopilot`.
- `ARCHITECTURE.md`, `AGENTS.md` (the report bullets) and `CHANGELOG.md` under `## Unreleased` are updated; after changing quoted agent lines, `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes` run and the wiki is committed.
- A run folder made before this change (with `approaches/`, no `directions/`) still reports.
- The report-writer's essays, the worker's notes and REPORT B are left as they are.

## Acceptance criteria
- [ ] Done 1 / R1–R4: in the fixture run, `status` prints `next: directions` before `launch` in each phase; `directions/p1/` holds one file per builder with different `Name:` lines; each builder's prompt file contains its own direction.
- [ ] Done 1 / R3: with a stand-in that writes two equal directions twice, the run ends `stopped: directions`.
- [ ] Done 2 / R5: the existing phase and restart tests pass unedited; `bin/release/faults autopilot --release` still catches `phase-seed` and `reseed-choice`.
- [ ] Done 3 / R7: phone pictures of the fixture run's report show a "Directions tried" screen per phase.
- [ ] Done 4 / R8–R11: every screen in those pictures starts with `Answer:`; `grep -E "\b[bkc][0-9]+\b"` over `REPORT.md` with comments removed finds nothing.
- [ ] Done 5 / R12–R13: the evaluator's next question and `EVAL.md` open with a plain sentence; the user reads both without a lookup.
- [ ] R14: `agents/direction-setter.md` carries `effort: medium` and numbered steps; `test/quick/agent-prompts.bats` passes.
- [ ] `test/run` ends `PASS <n> tests`.

## Amendments
- 2026-12-09 "Yes, require it" (to: add a real run showing clearly different builder versions as a must-pass)
  - [ ] A real unattended run (real direction-setter and builder sessions, no stand-ins) writes a direction per builder in each phase whose plans differ in substance, not only in name, and the builders' first-round versions in a phase differ clearly (files or design, shown on the "Directions tried" screen with something only each builder's version had). (user)
- 2026-12-09 "I wanted the evaluator to use this new report format that we’ve been working on here—has that been baked in to the default?"; asked which output, chose "EVAL.md as phone screens"
  - [ ] `plans/EVAL.md` is written as screens in the style of `docs/report-style.md`, like the run report: each screen opens with `**Answer:**` and one plain sentence, every line under it is a full sentence with plain names, and the `Verdict:` line and the headings other agents read are still there. (user)
  - [ ] On the phone path, after writing `EVAL.md`, the evaluator shows its screens to the user as phone pictures in the chat. (user)
    Replaces: R13, and the removal of the EVAL.md Answer line after "I didn't ask for this" (2026-12-09)
