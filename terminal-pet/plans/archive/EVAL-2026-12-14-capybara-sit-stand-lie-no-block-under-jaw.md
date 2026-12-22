# Eval — 2026-12-14 — Capybara sit/stand/lie in-betweens without the block under the jaw
Verdict: replan
phone path

**Answer:** The work goes back to the planner: you passed all three things you were shown, but you asked for the slow checks to be made fast or removed.

## Fix next
**Answer:** One thing comes first: the checks take far too long.

1. The capybara shape check ran for more than 15 minutes, and the full test run waits behind it, so nothing can ship until both finish.

## Criteria
**Answer:** Four of six criteria pass and two checks were still running; none failed.

- [x] You saw sitting-up steps 3 to 6 after the change, and you said the block under the head is gone: "Works". <!-- PASS Done 1 / R1-R2, R5 and the Ask; plans/phone/01-after-steps-p1.png 780x1688, plans/phone/01-after-steps-p2.png 780x734 -->
- [x] You saw the seated pose before and after, with no fill under the jaw as you chose, and said it is fine: "Works". <!-- PASS Done 2 / R3, R5; plans/phone/02-seated.png 780x1688. git diff 22cbcf5 -- src/capybara_frames.rs: 28 in-between template hunks plus SEATED (owner's choice "A: no fill", commit 90782e6); only AGENTS.md, scripts/capy_parts.py and src/capybara_frames.rs changed -->
- [x] The sit-up, get-up and lie-down recordings were made two minutes after the last code change. <!-- PASS Done 3 / R6; PNGs 2026-12-13 11:20:06-13 PM ET, last src commit 90782e6 11:18:00 PM ET -->
- [x] You saw the new sit-up and get-up recordings and said nothing passes through itself: "Works". <!-- PASS carried criterion; plans/phone/03-recordings.png 780x1688 -->
- [ ] The shape check was still running when this was written. <!-- BLOCKED R4; plans/r8/venv/bin/python -I scripts/capy_parts.py measure (output plans/ev-r14-measure.log) -->
- [ ] The full test run was still running when this was written. <!-- BLOCKED Constraints; scripts/check.sh (output plans/ev-r14-check.log, summary plans/ev-r14-checks.out) -->

## User said
**Answer:** You said four things beyond your three answers.

- You answered "Works" to all three questions.
- About the result, you said "Ship it". The evaluator does not push or install, so that is left for you or the next agent.
- About shipping, you said "Run cargo install and push once the checks pass". The evaluator cannot install or push, so this is left for you to run.
- About the checks, you said "The test runs take way too long. It should be fast or removed", and when asked which, "Both": the capybara shape check and the full test suite.
- About seeing it move, you said "I also want to see the new capybara live". This eval ran on your phone, so nothing was opened on the desktop; the next desktop eval should show it live.
