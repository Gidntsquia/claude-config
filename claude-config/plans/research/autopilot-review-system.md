# The autopilot system as rebuilt (researcher, 2026-12-08, 5:45 PM ET)

AP = `skills/autopilot/scripts/autopilot.py`. Agent files are in `agents/`. "Was" values are from the audit of 2026-12-07
(`plans/research/autopilot-audit.md`, `plans/audit/1207-aa23/AUDIT.md`).

## Design choices today

1. Builders: 1 to 5, set by the number of approach lines (AP:1451; director.md:98-99).
2. Isolation: one worktree and branch per builder (AP:331-335; orchestrator.md:27).
3. Builder prompt: differs by approach, phase section and the "begin with number k" line (AP:769-783, AP:1655-1658).
4. Criteria: each has a phase, frozen by hash, gallery included (AP:298-323; director.md:43-57).
5. Checker: commands run first, a failed command fails the build with no session; the checker runs on fable
   (AP:844-847; checker.md:4).
6. Stop rule: removed; checks start when every builder is done or dropped (AP:1294; orchestrator.md:40-42).
7. Reseed: with no clean build every branch goes to the best build (checks passed, then fewest open findings), findings
   numbered (AP:1632-1665, AP:1698-1710).
8. Rounds: capped per phase, default 3 (AP:21-22, AP:1627-1630).
9. Judge: runs on 2 or more clean builds with diff, stat, checks and approach; a single clean build is kept without it
   (AP:926-952, AP:1580-1584; judge.md:11-24).
10. Merge: only after the report, through the evaluator's question; failing checks on main undo it (AP:1596-1597,
    AP:955-988; evaluator.md:167-170).
11. No clean build: another round until the cap, then the run ends `capped` (AP:1627).
12. Models: director fable/low, orchestrator sonnet/medium, builder opus, checker fable, judge opus (frontmatter 4-5).
13. Headless flags unchanged (AP:63).
14. Caps: `--max-budget-usd` per session, default $6, unless `AUTOPILOT_CLAUDE_FLAGS` carries its own; no cap on the
    whole run (AP:716).
15. Report and gallery: gallery from the kept branch (AP:1023-1033).

Added by the rebuild:

16. Phases: every builder reset to the kept build each phase (AP:1683-1689).
17. Findings send-back: notes count as findings (AP:830-886; checker.md:45-58).
18. Checker tests: run on later builds only (AP:479-507, AP:827).
19. Protected folder copied over checkouts (AP:462-468, AP:824, AP:1721).
20. Approaches (director.md:94-100; AP:1455-1457).
21. `init --from` (AP:1348-1378).
22. `report --against` (AP:2126, AP:2166-2169).

## Steps the last audit said cannot do their job

- Judge rarely runs: repaired (AP:1294, AP:1580).
- Builders do not differ: partly repaired; approach lines differ (AP:772), but every phase and round resets all branches
  to one commit (AP:1650, AP:1685).
- Stop fires late: the stop is removed; every build runs to the end (AP:1294).
- Checker re-runs the builder's criteria: partly repaired by checker tests and protected files (AP:827, AP:824); the pass
  still rests on the same checks plus one model read (AP:844-861).
- No end: repaired (AP:1627).
- Reseed loses diversity: still so (AP:1650).

## Agent-style rules

- R2: met in all five (director.md:18-36, orchestrator.md:20-23 and 66-71, builder.md:16-26, checker.md:17-24,
  judge.md:18-24); `test/quick/autopilot.bats:43` checks it.
- R3: met in the five (builder.md:21 is now true, AP:1658).
- R6: orchestrator.md:3 and judge.md:3 met; director.md:3, builder.md:3 and checker.md:3 are two joined verbs, borderline.
- R8: met; the finding format is only in checker.md:41-47 (AP:851-860; `test/quick/autopilot.bats:63`).
- R17: met in checker.md:14-15 and judge.md:15-16; judge.md:30-32 ranks on "a maintainer could read" and "smaller
  change", which leans toward taste.

## Agent file against script

- a. checker.md:66 "No builder is shown these files": the next round's builder prompt carries the failing test's
  behaviour and output tail (AP:837-838, AP:1641-1645), and the files sit readable in the run folder.
- b. checker.md:66 "runs them on every later build": tests written in the last phase never run, and a test never runs on
  the build whose checker wrote it (AP:485, AP:827).
- c. builder.md:12-13 says a checker runs the checks; the script runs them and starts a checker only when all pass
  (AP:826, AP:844).
- d. director.md:55-57 says protected files are copied over "every clean checkout"; the gallery checkout does not get
  them (AP:1032).
- e. orchestrator.md:29 "silent for 15 minutes" matches AP:583, but a builder inside one long self-check writes no log
  and a single check may run 1800 s (AP:54), so a working builder can be called stalled.
- f. orchestrator.md:46 "restarted twice → drop" is the model's call; the script counts restarts (AP:625) and never acts
  on the count.
- g. evaluator.md:167-168 makes the merge the user's; the script only checks `reported` (AP:1596), so any session can
  merge after the report.

## The last audit's 10 changes (facts only, not a screen)

1 judge all: built. 2 builders differ: built. 3 person approves the merge: built as a gate after the report, main not
protected. 4 freeze check files: partly (protected/ neither hashed nor frozen, AP:462, AP:316-323). 5 caps: built.
6 report says what it leaves out: partly (AP:2139, AP:1164-1175). 7 notes get an owner: built. 8 each check once per
build: not built (AP:1722, AP:826, AP:978). 9 finding format matches: built. 10 rate check strength: not built (AP:1407).

## The seven key areas

1 choosing between builds: addressed. 2 checking: mostly (no planted defect proves the checker on each run).
3 improving across rounds: partly (all branches still go to one commit, AP:1650). 4 sign-off and limits: addressed (no
total cap, no `--bare`). 5 report: partly (live checks' and gallery runs' model calls uncounted, AP:2139). 6 proof:
partly (7 fault patches, "Not exercised" line AP:2042-2049, no real-model test). 7 agent files: addressed.

## Tests

5 quick (`test/quick/autopilot.bats`), 50 machine (findings 6, phases 7, recover 4, report 15, run 17, autopilot.bats 1).
Stand-in tests show fire: phase seed, no stop, merge wait, caps, approaches in the prompt, init --from, --against,
send-back, checker tests, protected, reseed choice, judge, restart and resume. Fault patches (7): caps, checker-tests,
findings-send-back, judge, merge-wait, phase-seed, reseed-choice. No test uses a real model.

## Repo research against the system

Round cap: followed. Cost cap: per session only. Checks the builder cannot edit: partly. Diversity loss: partly.
Separate judge sees diffs and check output: followed. Weak checks rated: not followed. Chance-dependent checks:
unchanged, 2 of 3 (AP:424). Idle schedule: addressed. Today: 3 followed, 3 partly, 2 not (was 7 not followed,
1 addressed). Also: `unattended-trial.md:39` warns the usage guard allows at most 2 parallel headless runs, while
`launch all` and `check all` start n at once (orchestrator.md:28, :30).

## Report times

Asking = started − created. Waiting = launched − started, plus usage-limit waits from `jobs/limit.log`. Working =
finished − launched − waits. Wall = finished − created. Hours with nothing running (orchestrator dead, machine asleep)
count as working (AP:1178-1203).

## Restart

Jobs are detached (AP:635), so a killed orchestrator leaves them running; a relaunched one rebuilds from the job files
(AP:1253-1321). `--restart` starts a new session in the same worktree, keeping commits and uncommitted files
(AP:612-639, AP:783). Lost: the session's context; a checker or judge reruns from scratch (AP:867). After sleep, a live
job quiet for 15 minutes is called stalled and killed on restart (AP:599, AP:623).

## Steps that can pass without doing their job

1. Merge gate checks only `reported` (AP:1596): the orchestrator can merge with no yes.
2. Checker tests: nothing makes a checker write any; a new test never judges its own build; last-phase tests never run
   (AP:485, AP:827).
3. Protected files protect only what the director puts there and are unhashed (AP:316-323).
4. "Caps" always shows as fired, because every session writes a .cap file (AP:718, AP:2048); "merge wait" fires whenever
   a build is kept (AP:2047).
5. The judge can be restarted without limit at $6 a session (AP:946-948).
6. A round where every build was dropped still uses up a round (AP:1653).
7. A working builder in a long check can be killed as stalled (AP:583 against AP:54).

## Parts with no fault patch

Protected copy (AP:462/824), approaches reaching the prompt (AP:772), the cost-cap drop (AP:785-787), checker verdict
parsing and the fail on a missing verdict (AP:862-868), carried fixed/left/open matching (AP:873-878), the merge undo
(AP:980-988), init --from (AP:1348), report --against (AP:2126), the restart path (AP:612). No test drives a gamed build
past a real checker.

## Inefficiencies built into the design

1. Each build's checks run in self-check (AP:1722), again in the clean checkout (AP:826), again on main after the merge
   (AP:978); model checks up to 3 times (AP:424).
2. Phase n reruns all checks of phases 1..n on every build (AP:821).
3. Each phase runs n full builder sessions and one is kept (AP:1685).
4. A reseed round has n builders fix the same findings from one commit (AP:1650-1658).
5. A checker session runs on every build whose commands pass, even ones the judge then sets aside (AP:844-861).
6. The gallery reruns outputs in its own checkout (AP:1032).
