# Where new tests come from in this repo's agent workflow, which limits held, and what could enforce one (2026-12-18)

Answers: how the test count grew by date and commit, which rules and habits add tests, why the 10 s cap caused headaches, which caps held, which hooks and checks could enforce a test ceiling a session cannot raise.

Researcher, main at 4e8cb43, 9:56–9:58 PM ET. Its count reads 587 tests at the end of 2026-12-06 and 797 now (`@test` plus `def test_`, vendor and fixtures left out); `test/run` prints 795.

## Test count over time

11-01 18; 11-20 19; 11-28 605 (the bats suite arrives in one overhaul); 12-03 606; 12-06 587; 12-08 638; 12-10 685; 12-12 719; 12-14 720; 12-16 753; 12-17 791; 12-18 797.

Largest additions since 12-06: 96c83c2 +30 (judge-loop skill); 8e074d5 +21 (test-speed: pyhost, cache, --test); 87703d2 +16 (run-agent start folder); ba15960 +13 and 8ae2b50 +13 (ci-green); 64f5412 +13 (autopilot findings); f3b3f1f +11 (planner judged-loop skills); eec40e6 +11; 21bb24c +10.

## Where the +210 came from

- New features: 129 (run-agent 39, judge-loop 30, autopilot/report/phone 49, planner skills 11), about 6 tests per feature commit.
- Test runner and test tools: 35. Fixes to shipped code or CI: 33. Mixed: 13.
- Of 20 sampled tests, 6 test the test machinery, 2 are wording greps over agent text, and 1 traces to a plan line (`PLAN-2026-12-16-ci-green-every-job.md:47`).
- Shares: worker habit plus standing rules about 80%; plans 5 to 10%; evaluator 0% (0 of 26 December EVALs asked for a test); runner machinery feeding itself about 17%.

## Lines that ask for a test

This repo only: `.claude/CLAUDE.md:28-29` "Add the test first, as `TESTING.md` says, and see it fail"; `AGENTS.md:10` "A new test is a neighbouring @test copied and tagged feature:<id>, with no other file edited"; `AGENTS.md:56`; `TESTING.md:7`, `:8`, `:9`, `:64-71`; `ARCHITECTURE.md:28`, `:44`, `:45`, `:46`.

Installed into every user's `~/.claude`: `agents/worker.md:61`, `:68`, `:86-87` "build the behavior, unit-test it", `:110`, `:119-120`, `:130-141`; `agents/evaluator.md:34`, `:48`, `:50`; `agents/builder.md:23`, `:36`; `agents/checker.md:22`, `:60-65` (tests go to the run folder, not the suite). `agents/planner.md` and root `CLAUDE.md` hold no rule asking for a test.

The three lines behind most of the growth: `.claude/CLAUDE.md:28-29` (a test per change); `ARCHITECTURE.md:44` with `TESTING.md:7` (blocks deletion); `AGENTS.md:10` (makes adding the cheapest action).

## Limits tried here

- The 10 s run cap: added 04743f2 (12-06), removed from CI ac147cf (12-16) and locally 66f0716 (12-17). It fired with every test passing in at least 6 worker sessions (11 to 24 s). It counted wall seconds, which move with machine load and with which files `git status` pulls in. A breach made the worker add machinery (tier moves, core/heavy marks, cache, fastbats, pyhost) and about 35 tests for it.
- `test/budget.txt`: 120 s against 43 to 59 s used; never fired; stops nothing.
- Records caps (`test/lib/records.bash:5-8`): never raised. `TESTING.md` held at 80 lines while its characters went from 4,614 to 8,112 and its longest line from 209 to 353: the cap held by stretching lines. `AGENTS.md` has no cap and grew from 757 to 4,266 words.
- No cap ever counted tests.

## Enforcement points

- `settings.json` (installs to every user): PreToolUse on `Bash|Monitor`, `Agent`, `Edit|Write|NotebookEdit`, plus SubagentStart, SubagentStop, PostToolUse, SessionStart, all running `hooks/usage-guard/usage_guard.py`. The guard blocks edits of its own state, the hook, settings.json and worker.md (`usage_guard.py:10`, `:190-202`), also through Bash (`:211-260`).
- No project-level `.claude/settings.json` exists; one would apply to this repo's sessions only, and the guard already protects any `<dir>/.claude/settings.json` (`:202`), so a session could not edit it once the user makes it.
- No git hooks; main has no branch protection, so a red check blocks no merge.
- `test/run`'s own checks: lint, feature tags, records caps, budget.

| point | what it takes | scope | can a session change it? |
|---|---|---|---|
| ceiling file checked by `test/run` | about 5 lines counting `@test` and `def test_` | this repo | yes, unless protected |
| that file in the guard's `protected()` set | one path at `usage_guard.py:196-198` | guard ships to all; the path is this repo's | no |
| project `.claude/settings.json` hook or deny rule | the user creates it | this repo | no |
| CI step failing over the ceiling | a step in `install.yml` | this repo | yes, unless `.github/` is protected or a required check is set |
| evaluator line: count tests before and after | edit `agents/evaluator.md` | every user | yes |
| planner rule on new tests per requirement | edit `agents/planner.md` | every user | yes |

## What the record says about a limit's form

Count something the worker controls and that does not move with load: the number of tests. Keep the number where only the user can change it. Prompt rules alone have not held here.
