# Eval — 2026-12-07 — The hands-off workflow ends with the app shown working, a report that reads cold on a phone
Verdict: rerun worker
phone path

## Fix next
- Phone pictures of REPORT.md: each screen's blue banner sits mid-screen, under a markdown heading and bullets that repeat the same title and lines (see plans/phone/r65/01-report-p1.png: "1 of 9: The app" + bullets, then the banner and the same lines again).
- Every title appears twice ("2 of 9: Grade 6 practice handout" heading, then "Grade 6 practice handout" in the picture); same for every screen.

## Criteria
- [ ] Done 1 / Ask (read cold on phone) — FAIL — plans/phone/r65/01-report-p1..p9.png (780x1482, 780x1652, 780x1684, 780x1576, 780x1648, 780x588, 780x1680, 780x1678, 780x766); user: "There is a blue banner in the middle instead of the top; there are two titles in general. Send back to the worker; this isn’t right"
- [x] Done 1 / R1–R6, R11 (greps) — PASS — quoted idea, `Start: sh tools/package.sh`, 13 named Pass lines, `Open notes: none`; "not recorded" only on 4 `Input:` lines; "Check 1" 0; real project `git status` empty.
- [ ] Done 2 / R7, R8 — PASS on sizes, look not judged — report/01..09.png all 780 wide, heights 738–1584 (≤1688); user sent it back before the output-screen question (plans/phone/r65/02-screen2.png 780x1584 not shown).
- [ ] Done 2 / R9, R10 — FAIL — same pictures as Done 1; user: two titles, banner in the middle. No broken images.
- [x] R4 — PASS — bats "a run whose criterion has no short is not reported..." ok.
- [x] R5, R6 — PASS — bats "a finding with a title is listed by its title..." ok; checker.md lines 27, 32 carry `finding:/note: <title> | <detail>`.
- [ ] Done 3–5 / R12–R16, R19 — BLOCKED — not run (EVAL_NOTES: no long suites); `test/run --only autopilot` decides it.
- [x] R17, R18, R20 — PASS — 0 model/effort lines changed since cabccb8; agent-style.md 19 rules; proof folder: 1 commit, baseline.json, START.md.

## Amended
- Banner at the top of each screen in the REPORT.md phone pictures; each title and line once (replaces R9's heading + bullets + picture).

## User said
"There is a blue banner in the middle instead of the top; there are two titles in general. Send back to the worker; this isn’t right"
