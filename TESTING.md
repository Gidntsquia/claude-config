# Testing

```
test/run                     # the tests test/map.txt gives for the files you changed, and how many it left out
test/run --all               # every test; the output is saved in test/results/last-run.log
test/run --test "<words>"    # only the tests whose name holds the words, while fixing one thing
test/run --all --rerun       # run even when these files passed earlier today
CI=true test/run             # the tests tagged `slow` too, and shellcheck over every file, as CI runs it
```

`test/run --all` is the run before a hand-off. It ends with these lines (this MacBook, 2026-12-29, on mains power, with Godot, Firefox and Steam running):

```
slowest: 2590 ms  smoke judge-loop: number mode keeps the best candidate that passes the guard and ends when one reaches the target
slowest: 1716 ms  smoke test-runner: a test over the ceiling fails the run, a deleted one lowers it, and a new one says why it is there
slowest: 1562 ms  smoke usage-api: the window reset shown is the five-hour window's, not the weekly one
slowest: 1488 ms  a window run fires at its stored time although the API moved on
slowest: 1460 ms  macOS: parse.py reads the login token from the Keychain through the real security
beside the tests: the static checks 1.6 s, the panes scenario 1.0 s, setup_file of test/run-agent.bats 0.1 s
PASS 53 tests
time: 5.1 s; load 2.99 per core, AC power, Low Power Mode off: busy; 1358 processes
tests: 69 of 69; added 4, deleted 7, ceiling same
```

## A plain run: what the change touches

A plain `test/run` asks git which files differ from the last full pass (from `origin/main` when none is saved) and
starts the tests `test/map.txt` gives for them. It names each test it ran (`ran: <ms> ms  <name>`), the static checks
read only the changed files, and its last line is `ran <n> of <m> local tests; --all runs the rest`. With no file
changed since a pass of the same day it prints that pass again and `replayed from <time> ET`, as `test/run --all` does
on unchanged files. A `FAIL`, a `--test` run and a CI run are never replayed, and only an `--all` run is kept in
`test/results/last-run.log`.

`test/map.txt` holds a line a path, folder or pattern, then the test files a change under it runs
(`<file>:<words>` for some of a file's tests, `all`, or `-` for none). A path under no line runs every local test, and
a changed test file runs itself. A line that names a missing file, and a test file that stands in no line, fail the
run by name: a new script or test file gets its line in the same change.

## How the files run

`test/runner/drive.py` runs every `.bats` file that has no `# stays bats: <why>` line: one python for all of them and
pytest, one bash a file, one subshell a test, with `load`, `run`, `skip`, `setup`, `teardown` and the `BATS_*` folders
as bats gives them. bats itself took 0.17 to 0.39 s a test here before the test did anything. The files
marked `# stays bats in CI: <why>` (the one that types into a real tmux and the CI-only ones) run with bats there, and
so does every file on Windows, where only the runs `test/runner.bats` starts go without it (`TEST_DRIVER=drive`);
`TEST_DRIVER=bats test/run --all` runs them all with bats.

The test files run in two streams, one file at a time in each, and each stream takes the next file that is left (the
order is `DRIVE_ORDER` in `count.py`, the longest first), so both end at about the same time. The one ends with the
bats files; the other, the lane, begins with the scenarios of `test/helpers/stories.bash`. The static checks go beside
both. A file with a line `# runs beside the others: <why>` (`test/judge-loop.bats`, a row of some fifty small programs)
goes beside them too. So does the scenario of `test/tmux.bats`: its panes sleep until a usage window ends, and the other
files fill that time. `test/fixtures/run-agent/window.py` makes that window as short as the machine allows at that moment
(2 to 8 s), and where it was too short for both runs to be scheduled the test makes it once more with 8 s.

drive.py runs up to twelve tests of one file side by side, those first that took longest in the last run, and shellcheck gets
its files in 12 parts: on a Mac with other work a step gets only its share of a core, so steps that wait for each other
are what made a run slow. The python that runs pytest starts with the lane and takes its files when one of the two
streams is over. A test therefore
leaves nothing another test of its file reads. What several of them need is made in `setup_file`, or by `once <file>
<command>` (`test/helpers/common.bash`), and calls of one test that do not depend on each other run with `&` and `step`.

## Seconds

`test/limits.txt` holds two kinds of seconds. The maximums: a test 12, a test tagged `slow` 60, a `setup_file` 30, a
step of the lane beside the tests 120. A part over its maximum fails the run by name when the machine is quiet, and is
a `WARN` line when it is busy: a load per core of 0.5 or more when the run starts, battery power or Low Power Mode.
`CI=true` is never busy.

The aims: `aim_test 1` and `aim_run 10`, where a test and a whole `--all` run are expected to sit. No run fails on an
aim and `test/run` prints nothing about them. Every run saves each test's ms with the machine's state in `test/results/last-times.tsv`, and in a worker session the
worker's hook (`agents/worker/wait.py`) reads that file after the run and names the tests over `aim_test`, slowest
first, and the run over `aim_run`. The worker makes a named test cheaper when its change touched it.

shellcheck does not read a file again that passed before and is as it was, together with every shell file it sources
(`test/runner/unchanged.py`): the list is `~/.cache/claude-config-tests/shellcheck-passed`, shared by every clone here,
and the run says `shellcheck: <n> of them passed before as they are now, <m> left to read`. A run without that list takes
about 7 s of processor time more. `CI=true` reads every file, and a file with a finding is read again each time.

The `time:` line gives the processes the machine started during the run beside the seconds. Seconds move by a third
with the load; the count moves by a few percent, as long as nothing else on the machine is starting programs, so it
is the number to compare two versions of the suite by.

A test that needs more than 12 s carries `# bats test_tags=slow` above it (a whole file: `# bats file_tags=slow`), and
a scenario only such tests read is started with `slow_story`. A run of yours leaves those out and says how many; CI
runs them. `test/limits.txt` also holds the most tests that may be `slow`. A run fails when that number, a maximum, an aim or
`test/ceiling.txt` is looser than on `origin/main`, or the ceiling higher than at the last commit: only the user raises them.

A line `skipped: <test>: <why>` is a test whose system or tool is not here; CI runs it on Linux, macOS, Windows, WSL
or with Docker.

## The ceiling

`test/ceiling.txt` holds the most tests the suite may have. One test more and `test/run` runs nothing and ends
`FAIL tests <n> over ceiling <c>`. Fewer tests lower it by themselves. Only the user raises it.

## Delete a test freely

Say in the commit message why it goes. No other test has to cover what it covered.

## Add a test only for one of two things

- A bug that reached a real machine: `# why: bug <commit or issue>` in the line above the test.
- A branch this change adds: `# why: branch <file:function>`.

First look for a test that already makes the call, and add the check there. `test/run` fails a new test without its
`# why:` line. Tests are in `test/*.bats`, by subject; shared functions and the long scenarios in `test/helpers/`,
stand-ins in `test/fixtures/`. A test that needs a program to stand in for a real one puts a checked-in one from
`test/fixtures/stand-ins/` on its `PATH`: macOS holds up the first start of a newly written executable. Several
calls of one Python script go through `test/fixtures/calls.py`, in one process. A test works in a throwaway home (`temp_home`), never in yours.

## What a pass means

Each feature answered one real call and the bugs that once reached a real machine are not back; with `CI=true` also
that the install worked in a scratch home, the unattended run and the MCP servers started, and the real browser drew
its pictures. It does not cover a signed-in Claude Code (`scripts/release/rehearsal.sh` does, on a Mac).
