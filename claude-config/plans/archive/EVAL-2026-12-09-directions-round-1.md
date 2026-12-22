# Eval — 2026-12-09 — Autopilot builders get different directions at each phase start, and REPORT A's style becomes the base report style
**Answer:** The direction step and the new report work in tests with stand-in sessions, but no real run has shown builders going different ways, and the user did not want the change to the EVAL.md layout.
Verdict: rerun worker
phone path

## Fix next
1. No real direction-setter or builder session has ever run: the directions on the report's "Directions tried" screens come from a stand-in ("Build phase 1 the Plain way, as builder number 1"), so builders ending up different is unproven (see Amended).
2. The check that directions differ compares only the text, so "the Plain way" and "the Tabled way" pass as different.
3. The user said "I didn't ask for this" about the new `**Answer:**` line in the evaluator's EVAL.md layout (agents/evaluator.md line 230).

## Criteria
- [x] A direction is written per builder before each phase and lands in that builder's prompt — PASS — test/machine/autopilot-directions.bats ran here, 7 of 7 ok (R1–R4)
- [x] Two equal sets of directions end the run "stopped: directions" — PASS — same file, tests 2 and 3 ok (R3)
- [x] Restarts work as before — PASS — the phase and restart tests pass with their steps unchanged, but their assertions were edited because directions replace approach lines. Fault patches caught 9 of 9, phase-seed and reseed-choice among them; that figure is from the worker's plans/tmp/faults.txt and was not rerun (R5)
- [x] The report has a "Directions tried" screen per phase — PASS — plans/phone/01-report-p3.png 780x1366 and 01-report-p4.png 780x1194; user: "The report is good. Audit this critically; did it work?" (R7)
- [x] Every screen opens with Answer: and shows no ids — PASS — all 8 pictures (01-report-p1..p8, 780 wide) open with Answer:; the grep for b/k/c ids outside comments found nothing (R8–R11)
- [ ] The evaluator's questions and EVAL.md open with a plain sentence — FAIL — plans/phone/02-evalmd.png 780x1312; user: "I didn’t ask for this" (R12–R13)
- [x] direction-setter.md has effort: medium and numbered steps — PASS — test/quick/agent-prompts.bats 12 of 12 ok (R14)
- [ ] test/run ends PASS — not run: plans/EVAL_NOTES.md says not to run test/run during an eval; the worker reports PASS 31 tests

## Amended
- A real run must show builder directions and first-round versions that clearly differ (user).

## User said
- "The report is good. Audit this critically; did it work?"
- Add a real run as a must-pass: "Yes, require it"
- About the EVAL.md Answer line: "I didn’t ask for this"
