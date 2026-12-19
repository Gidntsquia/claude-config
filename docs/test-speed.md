# Test speed: what went wrong, and the seconds before and after

This is the record of the suite as it was before 2026-12-19, when it was cut from 795 tests to under 100 and its
speed machinery was removed. Nothing below is a rule any more; `TESTING.md` is the page that holds.

## Verdict
- A change run takes 2 s quiet, 3 to 4 s with every core busy.
- Before it took 80 s. No local run fails on time (2026-12-17).
- Touching skills/run-agent/ costs 9 s loaded; install.sh 6 s.
- 66 tests were deleted; each one's faults have a faster test.
- Heavy starts: 32 tmux servers before, 15 after.
- install.sh runs: 48 before, 46 after; claude 114, 114.
- Per-file sums are seconds summed over files, not run time.

## Run seconds
- Before: 80 s (plain `test/run`, quick tier, 12 cores).
- After, quiet: 2 s (core files only).
- Every core busy, three runs: 3.7, 3.3 and 4.0 s.
- Deadlock open, runs made then: 7.7, 7.2, 7.0 and 7.5 s.
- skills/run-agent/ edit, loaded: 9.0 s. install.sh: 5.7 s.
- No run limit since 2026-12-17: a `time:` line instead.
- The Deadlock runs came before 8 files left core: slower.

## Tests deleted
- 66 of 614 tests are gone: 558 remain.
- Rule: same non-empty fault set, the fastest test stays.
- Largest groups: 27 install checks, 29 test-runner tests.
- A test that fails for no fault was kept.
- Full list: Deleted tests, below, with the kept test.
- Every feature still has a test; its faults are still caught.
- docs/test-speed.md has the shared faults for each row.

## Heavy starts
- tmux servers: 32 before, 15 after, over all test files.
- run-agent-groups: 8 tmux servers before, 1 after.
- standins 3 to 1, assistant 2 to 1, run-agent-guard 4 to 3.
- install.sh runs 48 to 46: scenarios already ran once a file.
- Counts are a floor: a process under 10 ms can be missed.
- Table of every changed file: Heavy starts per file, below.

<!-- screens:end -->

Plain `test/run` is a change run: the core files (`# core`, under 1 s alone) and the quick files of the features whose path prefix (`test/features.txt`, third column) matches a path of `git status --porcelain`. It prints `left out: <n> heavy tests of <feature>: test/run --only <feature>` for the machine-tier tests it did not run, and fails with `FAILED time: run took <n> s (limit 10 s)`. `CI=true test/run` and `test/run quick --release` run every quick file.

| Plain `test/run` | Seconds | Tests |
|---|---|---|
| Before (this plan's start, quick tier, 12 files at once) | 80 | 415 |
| After, quiet (docs edit: core files only) | 2 | 26 |
| After, every core busy (12 busy loops), three runs | 3.7, 3.3, 4.0 | 26 |
| After, Deadlock open | 7.7, 7.2, 7.0, 7.5 | 26 |
| After, `skills/run-agent/` file changed, loaded | 9.0 | 37 |
| After, `install.sh` changed, loaded | 5.7 | 26 |
| After, `local-tools/wsl/`, `wsl/` and `agents/evaluator.md` changed, Deadlock open (2026-12-06, 18:2x ET), three runs | 9.2, 9.5, 9.3 | 84 |

The Deadlock runs were made while `game-guard.sh` exited 0 (14:50 ET), with 12 busy loops, before eight files left the core set; the game state at the other runs was not re-read. At the later runs `game-guard.sh` exited 1 (Deadlock closed), so those rows say "every core busy" only.

## Heavy starts per file (test files whose count or tests changed)

Counts come from `bin/release/heavy-starts --release` (each file run alone, /proc sampled). Totals before: 32 tmux servers, 48 `install.sh` runs, 114 `claude` starts in 614 tests; after: 15, 46, 114 in 558 tests. The per-file sums are seconds summed over files, not run time, where the doc below gives seconds.

| File | tmux before / after | install.sh before / after | claude before / after | Tests before / after |
|---|---|---|---|---|
| assistant.bats | 2 / 1 | 0 / 0 | 0 / 0 | 2 / 6 |
| autopilot-recover.bats | 0 / 0 | 0 / 0 | 10 / 9 | 4 / 4 |
| autopilot-report.bats | 0 / 0 | 0 / 0 | 4 / 6 | 4 / 4 |
| autopilot-run.bats | 0 / 0 | 0 / 0 | 15 / 16 | 10 / 10 |
| autopilot.bats | 0 / 0 | 0 / 0 | 1 / 0 | 1 / 1 |
| install-assistant.bats | 0 / 0 | 1 / 1 | 4 / 4 | 4 / 3 |
| install-dirty.bats | 0 / 0 | 5 / 5 | 6 / 6 | 10 / 8 |
| install-existing.bats | 0 / 0 | 4 / 5 | 5 / 3 | 11 / 8 |
| install-fresh.bats | 0 / 0 | 3 / 3 | 5 / 3 | 7 / 3 |
| install-moved.bats | 0 / 0 | 5 / 7 | 4 / 4 | 6 / 4 |
| install-noguard.bats | 0 / 0 | 2 / 2 | 3 / 3 | 5 / 3 |
| install-nohook.bats | 0 / 0 | 1 / 1 | 3 / 3 | 4 / 2 |
| install-odd.bats | 0 / 0 | 2 / 3 | 4 / 4 | 5 / 2 |
| install-oldtag.bats | 0 / 0 | 1 / 0 | 3 / 3 | 5 / 3 |
| install-osmac.bats | 0 / 0 | 3 / 4 | 4 / 4 | 6 / 2 |
| install-oswsl.bats | 0 / 0 | 2 / 1 | 4 / 4 | 6 / 3 |
| install-plist.bats | 0 / 0 | 2 / 1 | 3 / 3 | 5 / 3 |
| install-sep22.bats | 0 / 0 | 3 / 2 | 4 / 4 | 7 / 5 |
| install-stock.bats | 0 / 0 | 4 / 5 | 3 / 3 | 6 / 4 |
| install-theirs.bats | 0 / 0 | 1 / 1 | 4 / 4 | 6 / 4 |
| install-windows.bats | 0 / 0 | 4 / 2 | 1 / 1 | 8 / 7 |
| release-tools.bats | 0 / 0 | 0 / 0 | 0 / 0 | 7 / 4 |
| run-agent-agents.bats | 1 / 1 | 0 / 0 | 0 / 1 | 4 / 9 |
| run-agent-env.bats | 1 / 1 | 0 / 0 | 0 / 2 | 7 / 7 |
| run-agent-groups.bats | 8 / 1 | 0 / 0 | 15 / 16 | 8 / 8 |
| run-agent-guard.bats | 4 / 3 | 0 / 0 | 0 / 1 | 5 / 5 |
| run-agent-reset-quick.bats | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 9 |
| run-agent-rules-quick.bats | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 12 |
| run-agent-schedule.bats | 3 / 3 | 0 / 0 | 0 / 0 | 11 / 13 |
| run-agent-step-quick.bats | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 10 |
| run-agent-targets-quick.bats | 0 / 0 | 0 / 0 | 0 / 5 | 0 / 11 |
| run-agent-targets.bats | 0 / 0 | 0 / 0 | 5 / 0 | 11 / 0 |
| run-agent-tmux.bats | 1 / 1 | 0 / 0 | 1 / 0 | 5 / 5 |
| run-agent-words-quick.bats | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 5 |
| standins.bats | 3 / 1 | 0 / 0 | 2 / 2 | 14 / 14 |
| terminal-setup.bats | 1 / 1 | 0 / 0 | 0 / 0 | 3 / 2 |
| test-run-change.bats | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 6 |
| test-run-features.bats | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 1 |
| test-run-release.bats | 0 / 0 | 0 / 0 | 0 / 0 | 6 / 4 |
| test-run.bats | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 1 |
| test-speedup.bats | 0 / 0 | 0 / 0 | 0 / 0 | 13 / 12 |
| update-by-claude.bats | 0 / 0 | 5 / 3 | 0 / 0 | 3 / 3 |
| usage-guard.bats | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 0 |

Merged in this plan so a situation starts once per file (`setup_file`): `run-agent-groups.bats` (one tmux server, one confirm run), `run-agent-guard.bats` (one foreign server), `assistant.bats`, `standins.bats`, `update-by-claude.bats`, `terminal-setup.bats`. The install scenario files already ran each scenario once in `setup_file`; their counts stay near the baseline. Moved to `test/machine/` because they start tmux or `install.sh`: the ten `install-*` files from the quick tier, `run-agent-tmux.bats`, `run-agent-agents.bats`, `run-agent-schedule.bats` and the quick run-agent files `-rules-quick`, `-step-quick`, `-reset-quick`, `-targets-quick`, `-words-quick` (a run-agent change run stayed over 10 s loaded with them).

## Where it went wrong

1. Old shell checks were ported one to one into bats (5927bb2, ab957fb, 2026-11-27): 0 to 503 tests in a day, one process per test. It bought a failure that names its feature, and it cost a bats start per check.
2. Most quick tests go end to end through a real tmux server and a real `install.sh`: 44 quick files, 62% of the quick seconds.
3. No time limit was written down or enforced. `TESTING.md` said only "in minutes", so a test added for a bug was free.
4. `.claude/CLAUDE.md` made every change run the whole tier, and the runner used 4 slots on 12 cores.
5. The release tools multiply the suite: `faults` ran it once per planted fault (78), `repeat` 300 times per system each week, and `TESTING.md` asked for `bin/release/repeat 10` before any new test file was committed.
6. CI has no cache: about 34 s per job. Minor, and unchanged.

## Published practice

- A time budget. DORA: feedback in "a few minutes", 10 at most; Fowler: the ten-minute build; Beck: a commit suite under 10 minutes. ([DORA](https://dora.dev/capabilities/continuous-integration), [Fowler](https://martinfowler.com/articles/continuousIntegration.html))
- Stages: a fast run on every commit and a slower run later; a bug the later run catches gets a fast test. (Fowler)
- Sizes: small is one process with no sleep, disk or network; medium is several processes on localhost; about 80/15/5 by count. Bazel enforces 60/300/900 s. ([Software Engineering at Google, ch. 11](https://abseil.io/resources/swe-book/html/ch11.html), [Bazel](https://bazel.build/reference/test-encyclopedia))
- No sleeps; a fake clock, because real-time tests are "slow or flaky, usually both". ([Go blog](https://go.dev/blog/testing-time))
- Test doubles in the commit stage, real tools later. Feathers: a test that touches the filesystem or the network is not a unit test. ([Feathers](https://www.artima.com/weblogs/viewpost.jsp?thread=126923))
- Fast, isolated, deterministic. ([Test Desiderata](https://testdesiderata.com))
- The same script locally and in CI. ([Trunk Based Development](https://trunkbaseddevelopment.com/continuous-integration))

## What changed

| Change | Effect measured here |
|---|---|
| `TEST_JOBS` defaults to the core count (was 4) | 12 files at a time; each test then runs 2 to 3 times slower than alone, because the machine is CPU-bound at about 6 files' worth |
| Limits: 5 s a quick test, 60 s a quick file, enforced by `test/run` | a slow test fails the run with `FAILED <feature>: <name> took <n> s (limit 5 s)` |
| Tests over the limit moved to `test/machine/`, unchanged | 172 tests; the quick files' seconds went from 1,323 to 837 (the table's sum), with three times as many files running at once |
| Run-agent tests: one tmux server per file, teardown with one `find`, parse cases after the first in one python process | `run-agent-words` 34 to 11 s alone, teardown 0.55 to 0.05 s a test |
| The guard's suite: its hook calls in one python process (`test/fixtures/usage-guard/suite.sh`) | 37 to 22 s with the replay of real logs, 5.4 s without |
| Autopilot's fixed waits scale with `AUTOPILOT_POLL` | `autopilot.bats` 100 s to 65 s alone before its tests moved |
| `test/run all`, `machine`, `docker`, `bin/release/faults`, `bin/release/repeat` need `--release` (or `CI=true`) | a change runs plain `test/run` only |
| `faults` runs, per fault, only the tests tagged with that feature, each run its own job | 23 min for all 78; printed as `<id>: each fault ran the <n> tests tagged feature:<id>` |

## Seconds per quick file

Median of three runs, whole seconds as `test/results/times.txt` records them. Before: 4 files at a time. After: 12 at a time, so a file that did not change can read higher than before; the run as a whole is what got shorter.

| File in `test/quick/` | Before | After | What happened |
|---|---|---|---|
| `autopilot.bats` | 101 | 4 | 18 tests moved; the moved ones split into `autopilot-run`, `-recover`, `-report` |
| `run-agent-schedule.bats` | 85 | 7 | 11 tests moved |
| `run-agent-revive.bats` | 84 | 0 | every test moved to `test/machine/` |
| `run-agent-env.bats` | 67 | 0 | every test moved to `test/machine/` |
| `usage-guard.bats` | 65 | 0 | split: `usage-guard-launches.bats`, `hooks-missing.bats`; its suite test moved |
| `run-agent-groups.bats` | 47 | 0 | every test moved to `test/machine/` |
| `run-agent-step.bats` | 44 | 24 | 5 tests moved |
| `evaluator-macos.bats` | 44 | 43 | 7 tests moved |
| `run-agent-handoff.bats` | 42 | 0 | every test moved to `test/machine/` |
| `run-agent-times.bats` | 39 | 15 | 3 tests moved |
| `run-agent-agents.bats` | 36 | 16 | 4 tests moved |
| `run-agent-words.bats` | 35 | 15 | 3 tests moved |
| `release-tools.bats` | 32 | 23 | 7 tests moved |
| `run-agent-rules.bats` | 30 | 25 | 1 test moved |
| `run-agent-reset.bats` | 30 | 23 | 2 tests moved |
| `run-agent-targets.bats` | 28 | 28 |  |
| `test-run.bats` | 27 | 19 | 5 tests moved |
| `wsl-tools.bats` | 26 | 35 | 1 test moved |
| `install-stock.bats` | 26 | 0 | every test moved to `test/machine/` |
| `install-moved.bats` | 25 | 0 | every test moved to `test/machine/` |
| `update-by-claude.bats` | 25 | 0 | every test moved to `test/machine/` |
| `restore-sessions.bats` | 24 | 37 | 3 tests moved |
| `install-existing.bats` | 23 | 0 | every test moved to `test/machine/` |
| `install-windows.bats` | 21 | 42 |  |
| `install-dirty.bats` | 20 | 0 | every test moved to `test/machine/` |
| `run-agent-guard.bats` | 19 | 0 | every test moved to `test/machine/` |
| `install-oswsl.bats` | 18 | 0 | every test moved to `test/machine/` |
| `install-osmac.bats` | 18 | 34 |  |
| `install-sep22.bats` | 17 | 0 | every test moved to `test/machine/` |
| `install-odd.bats` | 17 | 31 |  |
| `install-fresh.bats` | 16 | 34 |  |
| `install-assistant.bats` | 15 | 29 |  |
| `run-agent-dirs.bats` | 15 | 12 |  |
| `report-writer.bats` | 15 | 32 |  |
| `install-noguard.bats` | 14 | 28 |  |
| `run-agent-tmux.bats` | 14 | 18 |  |
| `install-theirs.bats` | 14 | 31 |  |
| `test-run-features.bats` | 14 | 19 | 3 tests moved |
| `install-plist.bats` | 13 | 27 |  |
| `install-oldtag.bats` | 13 | 27 |  |
| `assistant.bats` | 12 | 15 | 2 tests moved |
| `records.bats` | 9 | 10 | 2 tests moved |
| `install-nohook.bats` | 8 | 20 |  |
| `evaluator-run.bats` | 6 | 14 |  |
| `helper.bats` | 6 | 14 |  |
| `statusline.bats` | 5 | 14 |  |
| `test-speedup.bats` | 4 | 13 |  |
| `agent-prompts.bats` | 3 | 9 |  |
| `doc-skills.bats` | 3 | 7 |  |
| `evaluator-layout.bats` | 2 | 5 |  |
| `context-trims.bats` | 2 | 4 |  |
| `installed-text.bats` | 1 | 4 |  |
| `defer-artifact.bats` | 1 | 3 |  |
| `install-keychain.bats` | 1 | 3 |  |
| `evaluator-phone.bats` | 1 | 2 |  |
| `terminal-setup.bats` | 1 | 2 |  |
| `usage-guard-launches.bats` | new | 5 |  |
| `test-run-release.bats` | new | 11 | 6 tests moved |
| `hooks-missing.bats` | new | 4 |  |

Sum: 1323 s before, 837 s after.

## Moved tests

Each of these took over 5 s in a full quick run (the first 46 with 4 files at a time, the rest with 12; the last 19 took 3.8 to 5 s and would have failed some runs). They are unchanged, in the file of the same name under `test/machine/` unless a file is named, and `test/run --only <feature>` still runs them. No quick test asserts the same behaviour on the same inputs, so the covering test is "none" for every one: until a release or CI runs the machine tier, these behaviours are checked only by `--only`.

Four install files moved whole (`install-stock`, `install-dirty`, `install-oswsl`, `install-sep22`) and so did the rest of `install-existing` and `install-moved`: their tests take no time, but the scenario they read runs once in `setup_file` and took 43 to 56 s in a full run, close to the 60 s file limit.

| Test | Was in `test/quick/` | Now in `test/machine/` | Quick test that covers it |
|---|---|---|---|
| rewriting runner.sh while a run sleeps does not break it | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a runner that errors is shown by --jobs and --health, and cancel removes its log | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a run that wakes late by less than an hour fires at once and is logged as late | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| --revive silently gives a future run a new runner and leaves a live one alone | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a run that wakes more than an hour late is skipped and does not start claude | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| --revive forgets the pane when the tmux server is a new one | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| --revive skips and logs an overdue run without starting claude | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| --jobs marks a run whose runner died as dead | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a pending run shows as sleeping and its process is the fixed wait loop | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a window run fires at its stored time although the API moved on, until 60 s later | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| a scheduled run fires into its pane, is logged with its due time and leaves the list | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| a run whose pane is gone fires in a new window | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| a run whose tmux server is gone fires in a new session | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| with two runs pending --cancel asks which, and --cancel <id> removes each | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| --need-tmux inside tmux schedules and ends with the Relaunch line, with the usage API answering or down | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| --cancel removes the only pending run, stops its runner and logs it | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| with the usage API unreachable a window run is set 5 h ahead and shown as assumed | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| scheduling prints one line, writes the job and --jobs lists it | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| --dry-run shows command, folder, time and reset and schedules nothing | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| a reset later than 'until' is skipped, logged and nothing is scheduled | `run-agent-schedule.bats` | `run-agent-schedule.bats` | none |
| a run scheduled from a stripped environment still starts the claude it recorded, with worker limits | `run-agent-env.bats` | `run-agent-env.bats` | none |
| a job file from an older version still fires | `run-agent-env.bats` | `run-agent-env.bats` | none |
| --jobs reports a failed run once | `run-agent-env.bats` | `run-agent-env.bats` | none |
| a claude that is seen running and exits 127 a moment later is logged as failed, never as fired | `run-agent-env.bats` | `run-agent-env.bats` | none |
| a claude that fails to start is logged with its error, which stays on screen | `run-agent-env.bats` | `run-agent-env.bats` | none |
| --jobs lists a job file from an older version | `run-agent-env.bats` | `run-agent-env.bats` | none |
| the scheduled line and --jobs name the agent's default model | `run-agent-env.bats` | `run-agent-env.bats` | none |
| update: what the release added is linked and install.sh --check finds every link | `update-by-claude.bats` | `update-by-claude.bats` | none |
| update: the user's edits and own files are still there afterwards | `update-by-claude.bats` | `update-by-claude.bats` | none |
| update: UPDATING.md's commands move the install to the latest release, not a pre-release | `update-by-claude.bats` | `update-by-claude.bats` | none |
| a Firefox still running 10 seconds after its start counts as shown | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| a whole run on the Mac tools shows two items one after the other and ends with no Firefox left | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| closing the items ends their tmux session, Firefox and profiles and kills nothing of yours | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| your own HTML file is shown as itself, in the only Firefox of the run | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| a web item is shown as its own address and the terminal page's Firefox is closed | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| the next item closes the previous Firefox and deletes its profile | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| a terminal item is shown as a page of the session's text with its colours kept | `evaluator-macos.bats` | `evaluator-macos.bats` | none |
| term-open fails when the opened window cannot be found | `wsl-tools.bats` | `wsl-tools.bats` | none |
| the last screen shows dollars, tokens, the three times and the builds, each beside the baseline run's | `autopilot.bats` | `autopilot-report.bats` | none |
| the script has no time, round or cost cap, and every subcommand an agent file names exists | `autopilot.bats` | `autopilot-run.bats` | none |
| at the usage limit a job waits for the reset and starts again by itself | `autopilot.bats` | `autopilot-recover.bats` | none |
| the report is five parts in order, on phone screens of at most 60 words, with no id, command or worktree path | `autopilot.bats` | `autopilot-report.bats` | none |
| no build passes: each builder gets its findings and a second round passes | `autopilot.bats` | `autopilot-run.bats` | none |
| a new orchestrator continues from the run's files and repeats no finished step | `autopilot.bats` | `autopilot-recover.bats` | none |
| a killed builder is reported exited without its done marker, restarts, and the run finishes | `autopilot.bats` | `autopilot-recover.bats` | none |
| a whole run: builders, checkers from clean checkouts, a judge, the merge on main | `autopilot.bats` | `autopilot-run.bats` | none |
| checks that fail on main undo the merge and the run goes another round | `autopilot.bats` | `autopilot-run.bats` | none |
| a checker's fail verdict takes a build out, and a checker with no verdict line is not a pass | `autopilot.bats` | `autopilot-run.bats` | none |
| a builder that goes silent is reported stalled and restarts in its worktree | `autopilot.bats` | `autopilot-recover.bats` | none |
| a failed criterion is listed by its short line, and a discarded build adds nothing to the report | `autopilot.bats` | `autopilot-report.bats` | none |
| one passing build is kept without a judge | `autopilot.bats` | `autopilot-run.bats` | none |
| a refused action and an assumption reach ASSUMED.md | `autopilot.bats` | `autopilot-report.bats` | none |
| headless sessions run in auto mode with no permission prompt, and never with bypassPermissions | `autopilot.bats` | `autopilot-run.bats` | none |
| a criterion without a check or a screen capture is refused, and start needs a clean try | `autopilot.bats` | `autopilot-run.bats` | none |
| three builders get a worktree and a branch each, outside the project | `autopilot.bats` | `autopilot-run.bats` | none |
| the criteria are frozen once the run has started | `autopilot.bats` | `autopilot-run.bats` | none |
| an agent's run with no pane left waits, opening no window, session or claude | `run-agent-agents.bats` | `run-agent-agents.bats` | none |
| the next run-agent call by a person starts the waiting run in a new window | `run-agent-agents.bats` | `run-agent-agents.bats` | none |
| a waiting run passes --health, and neither --revive nor an agent's call starts it | `run-agent-agents.bats` | `run-agent-agents.bats` | none |
| a run scheduled by an agent is marked as such and loses its split target | `run-agent-agents.bats` | `run-agent-agents.bats` | none |
| saying Yes fills the confirm's own window with four panes | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| four split launches give four new one-pane windows at once and leave your window alone | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| a group without 'confirm' starts all four at once, with no question | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| four planners in one call open a 2x2 window, one per folder, and leave your window alone | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| a group with 'confirm' opens only the confirm, alone in a new window | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| the confirm prompt carries the current time, the reset time and the time rules | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| the confirm session is started with a session id of its own and named after the agent, folder and time | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| the confirm session's transcript is deleted when it exits | `run-agent-groups.bats` | `run-agent-groups.bats` | none |
| once nothing is left to ask the script schedules the run itself, and later answers are not read | `run-agent-step.bats` | `run-agent-step.bats` | none |
| 'two hours before the window' schedules without a question, and --jobs shows how the time was worked out | `run-agent-step.bats` | `run-agent-step.bats` | none |
| the resolved time schedules at once | `run-agent-step.bats` | `run-agent-step.bats` | none |
| an answer that settles the open question leads to the confirm question | `run-agent-step.bats` | `run-agent-step.bats` | none |
| after three unusable answers nothing changes and you are told to type it by hand | `run-agent-step.bats` | `run-agent-step.bats` | none |
| three handoffs at the same instant get three job ids, each for its own folder | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff with no text on a clean tree writes only heading, dirty line and relaunch | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| a handoff keeps plans/ out of the commit even when git does not ignore it | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| the handoff relaunch is listed by --jobs | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff with no reset from the API still schedules, notes and commits | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff prints the note, the commit and the relaunch | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| the handoff note has a timed heading, the text given, the dirty files and the relaunch | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff commits the work and leaves a clean tree without plans/ | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff outside a git repository writes the note and says there is no git | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| handoff outside tmux still writes note and commit and says nothing was scheduled | `run-agent-handoff.bats` | `run-agent-handoff.bats` | none |
| plain ./install.sh keeps every choice made at the first install | `install-moved.bats` | `install-moved.bats` | none |
| moved clone without claude-config.json: the status line and the terminal setup stay installed | `install-moved.bats` | `install-moved.bats` | none |
| moved clone, with or without claude-config.json: --check passes, the clone is unchanged, no .pre-link file | `install-moved.bats` | `install-moved.bats` | none |
| moved clone, with or without claude-config.json: plain ./install.sh from the new path relinks everything and calls nothing yours | `install-moved.bats` | `install-moved.bats` | none |
| moved clone: settings.json names the new path only | `install-moved.bats` | `install-moved.bats` | none |
| moved: the whole scenario ran to its end with no failed check | `install-moved.bats` | `install-moved.bats` | none |
| usage-guard: the cases of its own suite pass | `usage-guard.bats` | `usage-guard-cases.bats` | none |
| test/run: TEST_SEED decides the order of the files, is printed, and the same seed repeats it | `release-tools.bats` | `release-tools.bats` | none |
| weekly repeat job: passes at 300 passing runs on each system, fails when 300 failed the same way or a system is missing | `release-tools.bats` | `release-tools.bats` | none |
| bin/release/repeat: passing runs agree, each under its own seed, and the result is recorded | `release-tools.bats` | `release-tools.bats` | none |
| bin/release/repeat: one run that differs lowers the count, fails and names the test | `release-tools.bats` | `release-tools.bats` | none |
| test/run --only: runs the tests of that feature and no others | `release-tools.bats` | `release-tools.bats` | none |
| test/run: with no seed the largest test file starts first, so the longest one is not left running alone | `release-tools.bats` | `release-tools.bats` | none |
| bin/release/faults: counts the faults the tests catch, names the missed one and leaves the repo as it was | `release-tools.bats` | `release-tools.bats` | none |
| test/run: the time limits are for the quick tier; a slow machine test and --only pass | `test-run-release.bats` | `test-run-release.bats` | none |
| test/run: a quick test over TEST_MAX_TEST_S fails the run with its name and its time | `test-run-release.bats` | `test-run-release.bats` | none |
| test/run: plain, quick and --only never ask for --release | `test-run-release.bats` | `test-run-release.bats` | none |
| test/run: a release-only tier runs with --release, before or after the tier, and with CI=true | `test-run-release.bats` | `test-run-release.bats` | none |
| test/run: runs as many files at a time as the machine has cores, unless TEST_JOBS says otherwise | `test-run-release.bats` | `test-run-release.bats` | none |
| test/run: a quick file over TEST_MAX_FILE_S fails the run with a FAILED time line | `test-run-release.bats` | `test-run-release.bats` | none |
| without test mode the same run replaces the pane, so the guard is what protects it | `run-agent-guard.bats` | `run-agent-guard.bats` | none |
| a test run inside a claude tmux pane leaves that pane alone | `run-agent-guard.bats` | `run-agent-guard.bats` | none |
| in test mode no window is opened on someone else's tmux server | `run-agent-guard.bats` | `run-agent-guard.bats` | none |
| in test mode a pane on someone else's tmux server is not replaced | `run-agent-guard.bats` | `run-agent-guard.bats` | none |
| in test mode a socket named like the default server is refused | `run-agent-guard.bats` | `run-agent-guard.bats` | none |
| test/run: a records page that names a missing path, is over its cap, lacks a section or is missing fails the run | `records.bats` | `records.bats` | none |
| test/run: a TESTING.md over 80 lines fails the run; 80 passes | `records.bats` | `records.bats` | none |
| apply resumes each session with the model it was using | `restore-sessions.bats` | `restore-sessions.bats` | none |
| verify fails a pane with no Claude prompt, typed input, or a trust question | `restore-sessions.bats` | `restore-sessions.bats` | none |
| verify fails a pane whose resume line is missing or was typed over, or whose session was not found | `restore-sessions.bats` | `restore-sessions.bats` | none |
| test/run: a test file that hangs is killed after the time limit and fails the run | `test-run.bats` | `test-run.bats` | none |
| test/run: more files than slots all run and are all counted | `test-run.bats` | `test-run.bats` | none |
| test/run lint: each thing a test may not do fails the run and names its file and line | `test-run.bats` | `test-run.bats` | none |
| test/run: the last line is PASS <n> tests with exit 0, or FAIL <failed> of <n> with exit 1 | `test-run.bats` | `test-run.bats` | none |
| test/run: writes test/results/times.txt, one <seconds> <file> line per test file, slowest first | `test-run.bats` | `test-run.bats` | none |
| assistant guard: force on a pane that is running or waiting on a question needs confirmed=True; on an idle shell it does not | `assistant.bats` | `assistant.bats` | none |
| assistant guard: typing into or closing the assistant's own pane needs self=True | `assistant.bats` | `assistant.bats` | none |
| a skill of yours with the same name stays as it is when --agent-clash is not given | `install-existing.bats` | `install-existing.bats` | none |
| --check names a leftover .pre-link backup inside skills and agents | `install-existing.bats` | `install-existing.bats` | none |
| b: the whole scenario ran to its end with no failed check | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: CLAUDE.md stays byte-identical and --agent-clash replace installs the repo's planner | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: a rerun with no flags reuses the saved choices and lists the mod dir once | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: claude doctor exits 0 | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: claude-config.json names this clone | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: install.sh exits 0 and install.sh --check passes | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: no .pre-link file is left and --check shows every repo agent installed or kept | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: your model, status line and deny list stay, and the repo's keys are added | `install-existing.bats` | `install-existing.bats` | none |
| existing settings: your plugin dirs and hooks stay, with the repo's added after them | `install-existing.bats` | `install-existing.bats` | none |
| test/run: a pytest file's test functions count for the feature its comment names | `test-run-features.bats` | `test-run-features.bats` | none |
| test/run: on Windows a file marked 'not on Windows' has its tests counted as skipped without starting bats | `test-run-features.bats` | `test-run-features.bats` | none |
| test/run: a new tagged test passes with no other file edited, and so does deleting one | `test-run-features.bats` | `test-run-features.bats` | none |
| a 429 answer is retried after 1 s and 3 s, then the cached reset is shown | `run-agent-reset.bats` | `run-agent-reset.bats` | none |
| /run-agent after window with no live answer is now + 5 h, assumed, whatever the cache or the sessions say | `run-agent-reset.bats` | `run-agent-reset.bats` | none |
| /run-agent time: a length of time after in counts from now | `run-agent-times.bats` | `run-agent-times.bats` | none |
| /run-agent time: day words (tomorrow, tonight, today, noon, midnight, a weekday) pick the day and a default hour | `run-agent-times.bats` | `run-agent-times.bats` | none |
| /run-agent time: a length before or after the window or a clock time counts from that point | `run-agent-times.bats` | `run-agent-times.bats` | none |
| twelve runs scheduled at the same instant each get their own id and job | `run-agent-rules.bats` | `run-agent-rules.bats` | none |
| /run-agent words: a word that cannot be placed is asked about, never guessed | `run-agent-words.bats` | `run-agent-words.bats` | none |
| /run-agent words: model, effort and other flags, however they are spelled, become the launch's flags | `run-agent-words.bats` | `run-agent-words.bats` | none |
| /run-agent words: the prompt is what sits in quotes, straight or curly, with its line breaks; planner has no default prompt | `run-agent-words.bats` | `run-agent-words.bats` | none |
| python3 and tmux missing: install.sh stops, names both with their install commands, changes nothing | `install-stock.bats` | `install-stock.bats` | none |
| tmux missing with --terminal: install.sh stops, names it, changes nothing | `install-stock.bats` | `install-stock.bats` | none |
| stock PATH: the install works and prints the claude mcp add command while claude is absent | `install-stock.bats` | `install-stock.bats` | none |
| stock PATH: a rerun with claude present works | `install-stock.bats` | `install-stock.bats` | none |
| stock PATH: --check passes, the clone is unchanged, no .pre-link file | `install-stock.bats` | `install-stock.bats` | none |
| stock: the whole scenario ran to its end with no failed check | `install-stock.bats` | `install-stock.bats` | none |
| update from an older release with your edits: the starting install is as described | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: the merge, the settings conflict and install.sh keeping your skill happen | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: your commits, your files in them and your branch are still there | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: session files, history and plugins are byte-identical | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: your settings file stays yours, with your keys and your edit | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: your uncommitted lines and notes file are back and the stash is empty | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: the clone's settings file keeps your edit, takes the release's values, no conflict markers | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: your own skill folder is untouched and everything else links into the clone | `install-dirty.bats` | `install-dirty.bats` | none |
| update from an older release with your edits: --check passes, no new .pre-link copy, git status lists only your four files | `install-dirty.bats` | `install-dirty.bats` | none |
| dirty: each whole scenario ran to its end with no failed check | `install-dirty.bats` | `install-dirty.bats` | none |
| install as WSL: the common and WSL tools are linked and no macOS tool | `install-oswsl.bats` | `install-oswsl.bats` | none |
| install as WSL: --check passes and lists win.sh and evshow.sh | `install-oswsl.bats` | `install-oswsl.bats` | none |
| --check as a Mac on a WSL install fails and names the WSL tools | `install-oswsl.bats` | `install-oswsl.bats` | none |
| rerun as a Mac: the WSL tools are swapped for the macOS ones | `install-oswsl.bats` | `install-oswsl.bats` | none |
| install as WSL: the clone is unchanged | `install-oswsl.bats` | `install-oswsl.bats` | none |
| oswsl: the whole scenario ran to its end with no failed check | `install-oswsl.bats` | `install-oswsl.bats` | none |
| updating a pre-v1.3 layout: hooks becomes a real folder of links and the clone keeps its own | `install-sep22.bats` | `install-sep22.bats` | none |
| updating a pre-v1.3 layout: links to things gone from the repo are removed, and it says so | `install-sep22.bats` | `install-sep22.bats` | none |
| updating a pre-v1.3 layout: settings.json becomes a real file | `install-sep22.bats` | `install-sep22.bats` | none |
| updating a pre-v1.3 layout: iTerm2 stops loading its preferences from the clone | `install-sep22.bats` | `install-sep22.bats` | none |
| updating a pre-v1.3 layout: --check passes, the clone is unchanged, no .pre-link file | `install-sep22.bats` | `install-sep22.bats` | none |
| updating a pre-v1.3 layout: a second run with no flags passes the same checks | `install-sep22.bats` | `install-sep22.bats` | none |
| sep22: the whole scenario ran to its end with no failed check | `install-sep22.bats` | `install-sep22.bats` | none |

## Deleted tests

Rule R4: among tests that fail for exactly the same non-empty set of planted faults (`test/results/fault-catches.txt`, from `bin/release/faults --release`), the one with the fewest seconds stays (a tie: first by file, then by name) and the others are deleted. Seconds are each test alone (`bats --timing`). A test that failed for no fault stays.

66 tests deleted. Each row: the deleted test, the test kept for its faults, and the faults they share (first three, then a count).

| Deleted test | Kept test | Shared faults |
|---|---|---|
| --agent-clash keep: --check passes the assistant, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| a hook's script missing: --check passes, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| a second run is refused while one is in flight | time reports the command, its seconds and its failing status | test-speedup/time-hides-failure |
| a: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| b: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| bin/release/faults: all caught exits 0 and a full run records the result | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/faults: counts the faults the tests catch, names the missed one and leaves the repo as it was | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/faults: each fault runs only the tests tagged with its feature, and says how many | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/faults: off macOS a fault missed while tests of its feature skip is listed mac-only and not counted | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/faults: off macOS a missed fault stays missed when no test of its feature skipped | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/faults: writes test/results/fault-catches.txt, one line per fault with the tests that failed for it | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| bin/release/repeat: one run that differs lowers the count, fails and names the test | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| existing settings: a rerun with no flags reuses the saved choices and lists the mod dir once | existing settings: your plugin dirs and hooks stay, with the repo's added after them | install/mods-not-in-plugin-dirs |
| existing settings: install.sh exits 0 and install.sh --check passes | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| fresh install: a rerun with no flags reuses the saved choices and lists the mod dir once | existing settings: your plugin dirs and hooks stay, with the repo's added after them | install/mods-not-in-plugin-dirs |
| fresh install: install.sh exits 0 and install.sh --check passes | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| fresh install: the status line, CLAUDE.md, the mod dir and the planner agent are in place | existing settings: your plugin dirs and hooks stay, with the repo's added after them | install/mods-not-in-plugin-dirs |
| install as WSL: --check passes and lists win.sh and evshow.sh | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| install as WSL: the common and WSL tools are linked and no macOS tool | rerun as a Mac: the WSL tools are swapped for the macOS ones | install/os-evaluator-tools-unlinked |
| install as a Mac: --check passes and lists win.sh and evshow.sh | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| install as a Mac: --check says whether Firefox is installed, and a missing one is only a warning | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| install as a Mac: the common and macOS tools are linked, no WSL tool and no .ps1 | rerun as a Mac: the WSL tools are swapped for the macOS ones | install/os-evaluator-tools-unlinked |
| moved clone, with or without claude-config.json: --check passes, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| moved: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| noguard: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| nohook: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| odd: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| oldtag: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| osmac: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| oswsl: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| paths with spaces: --check passes, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| paths with spaces: a rerun passes the same checks | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| plist: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| stock PATH: --check passes, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| stock: the whole scenario ran to its end with no failed check | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| test/run --only: runs the tests of that feature and no others | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run lint: each thing a test may not do fails the run and names its file and line | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a bad line, a row with no path column and a double id each fail the run | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a failing pytest test is named with the feature of its file | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a failing run names each failed test with its feature just above the FAIL line | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a lint problem and a feature with no test each get a FAILED line | test/run: deleting a feature's last test fails the run and names the feature | test-runner/failures-exit-zero, test-runner/feature-without-test-ignored |
| test/run: a looped test that fails names the case it stopped at, in brackets on its FAILED line | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a missing features.txt fails the run | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a plain run over TEST_MAX_RUN_S fails with a FAILED time line giving its seconds | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a pytest file's test functions count for the feature its comment names | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a quick file over TEST_MAX_FILE_S fails the run with a FAILED time line | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a quick test over TEST_MAX_TEST_S fails the run with its name and its time | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a test file bats cannot read is a failure, not a pass | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a test file that hangs is killed after the time limit and fails the run | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a test with no feature tag, or an id the list lacks, fails the run | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: a test's time is not part of its name on a FAILED line | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: bats dying part way through is a failure, not a pass | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: more files than slots all run and are all counted | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: on Windows a file marked 'not on Windows' has its tests counted as skipped without starting bats | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| test/run: the last line is PASS <n> tests with exit 0, or FAIL <failed> of <n> with exit 1 | test/run: a quick test skipped for a missing tool is a failure | test-runner/failures-exit-zero |
| update from September: --check passes, only the kept plist is new in the clone, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| update from an older release with your edits: --check passes, no new .pre-link copy, git status lists only your four files | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| update from an older release with your edits: your own skill folder is untouched and everything else links into the clone | rerun as a Mac: the WSL tools are swapped for the macOS ones | install/os-evaluator-tools-unlinked |
| update from v1.2.1: --check passes, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| updating a pre-v1.3 layout: --check passes, the clone is unchanged, no .pre-link file | sep22: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked (+1) |
| updating a pre-v1.3 layout: a second run with no flags passes the same checks | sep22: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked (+1) |
| usage-guard script missing: a rerun and --check pass, the clone is unchanged, no .pre-link file | assistant: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/mods-not-in-plugin-dirs, install/os-evaluator-tools-unlinked |
| usage-guard: its own suite passes | usage-guard: the cases of its own suite pass | usage-guard/count-not-told, usage-guard/every-agent-guarded, usage-guard/missing-flags-allowed |
| windows: the status line is installed; tmux setup and run-agent are skipped and named | windows: a rerun succeeds and the clone is unchanged | windows-install/statusline-skipped |
| your own files: --check passes, the clone is unchanged, no .pre-link file | theirs: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/os-evaluator-tools-unlinked |
| your own files: an untracked file with a personal path is a warning naming it, not a failure | theirs: the whole scenario ran to its end with no failed check | install/mcp-registered-local-scope, install/os-evaluator-tools-unlinked |

## Not fixed here

- `hooks/usage-guard/test.sh` itself still fails 4 cases between 11:40 PM and midnight ET when run by hand: a case sets the clock 20 minutes ahead and the day's count starts again. The guard's folder is edited by the user only, so the fix (the clock of those cases starts at noon ET) is swapped into the scratch copy `test/fixtures/usage-guard/suite.sh` runs, which is what `test/run` runs.
- The tests moved to the machine tier no longer run on Windows in CI, where only the quick tier runs.
- On Linux `bin/release/faults --release` prints `mac-only <feature>/<fault>` for a fault caught only by tests that skip off macOS and leaves it out of `caught <n> of <m>`: `phone-pictures` two (`range-line-numbers-restart`, `terminal-colours-lost`), `terminal-setup/iterm-old-default-lost` and `usage-api` two. A Mac run catches them. `phone-pictures/short-page-blank-tail` was a third until 2026-12-09; it is now planted in `phone-cuts.js` and caught on Linux too.
- Until 2026-12-17 a change run failed over 10 wall-clock seconds, and a busy machine pushed it over; since then no local run fails on time (see "2026-12-17" below).

## 2026-12-16: a change run on 4 CPUs

The machine now shows 4 CPUs (2 cores, 2 threads each). A change that touched three features (agent-prompts,
judge-loop, test-runner: 17 quick files, 107 tests) ran 11 to 13 s against the 10 s limit. Measured, in this order:

| What | Before | After |
|---|---|---|
| `test/run` before the first file starts (lint, feature list, picking) | 1.7 s | 0.2 s |
| The same change, files one at a time (`TEST_JOBS=1`) | 28.4 s | 24.5 s |
| The same change, 4 at a time, machine idle | 11.8 s | 10.1 to 10.7 s |
| After the two judge-loop scenario files moved to `test/machine/` (16 tests) | | 7.3 to 8.5 s, five runs |

What was tried and gave nothing: fewer process starts per finished file (28 fewer, same seconds), a `PATH` without
the Windows folders (0.8 s of 24 one at a time, none 4 at a time), 3, 6 or 8 files at once. What the seconds are:
bats takes 0.2 s to start a file and 63 ms a test with an empty body, and a stand-in session is a python start
(45 ms; a judge-loop `check` starts 8). Four files at once finish in their sum divided by about 2.4.

## 2026-12-16, later: one file at a time

The user's rule: a run on every core takes the whole machine, so a run is one file at a time and has to be fast
that way. `TEST_JOBS` now defaults to 1. Measured one file at a time on this machine:

| What | bats | `test/lib/fastbats` |
|---|---|---|
| A file of 40 empty tests | 1.9 s | 0.35 s |
| The whole quick tier (35 files, 261 tests, same verdicts) | 60.6 s | 33.9 s |
| A change touching three features (17 files) | 25 s | 10.2 to 10.6 s |
| The same after the cuts below | | 8.4 to 9.1 s, four runs |

The cuts after fastbats: the runner waits 0.01 s, not 0.05, for a file that has just started (an inner run in the
runner's own tests went from 0.33 s to 0.11 s with both); fastbats makes every test's folder in one `mkdir`;
`temp_home` reads `OSTYPE` instead of starting `uname`; and two quick tests that ran the machine tier (pytest beside
bats, `trust-report all`; 0.75 s) moved to `test/machine/`. What is left is the tests' own commands: no test of the
change run takes over 0.4 s, and the runner with fastbats takes under 1 s of the 8.5.

## 2026-12-17: no time failure, a cache, one test by name, and the CI verdict

Which command when: `test/run --test "<words>"` while fixing one thing, plain `test/run` before a commit, each
changed `test/machine/*.bats` alone before a push; the features on a `left out` line are CI's to run.

| What | Before | After |
|---|---|---|
| Plain `test/run` on a clean tree, the second time (`cached: 8 files`) | 2 s | 0.19 s |
| `test/run --test "<one test's name>"` | none | 0.18 s |
| Plain `test/run` after a one-line edit under `helper-mcp/` (its quick file runs again) | | 1.3 s |
| A change run over its time | `FAILED time: run took <n> s (limit 10 s)` | a `time:` line, and `slow:` lines |
| `bash test/lib/fastbats test/quick/helper.bats` (12 tests) | 1.7 s | 0.8 to 0.9 s |
| `... report-writer.bats` (27 tests) | 4.1 s | 1.3 to 1.4 s |
| `... restore-sessions.bats` (25 tests) | 4.8 s | 2.2 to 2.5 s |
| `test/machine/autopilot-report.bats` alone | 93 s | 66 s |
| `test/machine/autopilot-run.bats` alone | 64 s | 55 s |
| CI macOS job (`macos-15`), pull request | 13.6 min | 9.6 min |
| CI macOS machine step | 706 s | 474 s |
| Firefox starts in the four picture files on the CI Mac | 57, 349 s | 5, 24 s |

The three quick files start one long-lived Python each (`pyhost`), which takes a call in about 3 ms where a
`python3` start takes 13 to 30. Two of them stay over 1 s: what is left is the scripts' own bash and the starts of
`cat`, `mkdir`, `date` and `grep` (2.5 ms each here, about 930 in `restore-sessions.bats`), not Python.
The run-agent tests cut the runner's two waits for a started `claude` (`RUN_AGENT_POLL_S` 1 s to 0.1,
`RUN_AGENT_CONFIRM_S` 2 s to 0.2). In CI a pull request's machine tier runs as `machine: touched` and then
`machine: rest`, after the quick step has passed, and five autopilot files run on Linux only.
On macOS each picture test file keeps one headless Firefox (`PHONE_KEEP`): a start took about 6 s on the CI Mac
and the starts were over half of each file's time.

## 2026-12-18: a one-line edit under 2 s

One line added to one file on a clean clone, plain `test/run`, one test file at a time, no game open. "Before" is
the first of two runs at main fcc515d; "after" is the slower of two, with the stored results deleted before each.

| Edited file | Before, s | After, s |
|---|---|---|
| `test/run` | 14.4 | 1.5 |
| `local-tools/common/phone-shot.sh` | 7.0 | 1.9 |
| `local-tools/wsl/win.sh` | 6.0 | 1.9 |
| `skills/run-agent/SKILL.md` | 4.4 | 1.9 |
| `skills/restore-sessions/SKILL.md` | 3.2 | 1.5 |
| `agents/report-writer/build.py` | 3.2 | 1.6 |
| `assistant/mcp/server.py` | 3.2 | 1.3 |
| `agents/planner.md` (and `agents/worker.md`, 3.1 before, which now picks the same files) | | 1.2 |
| `local-tools/macos/phone-bidi.py` | | 1.5 |
| `agents/evaluator.md` | | 1.6 |
| `statusline.sh`, `helper-mcp/server.py`, `skills/judge-loop/SKILL.md` | 1.3 to 1.9 | 1.3 to 1.4 |
| `skills/autopilot/scripts/autopilot.py`, `README.md` | | 0.9 |
| `install.sh` | 0.6 | 0.5 |

Each of the three files named in the plan alone (`bash test/lib/fastbats <file>`), five runs: `helper.bats` 0.76 to
0.80 s (12 tests), `report-writer.bats` 0.93 to 0.98 s (27), `restore-sessions.bats` 0.92 to 0.98 s (25).

Where the time went: program starts (2 to 3 ms each here, 13 to 30 for Python), not the tests' own work.

- Core files went from eight to two: a file that belongs to one feature runs with that feature.
- Features were split, so an edit to one script stops running its neighbours' files.
- The runner's three slow test files are `# heavy`: a plain run counts them on `left out`, CI runs them, and an edit
  to one of them runs that one. This is most of the gain for `test/run` itself.
- Fixtures are made once a file, tests that need no Python go first while the shared Python loads, and `cat`, `cut`,
  `mkdir`, `grep` and `date` gave way to bash where a test or script called them many times.
- The scripts themselves start less: `statusline.sh`, `phone-shot.sh`, `run-agent.sh`, the restore-sessions scripts.

- `phone-keep.bats` calls the shared Python by its path, only for the tool itself: put first on PATH it also took the
  stand-in Firefox, which the tests kill by its pid, and they failed. The file went from 1.3 to 0.8 s.

Tried and left out, no gain: a child forked ahead of each call, answering inside the shared Python, and Python's
garbage collector off.
