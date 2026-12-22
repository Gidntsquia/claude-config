# The pass the judges drew once

> it seems now to be in a loop and not actually be improving the capybara with each step … the sitting animation is still weirdly contorted. My main focus is getting the worker/judge loop to figure this out themselves and fix it without my input
~ the owner, quoted in plans/PLAN.md, planner session, December 2026

Sitting means seated, situp and getup.

The kept score went {k_base}, {k_r1}, {k_r5}, {k_r9}, {k_r10} and {k_pass} confirmed majors, from the baseline at [[2:16 PM ET]] on [[11 December]] to the PASS at [[1:38 AM ET]] the next morning. A candidate is kept only when it scores below the kept best, so that line can only fall. The loop kept {kept_n} and discarded {disc_n} of its {cand_n}. Each of those scores is one draw of three judges, and results.tsv has a single row for the baseline and a single row for the passing set. Round 10's three candidates, which differ only in the seated forelegs, scored {r10_c1}, {k_r10} and {r10_c3}, a range of {r10_range}. The largest kept step, {step_max}, is {step_share} of that range, so I cannot tell a better capybara from a lucky draw at any single step. The whole fall of {gap} is larger than round 10's range, but it rests on one draw a side, and that makes it unproven.

The zero came from the second pass, which confirmed none of the {raw_pass} majors the judges claimed on the passing set. They claimed {raw_r10} on round 10's kept set, whose frames the passing set keeps under a golden tan coat. REPORT.md opens by saying no judged set passed, while JUDGE_LOG.md ends on the PASS line for [[ad8895e]] and that set's result.json says PASS, and I go with the two files that record the verdict. The PASS came {hours_used} after the baseline, past your {hours_limit}, and only because you lifted the launch cap after the usage guard stopped the run before round [[8]].

The sitting animations had {sit_base} confirmed major on the baseline and {sit_pass} on the passing set, one draw each. Between them the count rose before it fell. Round 5's kept set drew {sit_r5} there, and round 10's kept set drew {sit_r10} on the same sitting shapes the passing set shows in its new coat. A count that starts at {sit_base} leaves almost no room for a fix to show, and whether {sit_pass} sits below it for any reason but the draw is unproven.

## Collect

- Judge the baseline ([[64aee25]]) and the passing set ([[ad8895e]]) two more times each, so each side has three draws, with the same prompt ([[354f39e2fd638096]]) and filter ([[28432d29e0884b27]]) so the new scores compare with the old.
- Use `scripts/capy_panel.py`, the pipeline that wrote `baseline.out` and every round's `judge.out`. JUDGE_LOG.md names only its calibration mode (`scripts/capy_panel.sh --calibrate`), and no file here names the flag that judges a given commit again.
- Each judged set took {launches} and about {cost}, so the four new draws fit in one day under the usage guard's cap of {cap}.
- Read seated, situp and getup from `majors_per_animation` in each new row. If the sitting gap stays at one major, three draws a side will not separate it.
- For the steps as well, judge the four kept sets between ([[1925c64]], [[52cc698]], [[1343c9a]], [[cfc7eca]]) two more times each. With no step larger than {step_max} against a range of {r10_range} between draws, three draws each will show the trend but settle no single step.

rule: n_below_two
