# Testing

```
test/run                     # every test; the output is saved in test/results/last-run.log
test/run --test "<words>"    # only the tests whose name holds the words, while fixing one thing
test/run --rerun             # run even when these files passed earlier today
CI=true test/run             # the tests tagged `slow` too, and shellcheck over every file, as CI runs it
```

It ends with these lines (a run on this MacBook, 8 cores, 2026-12-29, while other work kept it busy):

```
slowest: 2486 ms  smoke agent-prompts: every file, script, ... names exists, and the wait hook counts and refuses
slowest: 2127 ms  macOS: making the Claude profile iTerm2's default remembers which profile was your default
slowest: 2095 ms  smoke usage-api: the window reset shown is the five-hour window's, not the weekly one
slowest: 1790 ms  macOS: parse.py reads the login token from the Keychain through the real security
slowest: 1760 ms  a handoff keeps plans/ out of the commit even when git does not ignore it
beside the tests: setup_file of test/runner.bats 9.0 s, the static checks 6.0 s, setup_file of test/judge-loop.bats 3.3 s
PASS 55 tests                                              or FAIL 1 of 55, with `failed: <name>` lines right above
time: 46.0 s; load 6.46 per core, AC power, Low Power Mode off: busy
tests: 71 of 71; added 1, deleted 2, ceiling same          against origin/main
```

A plain `test/run` on files that passed earlier the same day runs nothing: it prints that pass again and
`replayed from <time> ET`. The files are the tracked and untracked ones, with the merge-base with `origin/main`. A
`FAIL`, a `--test` run and a CI run are never replayed.

## Seconds

`test/limits.txt` holds the seconds a part may take: a test 12, a test tagged `slow` 60, a `setup_file` 30, a step of
the lane beside the tests 120. A part over its limit fails the run by name when the machine is quiet, and is a `WARN`
line when it is busy: a load per core of 0.5 or more when the run starts, battery power or Low Power Mode. `CI=true`
is never busy.

A test that needs more than 12 s carries `# bats test_tags=slow` above it (a whole file: `# bats file_tags=slow`), and
a scenario only such tests read is started with `slow_story`. A run of yours leaves those out and says how many; CI
runs them. `test/limits.txt` also holds the most tests that may be `slow`. A run fails when that number, a limit or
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
stand-ins in `test/fixtures/`. A test works in a throwaway home (`temp_home`), never in yours.

## What a pass means

Each feature answered one real call and the bugs that once reached a real machine are not back; with `CI=true` also
that the install worked in a scratch home, the unattended run and the MCP servers started, and the real browser drew
its pictures. It does not cover a signed-in Claude Code (`scripts/release/rehearsal.sh` does, on a Mac).
