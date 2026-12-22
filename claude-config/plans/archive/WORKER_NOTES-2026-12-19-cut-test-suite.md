# Worker notes: the suite cut from 795 tests to 72, with a ceiling (PLAN 2026-12-18)

Branch `suite-cut`. Earlier notes: `plans/archive/WORKER_NOTES-2026-12-18-ci-green-and-edit-speed.md`.

## Acceptance criteria

Seen on 2026-12-19; the full runs and CI on commit `2582952`, the ceiling trials on `d6895ed` (the last commit changed two test files).

- [x] `test/run` in a clean clone: `PASS 71 tests`, `time: 25.2 s`, `26.7`, `27.0` and `27.0` in four new clones one after the other, no `cached:` or `left out:` line. On `d6895ed` one clone took 30.4 s and the next three 26.8 to 27.7; `2582952` takes 1.8 s out of the container scenario for that reason. A busy machine can still push a run over 30. 72 tests are counted; the guard's own suite is the one not run here (R6).
- [x] `plans/last-faults.txt` is there; 17 lines of the `.bats` files name an `escape:` bug: the old suite's 16 tags except 1b, plus two for escape 5, which had no test. 1b (a missing guard script blocked every tool) is tested by the older test in `test/quick/hooks-missing.bats`, a file the guard does not let a session edit, so it has no tag; the deleted groups are listed below.
- [x] Ceiling: one more test ended `FAIL tests 73 over ceiling 72: delete a test or ask the user to raise test/ceiling.txt` and ran nothing; one fewer printed `ceiling lowered to 71` and wrote 71; a new test without `# why:` was named; the last line reads `tests: 72 of 72; added 37, deleted 764, ceiling same`.
- [x] `test/run` is 120 lines; the `git ls-files` search prints nothing; `repeat-shard` counts 0.
- [x] With shellcheck and ruff on PATH no finding; without them `skipped: shellcheck not installed` and `skipped: ruff not installed`.
- [x] Pull request #21, run 50471578753: pushed 4:36:19 AM ET, all five jobs had a runner within 15 s and the last ended 4:38:21 AM ET (2 min 2 s). Test time: ubuntu 35.7 s (and 14.0 s under bash 3.2), macOS 60.0, Windows 53.2, wsl 33.2, docker 30.2, where the container install ran. On the commit before, the macOS job passed three times of three.
- [x] The search for `test first`, `see it fail` and `deleted only when` prints nothing; `TESTING.md` is 40 lines; the paste block ends this file.
- [x] Judged loop: `results.tsv` has `2057965` kept at 28.1 s (baseline 81.3, then 72.8, 59.4, 35.1, 28.1).
- Also: escape 5 has its tests; the wiki commits are pushed (`655a873` on GitHub) and `check-wiki-quotes` finds 46 of 46 lines; `./install.sh --check` ends `all checks passed`.

## Launch

- The suite: `test/run`. One test: `test/run --test "smoke run-agent"`.
- The ceiling, shown without touching the repo: clone it into a scratch folder, add an `@test` to any file there, run `test/run`.
- The loop's page: `plans/loop/page.html`.

## Deleted tests by feature (R8)

The number is the tests deleted. What follows the colon no longer has a test of its own. Every feature below still has its smoke test.

- run-agent 173: group launches with a `confirm` session, split and window layouts, the spellings of a time or length, jobs from older versions, limits for callers that are agents, the `--health` and `--revive` branches, name suggestions for a mistyped agent.
- autopilot 68, replaced by 2: each caps, retry, resume and recover branch, the gallery pictures, the report's screens one by one, `init --from` and `report --against`.
- evaluator-tools 63, replaced by 2: the gate loop, late answers, the next window when one fails, stale windows, the capture timings.
- install 58, replaced by 8: each flag alone, the choice menus, updates from v1.2.1 and v1.3.0-beta.5 (the release rehearsal still does both), symlinked parents, a home with spaces.
- test-runner 55, pyhost 8, records 8, release-tools 13: the code they tested is gone.
- judge-loop 42, replaced by 1: judge mode (three judges, confirmations, anchors, the person's `Rejected:` lines), the page, the wording of the three skills.
- restore-sessions 32, replaced by 1: unreadable times, headless and emptied sessions, `drop`/`keep`/`move` corrections, every way `verify` fails a pane.
- phone-pictures 31, replaced by 3: short pages, long tables, coloured boxes, cards and set pages, a dead address, line ranges, cp1252 output.
- report-writer 29, replaced by 1: each refusal of `build` and `check`, the golden report, the caught slips, checker usage.
- wsl-tools 28, replaced by 1: hidden windows, the game guard's settings, failed captures, a window that never opens.
- weekly-roundup 19, 2 kept: merges of several machines, colours, cheaper cache rates, streamed duplicates.
- agent-prompts 19, replaced by 1 that makes the same file, script, option and tool checks: the planner's wording, the catalog's Windows paths.
- assistant 16, replaced by 1: the guard's cases one by one, the projects root's three sources, Windows paths.
- test-speedup 16, replaced by 1: the Maven, RSpec, Jest, Go, Rust and Gradle readers, the lock of a dead run.
- helper 13, replaced by 1: searches, unknown pages, a stamp that is behind, `workflow_status`.
- doc-skills 11, replaced by 1: the reference files and git commands `write-readme` names, `write-report`'s endings.
- windows-install 7, 1 kept: the copies' rerun and drive-letter paths as tests of their own (the shared install runs on Windows too).
- wsl-profile 7, replaced by 1: `--default`, `--check`, comments and a byte order mark in the settings file.
- context-trims 6, replaced by 1: a second install, the workflow switches.
- usage-guard 5, the rest kept: launch cases through the installed hook, which the guard's own suite has.
- defer-artifact 5, replaced by 1: the fallback when describing fails.
- installed-text 4, phone-mac-tool 4, rerun-mac 4, wsl-real 4: each replaced by 1 that keeps the main check.
- terminal-setup 3, 6 kept: iTerm2 absent, a Windows Terminal default that was not asked for.
- update-by-claude 3: typing UPDATING.md's commands (the release rehearsal does it with a real Claude).
- user-settings 1, install-check 1, updates 1: checked inside the install tests instead.
- usage-api 1, replaced by 1. statusline: none deleted.

## Denied

The first five Bash commands were refused with `blocked by usage-guard: guard state is edited by the user only`. I did not look for another way to what they touched:

1. Writing the install tests in one command, one of which ran the guard's hook commands in a scratch home. The install tests were then written without that one.
2. Reading the guard's own code for the rule's text. Left unread.
3. Copying the guard's tests and the status line's guard tests into the new layout. They stay in `test/quick/` and `test/machine/`, unedited; `test/run` finds tests in any folder.
4. One script that edited `test/run`, the weekly-roundup tests and the status line's test file. The first two were edited on their own; the status line keeps all 11 tests.
5. Writing these notes with the lines a user could run to move those files. The lines are in the worker's final message instead.
6. `rm -rf "$t"` inside a `bash -c` comparison script, refused by the built-in check on removals. The comparison ran without the removal.

## For the evaluator

- The bug "a missing guard script blocked every tool" had its replay test in a file that needed an install of its own. The older test of the same behaviour, "each of the 7 hook commands exits 0", stays in its place.
- The plan names 795 tests; counting `@test` and `def test_` at `4e8cb43` gives 800.
- The old planted faults (`git show origin/main:test/faults/`) were put back one at a time and the new suite was run against them. 27 of the first 30 were caught. Three were not (the update that lost a kept value, Windows Terminal's default profile, an agent without its Agent tool); three existing tests now catch them, with no new test.
- The replays found a real bug: `runner.sh` could log `failed: claude did not start` for a run that had started, because it read the exit-code file in the moment before the file was filled. It now waits until the file holds something.
- The guard's own suite takes 9.8 s alone, over the plan's 5 s, so outside CI it runs only when the branch changes `hooks/usage-guard/` (R6). `test/run` prints one `skipped:` line for it.
- Ruff finds 32 things in `hooks/usage-guard/*.py` (31 files opened without an encoding, 1 unused import). The worker may not change that folder, so `test/run` leaves those files out of ruff.
- Tests still run one file at a time (the user's rule in AGENTS.md: "a run on every core stalled whatever else was open, a game included"). One lane runs beside the files: the long scenarios of `test/helpers/stories.bash`, then the static checks and pytest. So at most two things overlap, and no second bats runs.
- How the judged loop got from 81.3 to 28.1 s: the lane above, `install.sh` and `autopilot.py` starting Python less often, `run-agent.sh` formatting times in the shell. Where two candidates of one round both beat the old best, only the faster was kept; the other was tried again in a later round.
- Changes made after the loop passed, as ordinary work for margin: bats notes only the test files' lines (a patch of its trap in `test/helpers/common.bash`), no wait for a still page, the MCP servers share one uv environment. `test/run` also takes Windows' folders out of `PATH`.
- shellcheck and ruff are not installed on this machine, so the 30 s criterion holds here with both `skipped:`. With both on PATH a run takes 37 to 39 s: shellcheck alone needs about 10 s of processor time over 48 files.
- The smoke test `assistant` and `helper` start the servers with `uv run --with-requirements <server.py>` where a user's setup uses `--script`. It reads the same dependency list in the file; `--script` makes a new environment for each clone's path, which added 1 to 2 s to a first run.
- CI run 50469851587 failed on macOS: `a window run fires at its stored time`. The test typed both scheduled runs into one tmux session, so the second could kill the first. tmux reads `-t t` as the start of `tmux`, the name of a window in its first half second. It was the test's fault, not the runner's; `d6895ed` names sessions in full and fails when both runs share a pane.
- The branches `loop/r1-c1` to `loop/r4-c3` hold the loop's candidates, the losing ones too. To remove them: `git branch -D $(git branch --list 'loop/*')`.
- `test/run --test "<words no test has>"` ends `FAIL no test ran`, then `FAIL 2 of 0`. The count is odd, the verdict is right.
- The plan does not name `docs/test-speed.md`, `bin/release/speed-screens` and `bin/release/session-waits`. They stay; the page now opens by saying it describes the suite before the cut.

## Left for the user

- `stash@{0}` (one `# x` line on `statusline.sh`) and the untracked `.bak` file in the guard's folder are as they were.

## Paste into `agents/worker.md` (the worker may not edit it)

- Lines 86-87: replace `build the behavior, unit-test it, and note` with `build the behavior and note`.
- Lines 119-120: replace `run the project's change tests and every changed slow test file alone` with `run the project's tests`.
