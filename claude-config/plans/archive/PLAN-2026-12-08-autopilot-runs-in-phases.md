# Spec: Autopilot runs in phases, with the best build seeding fresh builders, findings sent back, and a merge the user approves

## Ask
"Replan based on plans/EVAL.md"

From the eval of 2026-12-07 (archived as `plans/archive/EVAL-2026-12-07-autopilot-audit.md`), the user's words:
- "Pruning clearly didn't work-- it never even ran. This must be sent back to the planner"
- "This clearly didn't work either-- the checkers weren't used at all, which means the system isn't working as intended"
- "Yes. I;m not happy that the reseed from the best approach was not used here. Analyze the results now for me"
- "Looks good. We need to align ourselves with the Anthropic guidance better in the next round"
- "This research was fruitful. There are a large number of improvements we need to make to our system. I want the planner to synthesize the research for me into key areas to improve"

Answers:
- Pruning: "Option 2 sounds like what Im looking for. Expand to search-- I've heard of someone who has done that. With regard to option 3, we are getting more advanced with this approach by design." Reading confirmed: "Yes, as read (Recommended)" (pruning at a checkpoint; one builder only is ruled out; the search was a research instruction).
- The checkpoint: "The plan should ultimately be made in phases, with each builder stopping once it gets to a phase checkpoint. Then, the pruning carries out from there". Reading confirmed: "Yes, as read (Recommended)" (the director splits the directive into phases with their own checks; built now).
- At the checkpoint: "Option 3; also, all builders are started fresh at the beginning of each phase so that we keep a cycle of fresh sets of eyes" (option 3 was "Best seeds all, nobody cut"). Reading confirmed: "Yes, as read (Recommended)" (best build kept, nobody stopped, every builder a new session from the best build's code, cost about today's).
- Checkers: "Notes go back for a fix (Recommended)", "Checker has its own tests", "A different model checks"
- Which model checks: "Fable (Recommended)"
- Reseed: "We should reseed from the best branch at the end of every round. We should only have multiple rounds if they are needed, but I expect they should be needed for this app." Reading confirmed: "Yes, as read (Recommended)" (a round that is not clean reseeds every builder from its best build; a clean round ends; "this app" is the proof run's app).
- Anthropic guidance: "You approve the merge (Recommended)", "Builders differ by approach", "Default cost and round caps", "Stress-test each part"
- How you tell it works: "New proof run, each part fires (Recommended)", "Cost against 1207-aa23"
- What the proof run builds: "Same app, same directive (Recommended)"
- Plan order: "Yes, lead with the purpose"

## What to build
"Replan based on plans/EVAL.md", where the user said "Pruning clearly didn't work-- it never even ran", "the checkers weren't used at all, which means the system isn't working as intended", "I;m not happy that the reseed from the best approach was not used here" and "We need to align ourselves with the Anthropic guidance better in the next round": the autopilot system is rebuilt so that pruning, the checkers and reseed from the best each do their job, shown by a proof run.

## Done when
1. The user starts a proof run with `director "from /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23"` in a fresh repo; its report's run screen lists 2 or more phases, each with a best build and the builds set aside, and ends `Not exercised: none` (R1–R5, R17).
2. That screen's `Findings:` line shows 1 or more found, each fixed or left with a reason (R6–R10).
3. One phase shows `rounds 2` or more and names the build that seeded round 2 (R11–R12).
4. The run ends unmerged; the user's yes in the evaluator puts the kept build on main (R13–R16).
5. Dollars, tokens and the four times each carry `(was …)` from run 1207-aa23 (R18).

## Facts
Research ran after round 1, because the pruning answer asked for a search and round 2's options rested on it; tier repo and external with 3 open questions, three researchers.
- The seven key areas to improve, with evidence and sources: `plans/research/autopilot-key-areas.md`.
- The script's subcommands, builder prompt, checker parsing, reseed, merge, flags, tests and fault-patch format, with line numbers: `plans/research/autopilot-redesign.md`, "Code as it stands".
- No builder in either past run ran its checks before 12.5 minutes, and every run was a full pass: same file, "Partway scores".
- Papers on checkpoint scoring and best-seeded rounds: same file, "Prior art".
- `claude --help` lists `--max-budget-usd`, `--bare` and `--model`, not `--max-turns` (4:27 PM ET).
- Proof directive: `DIRECTIVE.md` and `criteria.json` (18 criteria, 4 gallery items) in `/home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/` (3:00 PM ET).
- `agents/director.md` already runs on `model: fable` (4:27 PM ET).
- Unverified: whether `figures()` adds the logs of sessions killed before a result line; read of `autopilot.py:953-977` did not show it; both outcomes built: requirement 18.

## Requirements
Parts from: the eval's "User said" lines quoted under Ask, in the order the user confirmed ("Yes, lead with the purpose").

A. Pruning, by phases: serves done-check 1
1. (user, "made in phases") The director splits the directive into phases, 3 by default (assumed): a `## Phase <n>` section each in `DIRECTIVE.md`, and a `phase` number on every criterion in `criteria.json`.
2. (user, "each builder stopping once it gets to a phase checkpoint") A builder session builds one phase and calls `finish`; its prompt holds that phase's section, the checks of phases 1 to p and its approach line.
3. (user, "Best seeds all, nobody cut") When every builder of a phase has finished, failed or stalled, each build runs the checks of phases 1 to p, each passer gets a checker, and two or more clean builds go to the judge.
4. (user, "started fresh at the beginning of each phase") Each next phase starts every builder as a new `claude -p` session on a branch reset to the kept build; the builder count stays the same.
5. (user, "it never even ran") The first-pass stop and the `stop-others` subcommand are removed; no session is killed because another build passed.

B. Checkers: serves done-check 2
6. (user, "Notes go back for a fix") `note:` lines are read as findings; a build with an open finding is not clean and is not kept as final.
7. (user, same) Next-round builders receive every finding; each is fixed or answered as `answer: <title> | <reason>` in `ANSWERS.md`; the next checker marks each `fixed:`, `left: <title> | <reason>` or `open:`.
8. (user, "Checker has its own tests") The checker writes runnable tests to `<run>/checker-tests/p<phase>/`; no builder prompt names them; the script runs them on every later build, and a failure is a finding naming the behaviour.
9. (user, same) Before a build's checks run, the script copies `<run>/protected/` (check files the director wrote) over the clean checkout; with the folder empty, nothing is copied.
10. (user, "Fable") `agents/checker.md` carries `model: fable`, `effort: medium`; builder and judge stay on opus.

C. Reseed from the best: serves done-check 3
11. (user, "reseed from the best branch at the end of every round") A round with no clean build starts another round of the same phase, every builder a new session from that round's best build: most checks passed, then fewest open findings, then lowest k.
12. (user, "only have multiple rounds if they are needed") A round with a clean build ends the phase; no further round runs.

D. Anthropic guidance: serves done-check 4
13. (user, "You approve the merge") After the last phase the kept build is branch `auto/<run-id>/kept`, the gallery is captured from it, and nothing merges; the evaluator's unattended-run section asks, and a yes runs `merge`.
14. (user, "Builders differ by approach") The director settles one approach line per builder in a menu and writes `<run>/approaches/b<k>.md`; builder k's prompt carries it in every phase and round.
15. (user, "Default cost and round caps") The director asks both, defaults $6 a session and 3 rounds a phase (assumed); every headless session gets `--max-budget-usd`; at the round cap the run ends `capped`, unmerged, reported `Stopped: round cap, phase <p>`.
16. (user, "Stress-test each part") `test/faults/autopilot/` holds one patch each for phase seed, findings send-back, checker tests, reseed choice, judge, merge wait and caps; each part also has a stand-in test showing it fire.

E. Proof run and report: serves done-checks 1 and 5
17. (user, "New proof run, each part fires") The run screen shows `Phase <p>: rounds <n>, best b<k>, set aside <b: passed of n>`, `Findings: found <n>, fixed <n>, left <n>, open <n>`, `Judge: <n> runs`, `Merge: waiting for your yes`, `Not exercised: <parts>` or `none`.
18. (user, "Cost against 1207-aa23") `report --against <run folder>` adds `(was <x>)` to dollars, tokens and the four times, both runs computed by the same code; dollars sum every file in `logs/`, sessions without a result line included.
19. (default) `director "from <run folder>"` reuses that run's directive, criteria and gallery items and asks only phases, approaches, caps and the start.
20. (default) The five autopilot agent files meet agent-style rules 2, 3, 6, 8 and 17; the finding format is stated in `agents/checker.md` only.

also, built after the above: a `Left out:` report line naming the director, orchestrator and evaluator sessions and the live checks' model calls; the DeprecationWarning at `autopilot.py:1635` gone.

## Constraints
- Stack: what the repo has: Python 3 standard library in `skills/autopilot/scripts/autopilot.py`, bats tests with the stand-in claude, agent files in `agents/`. No new dependency.
- Each test is added first and seen failing; plain `test/run` ends `PASS <n> tests`; `ARCHITECTURE.md` and `CHANGELOG.md` get their lines; wiki quotes are restamped.
- Agent files follow `docs/agent-style.md`.
- No live model run is started by the build; the user starts the proof run.
- `settings.json` is not edited.

## Acceptance criteria
- [ ] Done 1 / R1–R5, R17: the proof run's report screen shows the phase lines and `Not exercised: none`; `autopilot.sh stop-others` answers unknown subcommand.
- [ ] Done 2 / R6–R10: `Findings:` line with found 1 or more and open 0; `<run>/checker-tests/` holds files; `grep '^model:' agents/checker.md` prints fable.
- [ ] Done 3 / R11–R12: a phase line with `rounds 2` or more; that round's branches start at the named best commit.
- [ ] Done 4 / R13–R16: before the yes, `git log main` lacks the kept commit; after it, has it; `bin/release/faults autopilot --release` prints `caught 7 of 7`.
- [ ] Done 5 / R18–R19: six `(was …)` values on the run screen; the director's menus ask only phases, approaches, caps and the start.
- [ ] R20 and all: `test/run` ends `PASS`; the five descriptions are one clause each.
