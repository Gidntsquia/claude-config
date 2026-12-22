<!-- REPORT A on autopilot run 1207-0a35: the rebuild, part by part; one phone screen per part; numbers from recompute.py -->

<!-- part -->
# REPORT A - 1 of 15
## Phases
- Answer: fired, 3 phases, 6 rounds
- Asked: "Review the autopilot run we just completed. I want you to investigate how well it went like last time."
- Run: 1207-0a35 (last run: 1207-aa23)
- Run folder: /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35
- Sources: files of the run folder, commits, autopilot.py lines
- Builder: b1, b2, b3
- Checker: k1, k2, k3, one per builder
- Check: c1 to c18
- Round: r1 to r6; phase 1 is r1, phase 2 r2 to r4, phase 3 r5 and r6
- Phase 1: r1, best b1, set aside b2 b3, $12.89, state.json
- Phase 2: r2 r3 r4, best b3, set aside b1 b2, $27.43, state.json

<!-- part -->
# REPORT A - 2 of 15
## Phases (continued)
- Answer: fired, 3 phases, 6 rounds
- Phase 3: r5 r6, best b1, set aside b2 b3, $14.01, state.json
- Phase 2 started from: 6bab7f3, b1's phase 1 build, state.json
- Phase 3 started from: cc57060, b3's phase 2 build, state.json
- Reset each phase: all three builders, autopilot.py:1683-1689
- Sessions stopped early: 0, jobs/
- Round 5: b1, b2 failed c1, never checked, $3.71, results/b1.r5.json
- c1 failure: EPIPE on `echo []`, results/b1.r5.c1.txt
- Finished builder sessions: 18 of 18, jobs/
- In the kept build: phase 1 by b1, phase 2 by b3, phase 3 by b3 then b1, 6bab7f3 cc57060 05be04b f39161f

<!-- part -->
# REPORT A - 3 of 15
## Findings
- Answer: 3 found, 3 marked fixed, 2 by changing the data to fit the test
- Finding 1: "The validator rejects a field one word over its own cap", findings/b1.r2.json
- Found by: checker test p1/caps-per-field.sh, r2, all three builds, results/b1.r2.tests.json
- Test said: "accepted: rubric[1].levels[2]", results/b1.r2.tests.json
- Sent to: b1, b2, b3 in r3 and in r4, state.json
- In r3: b3 marked fixed, b1 and b2 open, findings/b3.r3.json
- Fix commit: cc57060, b3 in r4
- Changed: 3 fixtures, the schema, the pages, 3 test files, cc57060
- Not changed: lib/validate.mjs, cc57060

<!-- part -->
# REPORT A - 4 of 15
## Findings (continued)
- Answer: 3 found, 3 marked fixed, 2 by changing the data to fit the test
- Finding 2: "The flagger catches an em dash, an emoji", findings/b1.r2.json
- Found by: checker test p1/flagger-other-tells.sh, r2, all three builds, results/b1.r2.tests.json
- Test said: "2 AI tells found", results/b1.r2.tests.json
- Sent to: b1, b2, b3 in r3 and in r4, state.json
- Fix commit: cc57060, the same rubric shape change
- b2 on both: "fail only because the checker tests write rubric[N].levels[M]", ASSUMED.md
- b3 on both: "Rubric rows are now {criterion, levels:[meets, partly, not yet]} because round 1 findings 1 and 2 test rubric[i].levels[j]", ASSUMED.md

<!-- part -->
# REPORT A - 5 of 15
## Findings (continued)
- Answer: 3 found, 3 marked fixed, 2 by changing the data to fit the test
- Finding 3: "Critic findings silently dropped, files still written", findings/b3.r5.json
- Found by: k3 reading b3's build, r5, findings/b3.r5.json
- Sent to: b1, b2, b3 in r6, findings/b3.r5.md
- Fix commit: f39161f, b1 in r6, kept
- Other fixes, set aside: e5bc984 by b2, 261d31b by b3
- Changed: lib/generate.mjs, test/generate.test.mjs, README.md, f39161f
- Marked fixed by: k1, k2, k3 in r6, findings/b1.r6.json
- Never sent on: 2 failed tests on b3 in r3, findings/b3.r3.json
- Never sent on: 6 notes on builds not chosen, findings/b3.r1.json, findings/b2.r6.json
- In the kept build: rubric rows are {criterion, levels[3]}, cc57060
- In the kept build: the driver keeps every critic finding, f39161f
- Today: finding 1 pass, finding 2 pass, finding 3 pass, rerun.json

<!-- part -->
# REPORT A - 6 of 15
## Checker tests
- Answer: 54 written, 45 ran, 9 never ran
- Written: phase 1 12, phase 2 29, phase 3 13, checker-tests/
- Ran on each build: r2 12, r3 25, r4 33, r5 41, r6 45, results/b1.r6.tests.json
- Never ran: 9 phase 3 files written 4:45 PM ET in r6, checker-tests/p3
- Rule: only files older than the round run, autopilot.py:479-508
- Failure 1: p1/caps-per-field.sh, r2 and r3, became finding 1, results/b1.r3.tests.json
- Failure 2: p1/flagger-other-tells.sh, r2 and r3, became finding 2, results/b1.r3.tests.json
- Failure 3: p2/teacher-box-docx-and-rubric.sh, b3 in r3, dropped with b3, findings/b3.r3.json

<!-- part -->
# REPORT A - 7 of 15
## Checker tests (continued)
- Answer: 54 written, 45 ran, 9 never ran
- Failure 4: p2/word-files-match-pages.sh, b3 in r3, dropped with b3, findings/b3.r3.json
- Failures 3 and 4 said: "KeyError: 'meets'", findings/b3.r3.json
- After r4: 33 of 33 on all three builds, results/b3.r4.tests.json
- After r6: 45 of 45 on all three builds, results/b1.r6.tests.json
- Model calls in the tests: none, checker-tests/
- Protected folder: absent, the run folder holds no protected/
- In the kept build: the rubric shape of cc57060 came from tests 1 and 2
- Today: 54 of 54 pass on the kept build, rerun.json

<!-- part -->
# REPORT A - 8 of 15
## Reseed
- Answer: fired 3 times; round 3's seed left b3's fixes behind
- Rule: most checks passed, then fewest open findings, then lowest number, autopilot.py:1632-1665
- r3 seed: 82a5fdf, b1's r2 build, state.json
- r3 picked by: three-way tie, 11 of 11 checks, 10 of 12 tests, results/b1.r2.tests.json
- r4 seed: 3900bad, b1's r3 build, state.json
- r4 picked by: tie of b1 and b3 at 23 of 25 tests, lowest number, results/b3.r3.tests.json
- Left behind: b3's r3 fix of findings 1 and 2, findings/b3.r3.json
- b1's r3 build: findings 1 and 2 open, answered in ANSWERS.md, 3900bad

<!-- part -->
# REPORT A - 9 of 15
## Reseed (continued)
- Answer: fired 3 times; round 3's seed left b3's fixes behind
- Done again in r4: the rubric change, from b1's seed, cc57060
- Round 3: $9.97, no fix of a finding kept, 3900bad
- Kept from r3: points and due dates refused in fields, 3900bad
- r6 seed: 05be04b, b3's r5 build, state.json
- r6 picked by: b1, b2 failed c1; b3 18 of 18 with finding 3, results/b3.r5.json
- After r6: b1, b2, b3 each one commit after 05be04b, f39161f e5bc984 261d31b
- In the kept build: f39161f on 05be04b on cc57060 on 3900bad, state.json

<!-- part -->
# REPORT A - 10 of 15
## Judge and approaches
- Answer: 3 runs, builds converged after reseed
- Run 1: r1, b1 against b2, kept b1, judge/r1
- Ground 1: "b1 keeps the assignment shape and word limits in one file, so the pages and the AI prompt can reuse it without rework.", logs/j.r1.a1.log
- Run 2: r4, b1 b2 b3, kept b3, judge/r4
- Ground 2: "All three builds share nearly all their code, so the tests decided it.", logs/j.r4.a3.log
- Run 2 attempts: 3, two ended on the 5-hour limit, logs/j.r4.a2.log
- Run 3: r6, b1 against b3, kept b1, judge/r6
- Ground 3: "The two builds differ only in how they handle a critic finding that points at the wrong field.", JUDGE.md
- Not judged: b3 in r1 and b2 in r6, 2 notes each, findings/b3.r1.json, findings/b2.r6.json
- Judge cost: $1.01, 2% of $54.32

<!-- part -->
# REPORT A - 11 of 15
## Judge and approaches (continued)
- Answer: 3 runs, builds converged after reseed
- b1 approach: "Schema-driven: one JSON schema file drives the validator, the first-draft prompt and the renderer", approaches/b1.md
- b1 seen: run 1 kept it for the one schema file, logs/j.r1.a1.log
- b2 approach: "Template-first: one HTML template file per assignment type holds all fixed wording", approaches/b2.md
- b2 seen: "Kept b3's hand-written .docx writer instead of switching to the docx npm library (my approach)", ASSUMED.md
- b3 approach: "Test-first: write the node --test cases for each criterion of the phase before the code", approaches/b3.md
- b3 seen: run 2 kept it for its tests, logs/j.r4.a3.log
- r6 changes from one seed: 55, 42 and 52 added lines, f39161f e5bc984 261d31b
- Run 3 on them: "almost the same line for line", JUDGE.md
- In the kept build: the judge's picks b1, b3, b1, state.json

<!-- part -->
# REPORT A - 12 of 15
## Caps and merge
- Answer: no cap hit; merged after the report
- Session cap: $10, default $6, state.json, autopilot.py:716
- Round cap: 3 a phase; phase 2 used all 3, state.json
- Most expensive session: b2 in r3, $2.52, 645 s, logs/b2.r3.a1.log
- Cap hit: none, logs/
- Cap on the whole run: none exists, autopilot.py:716
- Whole run: $54.32, logs/
- Report written: 4:47 PM ET, state.json
- Merge: on main since 5:34 PM ET, state.json
- Merge commit: 69b395e over kept f39161f
- Branch auto/1207-0a35/kept: still exists, f39161f
- Not pushed: origin/main is b3's r6 commit, 261d31b

<!-- part -->
# REPORT A - 13 of 15
## Caps and merge (continued)
- Answer: no cap hit; merged after the report
- Menu 1: Project, 8:06 PM ET, director session log
- Menu 2: Phases, 8:08 PM ET, director session log
- Menu 3: Publish to, 8:08 PM ET, director session log
- Menu 4: Approaches, 8:09 PM ET, director session log
- Menu 5: Session cap, 8:09 PM ET, director session log
- Menu 6: Rounds, 8:09 PM ET, director session log
- Menu 7: Start, 8:24 PM ET, director session log
- Director session log: ~/.claude/projects/-home-jaxon-files-assistant-agent/ce0ed22f-848b-4b16-816e-9d0412581f1d.jsonl

<!-- part -->
# REPORT A - 14 of 15
## Re-run today
- Answer: findings 3 of 3 pass, tests 54 of 54, live runs 9 of 9
- Clone: branch auto/1207-0a35/kept at f39161f, a scratch folder, 2026-12-08
- Finding 1: pass, p1/caps-per-field.sh, rerun.json
- Finding 2: pass, p1/flagger-other-tells.sh, rerun.json
- Finding 3: pass, p3/critic-finding-is-never-dropped.sh, rerun.json
- Checker tests: 54 of 54 passed, 79 s, rerun.json
- Among them: the 9 that never ran in the run, 9 of 9 pass, rerun.json
- c13 Live run makes a valid grade 7 lab: passed 3 of 3, rerun.json
- c16 Live worksheet has no AI prose: passed 3 of 3, rerun.json
- c17 Live CER task has no AI prose: passed 3 of 3, rerun.json
- Live runs: 9, 10 s to 16 s each, rerun.json
- Runs with a rewrite round: 2 of 9, both c17, rerun.json
- Run as: each test once with bash, each live check's command 3 times, rerun.py
- Not re-run: a checker's reading of the c16 and c17 pages
- Files: plans/audit/1207-0a35/rerun.py, rerun.json

<!-- part -->
# REPORT A - 15 of 15
## What the report got wrong
- Answer: 7 items
- Item 1: "Working: 20 h 21 min" counts 19 h 11 min idle; no line for the limit or the 2 restarts, REPORT.md, state.json
- Item 2: "Judge: 3 runs" hides 2 failed attempts, REPORT.md, logs/j.r4.a2.log
- Item 3: "On main: no" and "Merge: waiting for your yes" predate the 5:34 PM ET merge, REPORT.md, state.json
- Item 4: no line says k1, k2 never checked b1, b2 in r5; "set aside b2: 18 of 18" is r6 only, REPORT.md, results/b2.r5.json
- Item 5: findings 1 and 2 count as "fixed"; fixtures and schema were changed to fit the tests, REPORT.md, cc57060
- Item 6: no line for the 9 checker tests that never ran, REPORT.md, checker-tests/p3
- Item 7: no line for b3's push to the public origin/main or origin/HEAD on b2's branch, ASSUMED.md, 261d31b
