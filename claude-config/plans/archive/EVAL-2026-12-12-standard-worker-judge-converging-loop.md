# Eval — 2026-12-12 — A standard worker/judge converging loop
Verdict: replan
phone path

**Answer:** The plan goes back to the planner, because the Slowpoke run was never made and you called that a fail.

## Fix next
**Answer:** Two things need fixing, first the missing Slowpoke run.

1. No Slowpoke run exists in the terminal-pet project, so nothing shows the loop working on a real task.
2. The round page you saw showed text stand-ins, and you did not see the heron picture you expected.

## Criteria
**Answer:** Nine criteria pass, and the Slowpoke run fails.

- [x] Each loop command prints one line and the results table gains a row per candidate. <!-- PASS Done 1 / R1-R3; test/run --only judge-loop: PASS 30 tests, plans/eval_r66_jl.log -->
- [x] The score equals the confirmed faults and each judge runs with the set flags. <!-- PASS Done 1 / R4-R5; same run -->
- [x] Number mode starts no judge and follows the metric and its direction. <!-- PASS Done 1 / R6; same run -->
- [x] A better candidate with a passing guard is kept, and any other is reset. <!-- PASS Done 1 / R7; same run -->
- [x] The time limit stops the loop, and a pass that fails its second judging is not reported. <!-- PASS Done 1 / R8-R9; same run -->
- [x] The skill is hidden, the script refuses a plan without the loop section, and the worker prompt names it. <!-- PASS Done 2 / R10-R12; plans/eval_r66_static.log: disable-model-invocation: true; check, baseline, status, page each exit 2 with the refused line; worker.md line 52 -->
- [x] The planner prompt holds the rule, the time limit question and the section's lines. <!-- PASS Done 3 / R13-R15; planner.md lines 222-227; full test/run not run per EVAL_NOTES.md, worker reports PASS 31 in a clean worktree -->
- [x] The check names a judge that passed a wrong example and fails, and each row carries the prompt hashes. <!-- PASS Done 1 / R16-R17; same run -->
- [x] The round page shows both rounds, their faults, kept and discarded candidates and the cost. <!-- PASS Done 4 / R18; plans/phone/01-r66-loop-page-p1..p5.png 780x1614, 780x1676, 780x1688, 780x1622, 780x880 -->
- [ ] You were shown the round page and said "Slowpoke wasn't made, so this is a fail." <!-- FAIL Done 4 (user); plans/phone/02-r66-slowpoke.png 780x240 shows terminal-pet has no plans/loop and no Judged loop section; not asked separately, the answer above settled it -->

## User said
**Answer:** You said one thing, about the Slowpoke run and the heron picture.

- About the round page, you said "Slowpoke wasn’t made, so this is a fail. I also don’t see the heron picture we ended up making".
