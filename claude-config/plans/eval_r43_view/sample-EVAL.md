# Eval — 2026-12-09 — Autopilot builders get different directions at each phase start, and REPORT A's style becomes the base report style
Verdict: rerun worker
phone path

**Answer:** The work goes back to the worker, because 2 of 9 criteria failed.

## Fix next
**Answer:** Two things must be fixed first, and the first is that EVAL.md does not use the report's screens.

1. The evaluator writes EVAL.md as plain lists, while you asked for phone screens that each open with an Answer, like the run report. <!-- R12-R13; agents/evaluator.md line 198 -->
2. The worker says the fault check caught 10 of 10 faults at 9:28 AM, but no output of that run was saved. <!-- plans/tmp/faults.txt holds 9 of 9 from 12:45 AM ET -->

## Criteria
**Answer:** 7 of 9 criteria pass; the EVAL.md format and the test run fail.

- [x] Each builder got a direction before every phase, and its direction was in its prompt, as 9 of 9 tests showed. <!-- PASS R1-R4; test/machine/autopilot-directions.bats -->
- [x] Equal directions, and directions that differ only in the builders' names, ended the run as "stopped: directions". <!-- PASS R3; tests 2 to 5 -->
- [x] Restarts worked as before, and the saved fault run caught both restart faults. <!-- PASS R5; plans/tmp/faults.txt 12:45 AM ET -->
- [x] The real run's report has a "Directions tried" screen for each phase, and you said "This seems pretty good." <!-- PASS R7; plans/phone/01-real-report-p4.png 780x1320, p7 780x1418 -->
- [x] Every one of the 13 screens opens with its Answer, and no screen shows an id. <!-- PASS R8-R11; plain-report.py exit 0 -->
- [ ] You asked "has that been baked in to the default?", and only the questions use the report format. <!-- FAIL R12-R13; plans/phone/02-evalmd-format.png 780x1182 -->
- [x] The direction-setter runs at medium effort with numbered steps, and its 12 tests passed. <!-- PASS R14; test/quick/agent-prompts.bats -->
- [x] In the real run all 16 sessions ended in success, at a cost of $4.32, and the first versions clearly differ. <!-- PASS Amendment 2026-12-09; run 1209-be6e -->
- [ ] The test run was not run here, because the eval notes say not to run long suites during an eval. <!-- BLOCKED; test/run -->

## Amended
**Answer:** One amendment was added to the plan.

- EVAL.md is written as phone screens in the report's style, and on the phone path the evaluator shows them as pictures.

## User said
**Answer:** You said three things during the eval.

- About the real run's report, you said "This seems pretty good. Review the logs—does everything seem right?"
- About the EVAL.md layout, you said "I wanted the evaluator to use this new report format that we’ve been working on here—has that been baked in to the default?"
- When asked which output should follow the format, you said "EVAL.md as phone screens".
