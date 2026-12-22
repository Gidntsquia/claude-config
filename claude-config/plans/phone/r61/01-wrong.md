# REPORT A — docs/test-speed.md lines 1–43 (what went wrong, before/after)


Plain `test/run` (the quick tier) took 333 to 352 s on this machine (WSL2, 12 logical cores, 4 files at a time). It now takes 79 to 80 s. The full suite, the planted faults and the repeated runs are for a release and ask for `--release`.

| `test/run`, three runs | Seconds | Tests | Result |
|---|---|---|---|
| Before (commit 12e3ca3, `TEST_JOBS` 4) | 352, 335, 333 | 577 | `PASS` once; twice `FAIL 1 of 577`, the guard's own suite between 11:40 PM and midnight ET (see the end) |
| After (`TEST_JOBS` 12, the core count) | 80, 79, 79 | 415 | `PASS 415 tests` three times |

The 415 are what stays in the quick tier: 172 tests moved to the machine tier unchanged and none was deleted.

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

