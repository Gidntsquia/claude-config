# REPORT C — docs/test-speed.md lines 112–122 and 293–302 (moved, deleted)

## Moved tests

Each of these took over 5 s in a full quick run (the first 46 with 4 files at a time, the rest with 12; the last 19 took 3.8 to 5 s and would have failed some runs). They are unchanged, in the file of the same name under `test/machine/` unless a file is named, and `test/run --only <feature>` still runs them. No quick test asserts the same behaviour on the same inputs, so the covering test is "none" for every one: until a release or CI runs the machine tier, these behaviours are checked only by `--only`.

Four install files moved whole (`install-stock`, `install-dirty`, `install-oswsl`, `install-sep22`) and so did the rest of `install-existing` and `install-moved`: their tests take no time, but the scenario they read runs once in `setup_file` and took 43 to 56 s in a full run, close to the 60 s file limit.

| Test | Was in `test/quick/` | Now in `test/machine/` | Quick test that covers it |
|---|---|---|---|
| rewriting runner.sh while a run sleeps does not break it | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a runner that errors is shown by --jobs and --health, and cancel removes its log | `run-agent-revive.bats` | `run-agent-revive.bats` | none |
| a run that wakes late by less than an hour fires at once and is logged as late | `run-agent-revive.bats` | `run-agent-revive.bats` | none |

*… lines 123–292: 170 more moved tests …*

## Deleted tests

None. No two tests were found that assert the same behaviour on the same inputs.

## Not fixed here

- `hooks/usage-guard/test.sh` fails 4 of its cases between 11:40 PM and midnight ET: a case sets the clock 20 minutes ahead and the day's count starts again. The guard's folder is edited by the user only.
- The tests moved to the machine tier no longer run on Windows in CI, where only the quick tier runs.
- `bin/release/faults --release` catches 72 of 78 on Linux: the other six (`phone-pictures` three, `terminal-setup/iterm-old-default-lost`, `usage-api` two) are caught only by tests that skip off macOS. `caught 78 of 78` is a Mac result.
- The limits are wall-clock seconds: another heavy job on the machine can push a 3 s test over 5 s. `TEST_MAX_TEST_S=15 test/run` is the run for a busy machine.
