# Eval — 2026-12-14 — Trial patch that builds the user's judgements into the judged loop
Verdict: replan
phone path

**Answer:** The work goes back to the planner, because you said the new planner rules do not follow the agent definition guidelines.

## Fix next
**Answer:** One thing must be fixed first: the planner rules for your judgements are not written the way agent definitions should be.

1. You read the three new planner rules on the pilot, the carried verdict and the labelled references, and said they ignore the agent definition guidelines. <!-- patched agents/planner.md lines 226-228 -->

## Criteria
**Answer:** All six checks a command decides pass; you judged the request itself as not done.

- [ ] You saw the three new planner rules in the patched copy and were asked whether they do what you wanted; you said "This doesn’t seem to be written with all the agent definition guidlines listened to. Send back to the planner". <!-- FAIL Ask; plans/phone/01-planner-rules.png 780x1442 -->
- [x] The new tests show that a passed rejected example makes the check report it missed, and that the judges see your words. <!-- PASS Done 3 / R1-R4; plans/eval_r68_checks.log: bats test/quick/judge-loop-person.bats in a git-archive copy of 4369d7c with the patch applied, 9 of 9 ok, tests 1, 2, 4, 5 -->
- [x] The tests show that editing a rejected line after the check makes the next round refuse, and that a missing file is reported. <!-- PASS Done 3 / R5-R6; tests 3 and 6 ok -->
- [x] The patched planner holds the pilot rule and the carried-verdict rule. <!-- PASS Done 4 / R7-R10; grep plans/pilot: lines 226, 227 -->
- [x] The patched planner holds the three answer labels and both line forms. <!-- PASS Done 4 / R11-R12; line 228 -->
- [x] The worker's notes quote both passing test results from the scratch copy. <!-- PASS Done 2 / R13; WORKER_NOTES.md: PASS 40 tests, PASS 73 tests; long suites not rerun per EVAL_NOTES.md -->
- [x] The patch applies cleanly here, nothing outside the plans folder changed, and no scratch copy is left behind. <!-- PASS Done 1 / R14-R16; git apply --check exit 0; git status shows only the 5 files modified before; git worktree list shows only this clone; base is 4369d7c, not eca8478, after the user's own commit request -->

## User said
**Answer:** You said one thing during the eval.

- About the new planner rules, you said "This doesn’t seem to be written with all the agent definition guidlines listened to. Send back to the planner".
