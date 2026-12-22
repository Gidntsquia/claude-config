# CI red, Dec 2026: the weekly repeat run

Answers: why the scheduled repeat run failed (agreed 231 of 300), which three tests are flaky, the midnight-ET usage-guard cases, the run-agent races, how to fix each.

Researched 2026-12-16, 6:52 PM ET, from scheduled run 49457831170 (commit a4bb68f, started 10:47 PM ET Dec 14).

## What failed

- 11 of 20 `repeat-shard` jobs failed at `bin/release/repeat 30`: all 10 ubuntu-latest shards (1:15:03 to 1:59:54 each) and macOS shard 1 (2:32:51). The other 9 macOS shards passed.
- The `repeat` job printed, word for word: `ubuntu-latest: agreed 231 of 300` and `macos-latest: agreed 299 of 300`.
- Job logs come from `gh api repos/:owner/:repo/actions/jobs/<id>/logs`.

## The three tests that disagreed (70 failed runs, one test per failed run)

| Test | Failed runs | Where |
|---|---|---|
| `FAILED usage-guard: usage-guard: its own suite passes` | 68, all Ubuntu (5 to 8 per shard) | every Ubuntu shard |
| `FAILED run-agent: a window run fires at its stored time although the API moved on, until 60 s later [until 6 h later]` | 1 | Ubuntu shard 2, run 13, seed 104072 |
| `FAILED run-agent: a claude that fails to start is logged with its error, which stays on screen` | 1 | macOS shard 1, run 25, seed 104054 |

## Cause (a): usage-guard suite between 11:40 PM and midnight ET

- At a4bb68f the test was `test/quick/usage-guard.bats:35`; at HEAD it is `test/machine/usage-guard-cases.bats`.
- Failing cases: `hooks/usage-guard/test.sh:368-375` (`and counts its 11`: expected 23, got 12; and `the confirmed run returns the count`).
- Line 368 sets `N0=$(date +%s)`; line 374 calls the guard with `--now $((N0 + 1200))`, 20 minutes ahead. `count()` (line 52) reads `$DAY.count`, and `DAY` is fixed at the start (line 22). Between 11:40 PM and midnight ET the guard counts the launch into the next day's file.
- The failed runs ended between 11:45 PM and 12:02 AM ET; every Ubuntu shard was running at midnight ET.
- AGENTS.md already records it: "fails 4 cases between 11:40 PM and midnight ET". Only 2 of the 4 failed here; lines 157–174 also use `date +%s` and were not checked.

## Cause (b): stale `sched.out` between two cases of one test (inferred)

- Test: `test/machine/run-agent-schedule.bats:67` (at a4bb68f in `test/quick`, line 109). It calls `window_run_fires_at_its_time` twice (lines 44–63).
- The log says `job  has no runner` (double space): `ID` was empty when `ra_asleep` ran (`test/helpers/run-agent.bash:289`).
- Line 70 clears `$RA_OUT` before the second case but not `$T/sched.out`, so `ra_id` (`run-agent.bash:304-306`) finds the first case's `scheduled #` line, the new command's redirect empties the file, and `sed` reads an empty file.
- The log does not show the moment the file was emptied.

## Cause (c): the log line is written before the done file

- Test: `test/machine/run-agent-env.bats:45`. It waits for the `jobs.log` line, then reads `done/<id>.json`; on macOS the file did not exist yet (`FileNotFoundError ... done/1.json`).
- `skills/run-agent/scripts/jobs.py:170-179`: `finish()` appends the `jobs.log` line (line 171) before it writes `done/<id>.json` (line 177).

## State at HEAD

- All three tests are now in `test/machine/`; `repeat` runs `test/run quick` only, so a scheduled run at HEAD runs none of them. The three causes are still in the code, and (a) still fails the machine tier on Linux between 11:40 PM and midnight ET.
- Scheduled runs so far: Nov 30 3:20 PM ET failure (d3bf827), Dec 7 3:51 PM ET success (d3bf827), Dec 14 10:47 PM ET failure (a4bb68f). Only the last crossed midnight ET.
- `bin/release/repeat` (lines 31–78) retries nothing, prints `agreed <k> of <n>` and exits 1 unless every run passed with the same count.

## Fixes, ranked

1. (a) `hooks/usage-guard/test.sh:368`: `N0=$(TZ=America/New_York date -d "$DAY 12:00" +%s)`, so `N0+1200` stays on `$DAY`; pin the other midnight-window cases the same way (lines 157–174). Caused 68 of 70 failed runs.
2. (c) `skills/run-agent/scripts/jobs.py` `finish()`: write `done/<id>.json` and remove the job file before `log()`.
3. (b) `test/machine/run-agent-schedule.bats:46`: delete `$T/sched.out` at the start of `window_run_fires_at_its_time`.

Each gets a test that fails first (for (a): the suite under a fake `date` at 11:50 PM ET). Then the "fails 4 cases between 11:40 PM and midnight ET" line leaves AGENTS.md.

Set aside: moving the cron away from midnight or leaving the tests out of `repeat` hides (a); raising a limit does not help (a) or (b), which are logic races.

## Practices that apply

- `plans/research/test-speed.md` lines 54–62: "No sleeps; a fake clock"; "Fast, isolated, deterministic".
- AGENTS.md: a test shares no path with another; `TEST_SEED=<seed>` reruns a file order (104054, 104072).
- TESTING.md lines 10–11, 64–73: test first, seen to fail; the trust table's repeat rows change when `trust-report` is rerun.

## Not settled

- Why the run started at 10:47 PM ET Sunday when the cron line is `17 7 * * 1` (2:17 AM ET Monday). Next call: `gh api repos/:owner/:repo/actions/runs/49457831170 --jq '.run_attempt,.triggering_actor.login,.run_started_at'`.
