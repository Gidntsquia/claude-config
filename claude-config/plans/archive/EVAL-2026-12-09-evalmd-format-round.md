# Eval — 2026-12-09 — Autopilot builders get different directions at each phase start, and REPORT A's style becomes the base report style
Verdict: rerun worker
phone path

## Fix next
1. The evaluator does not use the report format for EVAL.md. The user wants EVAL.md written as phone screens, each opening with an Answer sentence, like the run report (see Amended). Today `agents/evaluator.md` applies `docs/report-style.md` only to the first sentence of each question (line 198).
2. The worker says the fault check caught 10 of 10 at 9:28 AM ET, but no output of that run was saved. `plans/tmp/faults.txt` holds 9 of 9 from 12:45 AM ET, which is before the last five commits.

## Criteria
- [x] Each builder gets a direction before every phase, and the direction is in its prompt — PASS — test/machine/autopilot-directions.bats passed 9 of 9 tests here (R1–R4)
- [x] Equal directions, or directions that differ only by builder name, end the run "stopped: directions" — PASS — the same file, tests 2 to 5 passed (R3)
- [x] Restarts work as before — PASS — the only saved fault run (plans/tmp/faults.txt, 12:45 AM ET) caught phase-seed and reseed-choice among 9 of 9. It was not run again (R5)
- [x] The report has a "Directions tried" screen for each phase — PASS — checked on the real run's report, not the fixture run's: screens 4 to 6 cover phase 1 and 7 to 9 cover phase 2. plans/phone/01-real-report-p1.png to p13.png, all 780 px wide (p4 780x1320, p7 780x1418). User: "This seems pretty good. Review the logs—does everything seem right?" (R7)
- [x] Every screen opens with Answer: and shows no ids — PASS — all 13 screen comments in the real REPORT.md hold an Answer line. The id grep outside comments found nothing, and plain-report.py exited 0 (R8–R11)
- [ ] The evaluator's questions and EVAL.md follow the report format — FAIL — plans/phone/02-evalmd-format.png 780x1182. User: "I wanted the evaluator to use this new report format that we’ve been working on here—has that been baked in to the default?" Only the questions use it (R12–R13)
- [x] direction-setter.md has effort: medium and numbered steps — PASS — test/quick/agent-prompts.bats passed 12 of 12 (R14)
- [x] A real run gives builders directions and first versions that clearly differ — PASS — in run 1209-be6e, the 16 sessions (2 direction-setters, 6 builders, 6 checkers and 2 judges) were real and all ended in success, at a cost of $4.32. User: "This seems pretty good" (Amendment 2026-12-09)
- [ ] test/run ends PASS — not run, because plans/EVAL_NOTES.md says not to run test/run during an eval. The worker reports PASS 31 tests

## Amended
- EVAL.md is written as phone screens in the report format, and on the phone path the evaluator shows them as pictures (user).

## User said
- About the real run's report: "This seems pretty good. Review the logs—does everything seem right?"
- About the EVAL.md layout: "I wanted the evaluator to use this new report format that we’ve been working on here—has that been baked in to the default?"
- When asked which evaluator output should follow the format: "EVAL.md as phone screens"
