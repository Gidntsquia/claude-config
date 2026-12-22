# Spec: A review of autopilot run 1207-0a35 as two phone-screen reports: the rebuild, then the six questions again

## Ask
"Review the autopilot run we just completed. I want you to investigate how well it went like last time."

- What the review answers: "Both, rebuild first"
- Scored on: "Cost and time vs 1207-aa23", "Is the kept app good", "Each part's real effect"
- How you tell it is right: "Numbers recomputed (Recommended)", "Every claim cites a file", "Findings re-run by hand", "Outside sources, dated"
- Outside research: "Full search again"
- App quality: "I judge from the gallery"
- Re-run: "Model checks 3 times"
- Ending: "Proposed changes tend to not work well, so skip them. I don’t care much about this project— it’s just a test project for how." Reading confirmed: "Yes, as read (Recommended)" (no proposed-changes screen, no merge advice; each report ends on its last finding; the gallery screens stay).
- Layout: "Two reports"

## What to build
"Review the autopilot run we just completed. I want you to investigate how well it went like last time." The purpose: show how well run 1207-0a35 went, first whether each rebuilt part did its job ("Each part's real effect"), then the last audit's six questions again, as phone screens of `Label: value` lines.

## Done when
1. The user scrolls REPORT A and finds one screen per rebuilt part, each opening with `Answer:` and showing what the part changed in the kept build (R1–R8).
2. The user scrolls REPORT B and finds the six questions, each `Answer:` carrying `(was …)` from the audit of 1207-aa23 (R9–R15).
3. Every dollar, token and second equals the recompute script's output, and every line stating that something happened ends with a file, commit or link label (R16–R18).
4. A "Re-run today" screen shows pass or fail for the 3 findings and the 54 checker tests, and `passed <n> of 3` for each model check (R7).
5. Neither report holds a proposed change or merge advice; `git status --short` is empty in both repos (R19–R20).

## Facts
Research ran after round 3, because the screens are written from its findings; tier repo and external, three researchers, budgets raised by "Full search again".
- The run's timeline, per-round results, the 3 findings with re-test commands, checker tests, judge, reseed seeds, approaches, caps, recomputed figures, criteria, gallery, merge state, wastes and report errors: `plans/research/autopilot-review-run.md`, each under its own heading.
- The system's 22 design choices, repaired steps, rule status, file-against-script differences, tests, restart, steps that can pass without doing their job, unpatched parts and design inefficiencies: `plans/research/autopilot-review-system.md`.
- Guidance pages, the ten systems opened today, evidence, the 14-choice table, link labels A–AI with read dates: `plans/research/autopilot-review-outside.md`.
- Run folder: `/home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/`; last run: `/home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/`; last audit: `plans/audit/1207-aa23/` (`AUDIT.md`, `recompute.py`, `build.py`).
- The kept build was merged to main at 5:34 PM ET on 2026-12-08; branch `auto/1207-0a35/kept` still exists (run file, "Merge state").
- Checks c13, c16 and c17 call the model; no checker test does (run file, "Criteria", "Checker tests").
- Unverified: Codex `--attempts`, the Amp models page (404), AlphaEvolve, Run5's URL; listed in the outside file under "Not read"; both outcomes built: requirement 15.

## Requirements
Parts from: "Both, rebuild first" and "Cost and time vs 1207-aa23, Is the kept app good, Each part's real effect".

A. REPORT A, the rebuild: serves done-checks 1 and 4
1. (user, "Each part's real effect") Screen "Phases": `Answer: fired, 3 phases, 6 rounds`; per phase its rounds, best build, builds set aside and dollars; `Sessions stopped early: 0`; `Round 5: b1, b2 failed c1, never checked, $3.71`.
2. (user, same) Screen "Findings": `Answer: 3 found, 3 marked fixed, 2 by changing the data to fit the test`; per finding: title, found by, round, sent to, fix commit, `Changed:` what the commit touched.
3. (user, same) Screen "Checker tests": `Answer: 54 written, 45 ran, 9 never ran`; tests run per round; the 4 failures and what became of each; `Protected folder: absent`.
4. (user, same) Screen "Reseed": `Answer: fired 3 times; round 3's seed left b3's fixes behind`; per reseeded round: seed commit, source build, the rule that picked it; `Round 3: $9.97, nothing kept`.
5. (user, same) Screen "Judge and approaches": `Answer: 3 runs, builds converged after reseed`; per run the pair, the kept build and the judge's ground quoted; per builder its approach line and one observation from "Approaches".
6. (default) Screen "Caps and merge": session cap, round cap, most expensive session, `Cap hit: none`; `Merge: on main since 5:34 PM ET`; the director's seven menus in order.
7. (user, "Findings re-run by hand", "Model checks 3 times") Screen "Re-run today", from a clone of `auto/1207-0a35/kept` in a scratch folder: each finding's test and each of the 54 checker tests run once; c13, c16, c17 three times, `passed <n> of 3`.
8. (default) Screen "What the report got wrong": one line per item under "What the report does not show or shows wrongly".

B. REPORT B, the six questions: serves done-check 2
9. (user, "Cost and time vs 1207-aa23") Screen "Aims": `Answer: partly (was partly)`; dollars, tokens and the four times as `<1207-0a35> (was <1207-aa23>)`; `Idle: 19 h 11 min counted as working`; `Why:` lines from "Why 3.6 times the cost".
10. (user, "I judge from the gallery") Screen "The app": `Answer: yours, from the gallery`; per item `Input:`, `Output:`, `Pictures:`; then `Checks: 18 of 18` with the 18 `short` names.
11. (default) Screens "Pruning" and "Checkers": `Answer: yes, nobody stopped, best build seeds each phase (was no, saved nothing)`; `Answer: yes, 3 findings (was not exercised)`; each with `More: REPORT A, <screen>`.
12. (default) Screen "Inefficiencies": `Answer: yes, 5 in the run, 6 in the design (was yes, 5)`; one line per item of "Top 5 wastes" and "Inefficiencies built into the design"; then `Left out of the $54.32:` lines.
13. (default) Screen "Design": `Answer: partly (was partly)`; the last audit's 6 steps as repaired, partly or still so; the 7 "Steps that can pass without doing their job"; differences a–g; `Tests with a real model: none`; `Fault patches: 7`.
14. (user, "Full search again") Screen "Anthropic guidance": `Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)`; the 14 choices with label and read date; "Guidance the system does not follow" as quoted-source lines; a `Links:` block.
15. (user, same) Screen "Other systems": the ten opened today and the six read 2026-12-07, each with `Attempts:`, `Verifier:`, `Pick:`, `Merge:`; choices 3, 6, 7, 9, 11 as `Same as:`, `Unlike:`; `Our research: 3 followed, 3 partly, 2 not (was 7 not followed, 1 addressed)`; `Not read:` the four names.

C. Trust: serves done-check 3
16. (user, "Numbers recomputed") `plans/audit/1207-0a35/recompute.py` prints both runs' dollars, tokens and four times by one method; screens take figures from it; a difference from the run's report is a `Mismatch:` line on that screen.
17. (user, "Every claim cites a file") Each line stating an event ends with its source: a path under the run folder, a commit, `autopilot.py:<line>` or a link label.
18. (user, "Outside sources, dated") Each guidance or system line ends with its label and that label's own read date, 2026-12-08 or 2026-12-07.

D. Form: serves done-check 5
19. (user, "Two reports") `plans/audit/1207-0a35/A.md` and `B.md`, pictures `a-p<n>.png`, `b-p<n>.png`, 780 px wide, at most 1688 tall; banner `REPORT A - <n> of <N>`; every line `- Label: value`; times ET.
20. (user, "skip them") No screen, line or label proposes a change or advises on the merge; nothing outside `plans/audit/1207-0a35/` and the scratch clone is created.

## Constraints
- Stack: Python 3 standard library and `~/.claude/local-tools/phone-shot.sh`, as `plans/audit/1207-aa23/build.py` uses them. No new dependency.
- The only model calls are the 9 live runs of c13, c16 and c17; no builder, checker or judge session starts.
- No file under `agents/`, `skills/`, `test/`, `docs/` or either project repo is edited; no `test/run` is due.
- Screens use only the run id, b1–b3, k1–k3, c1–c18 and r1–r6 as ids, each defined on first use; full sentences only as quotes.

## Acceptance criteria
- [ ] Done 1 / R1–R6, R8: REPORT A pictures show the six part screens with the `Answer:` values above and the "got wrong" screen with 7 lines.
- [ ] Done 4 / R7: "Re-run today" shows 3 finding lines, `Checker tests: <n> of 54 passed`, three `passed <n> of 3` lines.
- [ ] Done 2 / R9–R15: each REPORT B screen's first line is `Answer:`; six `(was …)` figures on "Aims"; 4 gallery items; 14 choice lines; 16 systems.
- [ ] Done 3 / R16–R18: `python3 plans/audit/1207-0a35/recompute.py` prints $54.32 for this run; `grep -c "read 2026-12-0" B.md` is at least 30.
- [ ] Done 5 / R19–R20: every picture 780 px wide; `grep -ci "proposed\|should merge" A.md B.md` is 0; `git status --short` empty in both repos.

## Amendments
- 2026-12-08 "This is unclear; it's filled with shorthand that I am not privy to" / "Same issue as before. Rewrite the report" / "Send back to the worker. It doesnt need a planner run"
  - [ ] (user) Both reports are rewritten so a reader who never saw the run understands every screen: no unexplained ids or abbreviations (builders, checkers, checks, rounds named in plain words), each screen says in plain sentences what happened and what it means. Observe: scroll the new a-p*.png and b-p*.png; nothing needs a lookup.
    Replaces: Constraint "Screens use only the run id, b1–b3, k1–k3, c1–c18 and r1–r6 as ids ... full sentences only as quotes"; R19 "every line `- Label: value`"
