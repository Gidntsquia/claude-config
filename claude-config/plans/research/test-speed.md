# Research: test suite speed (2026-12-05, times in ET)

Four researcher reports, 10:45–11:15 PM ET. Sources are named per line.

## Measured times

- `test/run` (quick) on this machine: 437 s (7.3 min), PASS 577 tests, 12 cores, `TEST_JOBS` 4; pytest 17.4 s beside bats. (one timed run, 10:52 PM)
- `test/results/times.txt` before that run: quick only, 56 files, 1827 s summed. 1827 / 4 slots ≈ 457 s, so the slot count is the bound today; with 11+ slots the longest file (`test/quick/autopilot.bats`, 173 s) becomes the bound.
- `test/run all` on this machine: 8.9 and 8.2 min (worker session 601fdd4b, 2026-12-05 9:04 and 9:20 PM). Recorded full runs: macOS 23 min (603 tests, 4175974), Ubuntu 60 min (796 tests, e2cc07b).
- CI (`.github/workflows/install.yml`), last 4 push runs: docker 1.8–2.1 min, Ubuntu test 3.8–4.4, macOS 6.7–9.9, Windows 5.8–9.7 (corrected 2026-12-17: by then the macOS job's median was 13.6 min and Windows 4.8, `test-wait-ci-runs.md`). Windows job: 34 s setup, 545 s in quick. No cache of ours (corrected: setup-uv restores its own); setup is 6% of the job.
- Weekly CI repeat (run 46505121250, Nov 30): 10 shards per OS × `repeat 30`, 84–158 min per shard, about 5 h 7 min, failed on 2 shards.
- `bin/release/faults`: one suite run per planted fault, 78 runs; no duration recorded.
- bats fixed cost: about 0.5 s per test (`terminal-setup.bats`, 3 tests, 1.64 s); about 250 s over the tier.
- Runner start (lint, feature count, records): awk and grep passes, under 10 s.
- `test/vendor` is absent here; the runner uses `~/.local/bin/bats` 1.14.0. GNU parallel is not installed.

## Where the quick seconds go

Estimates from 1827 s of file time.

| Cause | Seconds | Where |
|---|---|---|
| python3 started per hook or autopilot call | ~400 | `hooks/usage-guard/test.sh` (about 71 hook calls, 96 s alone, one bats test: "its own suite passes"); every `ap` call in `test/quick/autopilot.bats` |
| a tmux server and prompt wait (`ra_ready`, up to 15 s) per test | ~300 | `ra_tmux_setup` in `test/helpers/run-agent.bash`; about 60 tests in the run-agent files |
| bats fixed cost per test | ~250 | all files |
| fixed waits in autopilot jobs | ~150 | `skills/autopilot/scripts/autopilot.py` lines 257–347, 527, 974: 0.5 s, 1 s, 0.5×attempt, not tied to `AUTOPILOT_POLL`; tests take 10–13 s each |
| git init and commit per test | ~30 | `ap_setup`, `ra_setup` |

By feature: run-agent files 768 s, install files 371 s, together 62%.
None of the 5 slowest files has a `setup_file`; all setup runs once per test. No file runs `install.sh` per test. Only 2 sleeps remain in quick; run-agent already uses `fire_now`.

## Changes ranked by wall-clock cut

1. `TEST_JOBS` = cores and the two longest files split: 437 s → about 175 s, no test changed.
2. `hooks/usage-guard/test.sh` cases in one python process (imports the guard) or out of quick: removes 100–140 s of file time.
3. autopilot's fixed waits follow `AUTOPILOT_POLL`; one tmux server per file: longest file under about 60 s. With 1 and 2: about 90–120 s on 12 cores.

## Where it went wrong

1. 5927bb2, ab957fb (2026-11-27): old shell checks ported one to one into bats, 0 to 503 tests in a day, one process per test. Bought: a failure names its feature. Now 604 tests, 66 files.
2. End-to-end through real tmux and real `install.sh` in 44 quick files: 62% of quick seconds.
3. No time limit recorded or enforced: `TESTING.md` line 6 says only "in minutes"; tests added per bug were free.
4. `.claude/CLAUDE.md` line 23 (4bbcc43) makes every change run the whole tier; 4 slots on 12 cores.
5. Release tools multiply the suite: faults 78 runs, repeat 300 runs per OS weekly.
6. No CI cache: about 34 s per job, minor.

## Suite runs during the previous plan

Worker session 601fdd4b, 2026-12-05: `test/run all` twice (17.1 min), `test/run quick` once (4.5), `test/run --only autopilot` 4 times (6.7), `bin/release/repeat 10` once (10+ min): about 38 min. Evaluator ran none.
Instructions behind them: previous PLAN done-check 5 "`test/run` ends `PASS`"; `.claude/CLAUDE.md` line 23; `TESTING.md` line 69 "bin/release/repeat 10 # A new test file has to pass this before it's committed". `TESTING.md` line 52 already said `test/run all` is for before a release; nothing enforced it.
A release is a git tag (latest v1.3.1); `bin/release/trust-report all` runs `test/run all`.
User, 10:18 PM: "Skip the tests. They take way too long". 10:23 PM: "Also, I don't want the long test suites to run. They take way too long and are not necessary for this".

## Published practice

- Time budget: DORA "a few minutes", 10 at most; Fowler ten-minute build; Beck commit suite under 10 min. (dora.dev/capabilities/continuous-integration, martinfowler.com/articles/continuousIntegration.html)
- Stages: a fast commit run, a slower later run; a bug the later run catches gets a fast test. (Fowler)
- Sizes: small = one process, no sleep, no disk or network; medium = several processes, localhost; about 80/15/5 by count; Bazel limits 60/300/900 s. (abseil.io/resources/swe-book/html/ch11.html, bazel.build/reference/test-encyclopedia)
- No sleeps; a fake clock, since real-time tests are "slow or flaky, usually both". (go.dev/blog/testing-time)
- Test doubles in the commit stage, real tools later. Feathers: a test touching the filesystem or network is not a unit test. (artima.com/weblogs/viewpost.jsp?thread=126923)
- Fast, isolated, deterministic. (testdesiderata.com)
- Same script locally and in CI. (trunkbaseddevelopment.com/continuous-integration)

## bats options

- `--jobs` parallelises across and within files; needs GNU parallel or rush. Little gain while the runner already fills the cores with files.
- `setup_file` once per file, `setup_suite` once per run; each file is evaluated n+1 times. `--timing` prints a time per test. `--filter-tags`, `--filter-status failed` exist. (bats-core.readthedocs.io/en/stable/usage.html, writing-tests.html)
- Git Bash on Windows emulates fork: 16 ms or more per subshell. (gitforwindows.org/windows-vs-linux-fork-and-exec-semantics)
- No tool selects bats tests by changed files. ShellSpec or pytest would mean rewriting every test, with no published numbers.
- Hosted runner cores: ubuntu 4, windows 4, macOS 3 (public repos). (docs.github.com/en/actions/reference/runners/github-hosted-runners)
