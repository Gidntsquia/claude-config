# Research: audit of the autopilot system (2026-12-07, about 3 PM ET)

Written by the planner from three researcher replies. Paths are relative to the claude-config clone unless absolute.
`autopilot.py` is `skills/autopilot/scripts/autopilot.py`. Line numbers as read on 2026-12-07.

## Design choices

1. Builders: 1 to 5, default 3; the director asks with "3 (Recommended)" (`agents/director.md:36`; `autopilot.py:1141`).
2. Isolation: one git worktree and branch `auto/<run-id>/b<k>` per builder under `$AUTOPILOT_HOME` (`autopilot.py:6-7`; `agents/orchestrator.md:26`).
3. Builder prompt: run id, k of n, round, the directive, the criteria, the self-check/finish/assume commands; identical for every builder apart from k and the branch (`autopilot.py:643-648`). From round 2 its findings file is appended (`:650-652`).
4. Criteria: written by the director with the user before the start, each a runnable check or a screen (`director.md:23-32`); the hash of `criteria.json` is frozen at start (`autopilot.py:251-256`, `:1215`).
5. Checker: starts only when every command passed; a failed command fails the build with no model session (`autopilot.py:668-671`). Reads the diff, runs the start command, edits nothing (`agents/checker.md:16-25`).
6. Stop rule: the first build that passes its commands and its checker ends the unfinished builds (`autopilot.py:1076-1078`; `orchestrator.md:30`).
7. Reseed: only when no build passed; every branch is reset to the build with the most criteria passed, builder k gets finding k first (`autopilot.py:1360-1385`; `orchestrator.md:33`).
8. Rounds: no limit (`autopilot.py:11`; `orchestrator.md:53`).
9. Judge: only when 2 or more builds have passed when the round settles; pairwise, winner against the next (`autopilot.py:1080-1088`, `:732-754`; `agents/judge.md:18-21`). A single passer is kept without a judge (`:727-728`, `:1327`).
10. Merge: `git merge --no-ff` of the kept sha into main, then every check runs on main; a failure undoes the merge and starts another round (`autopilot.py:771`, `:790`; `orchestrator.md:32`).
11. No build passes: another round, with no end (`autopilot.py:1082`).
12. Models: director fable/low, orchestrator sonnet/medium, builder, checker, judge opus/medium (frontmatter lines 4-5).
13. Headless permissions: `--permission-mode auto --permission-prompts none` (`autopilot.py:50`).
14. Caps: none by default; only what `AUTOPILOT_CLAUDE_FLAGS` adds (`autopilot.py:14`, `:601`). One check command times out after 1800 s (`:43`).
15. Report and gallery: 1-4 gallery items named by the director (`director.md:33-35`), captured on main; report screens: the app, the outputs, the checks, open notes, the run.

## Agent files

| Agent | model / effort | tools | lines / words |
|---|---|---|---|
| director | fable / low | Read, Glob, Grep, Bash, Write, Edit, WebSearch, WebFetch, AskUserQuestion, ToolSearch, mcp__run-agent__* | 65 / 914 |
| orchestrator | sonnet / medium | Read, Glob, Grep, Bash, Write, Edit, ToolSearch, mcp__run-agent__* | 72 / 865 |
| builder | opus / medium | Read, Write, Edit, NotebookEdit, Glob, Grep, Bash, WebFetch, WebSearch, TodoWrite | 35 / 468 |
| checker | opus / medium | Read, Glob, Grep, Bash | 36 / 481 |
| judge | opus / medium | Read, Glob, Grep, Bash | 25 / 276 |

## Agent-style rules broken

- R2 (one sentence per step): `director.md:23-29`, `:47-49`, `:54-57`; `builder.md:14-16`, `:17-18`, `:21-23`; `checker.md:26-29`, `:32-33`; `orchestrator.md:45-51`.
- R3 (colleague test): `builder.md:16` says "begin with the finding the prompt names for you"; the prompt only pastes a findings file (`autopilot.py:650-652`).
- R6 (description in one clause): `director.md:3`, `builder.md:3`, `checker.md:3`, `judge.md:3`; `orchestrator.md:3` borderline.
- R8 (one place per rule): the checker's output format is in `checker.md:26-32` and, worded differently, in `autopilot.py:679`.
- R9: whether `model: fable` is a documented alias was not looked up.
- The other rules: none broken.

## Agent file against script

- Finding format: `checker.md:26-27` says `finding: <title> | <detail>`; the script prompt says `finding: <one sentence the user can read>` (`autopilot.py:679`). The report counts untitled ones as "Untitled notes".
- What the checker is given: `checker.md:10` says "the criteria"; the script gives the results summary (`autopilot.py:674-675`).
- `judge.md:10` says "Several builds ... passed", which happens only when two pass before the stop.
- Round and cost limits: both say none.

## Repo research against the system

- No round cap, though "Guards seen: ... fixed round caps" (`plans/research/hands-off-systems.md:35`).
- No cost or turn cap by default, though runaway spend of $437 and $6,000 is recorded; "The user chose no cap for now" (`plans/research/autonomous-workflow.md:47`).
- "checks the builder cannot edit" (`hands-off-systems.md:35`): only `criteria.json` is frozen; the tests and scripts the checks call can be edited in the worktree.
- "Diversity loss when every child starts from one parent (DGM)" (`hands-off-systems.md:32`): reseed puts every branch on one commit and directives are identical.
- "a separate judge sees diffs plus check output" (`autonomous-workflow.md:34-41`): stop-at-first-pass means the judge rarely runs.
- Weak checks (`plans/research/mcps-run-review.md:57-59`): nothing rates check strength.
- Chance-dependent checks (`mcps-run-review.md:38`): model checks pass on 2 of 3 runs (`autopilot.py:358`).
- Addressed: the 2 h idle of run 1206-ebd5; `director.md:58-59` now schedules with no `at`.

## Tests

Every autopilot test uses the stand-in claude; none runs a real model. Covered: init, permissions, validate, try, frozen criteria, worktrees, headless flags, finish, checker verdict, model check 2 of 3, stop-others, judge with 2 passers, single passer, findings round, reseed, merge undo, stall/kill/restart, usage-limit wait, gallery, evaluator handoff, report screens, assume (`test/machine/autopilot-run.bats`, `autopilot-recover.bats`, `autopilot-report.bats`, `test/quick/autopilot.bats`). No test: the director's menu flow, `drop`, `cleanup`, a checker catching a gamed build, the judge's choice. `test/faults/` has no autopilot patch.

## Steps that cannot do what they are for

- The judge almost never runs: stop-others fires on the first passer (`autopilot.py:1076-1078`).
- The 3 builders do not differ: same prompt (`autopilot.py:643-648`); extra builders buy speed and luck at about 3x the tokens.
- The stop rule fires late: builders run until each finishes; the stop is evaluated only after a passer's checker ends.
- The checker re-runs the builder's own criteria; with weak criteria a pass rests on one model read.
- No end: an impossible criterion loops forever.
- Reseed loses diversity.

## Script or model

- Scripted: status, worktrees, launch, check commands, stop-others, one-passer keep, merge and undo, reseed, gallery, report, cleanup.
- Left to a model that a script could do: the orchestrator's loop of `status`/`wait` and its count-based decisions (`orchestrator.md:20-22`, `:45-48`); checking that report screens exist (`:64`); whether a diff edited test files.
- Left to nobody: rating the strength of each check.

## Proposed changes (researcher's ranking)

1. Make builders differ: an approach or constraint per builder (`autopilot.py:643`; `director.md` steps 6-7).
2. Make the judge count: wait for all builds and judge, or default to 1 builder (`autopilot.py:1076-1088`; `orchestrator.md:30-31`).
3. A round cap and a default cost or turn cap (`autopilot.py:11`, `:50`; `orchestrator.md:53`).
4. Freeze the files the checks call, and add a fault patch that games a check (`autopilot.py:251-256`; `test/faults/autopilot/`).
5. Rate check strength at `validate`/`try` (`autopilot.py:1145`; `director.md` step 5); make the script's finding format match `checker.md:26`.
