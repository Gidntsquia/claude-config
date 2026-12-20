# Testing

```
test/run                     # every test, before a commit
test/run --test "<words>"    # only the tests whose name holds the words, while fixing one thing
```

It ends with these lines, and nothing in it fails for being slow:

```
PASS 71 tests                                              or FAIL 1 of 71, with each failure printed above
time: 44.9 s
tests: 72 of 72; added 0, deleted 0, ceiling same          against origin/main
```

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

Each feature answered one real call, the install worked in a scratch home, and the bugs that once reached a real
machine are not back. It does not cover a signed-in Claude Code (`scripts/release/rehearsal.sh` does, on a Mac).
