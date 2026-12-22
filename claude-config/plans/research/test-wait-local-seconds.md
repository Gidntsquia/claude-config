# Where the local tests spend their seconds, what an under-a-second change run takes, and what replaces the 10 s cap

Answers: where quick test time goes per file and per test, fixed cost of test/run, how to get a change run under one second, instant tests, result cache by content hash, run one named test, what replaces the 10 s cap, why run-agent and autopilot tests take 5 minutes.

Researched 2026-12-17, 5:04–5:13 PM ET, in a clean worktree of HEAD (8b01c2f), machine idle. Scratch data (may be gone): `/tmp/claude-1000/s/127659607939/scratchpad/local/files.txt`, `tests.txt`, `an.py`.

## Size and fixed cost

- Quick tier: 278 tests in 35 files, 25.7 s summed under fastbats one file at a time, idle.
- `test/run quick` without `--release` is itself a change run.
- Fixed runner cost of a change run: 0.12 s (lint 21 ms, features 17 ms, records 17 ms, picking 68 ms).
- Plain `test/run` on a clean tree: 1.85 s wall for the 8 core files and 32 tests (files 1.58 s). Three files are 74% of core: usage-guard-launches 0.55 s, autopilot 0.36, hooks-missing 0.26.
- `test/run` has no result cache (its two `cache` matches are pytest's `-p no:cacheprovider`, `:613, :617`).

## Seconds per quick file (idle, slowest first)

| file | tests | s | s/test | mostly waits on |
|---|---|---|---|---|
| restore-sessions | 25 | 3.35 | 0.13 | python3 135 starts, git 26 |
| report-writer | 27 | 2.70 | 0.10 | python3 100 starts |
| test-run | 4 | 2.20 | 0.55 | nested `test/run` runs |
| assistant | 9 | 1.68 | 0.19 | python3 25 (server starts) |
| statusline | 9 | 1.20 | 0.13 | jq 126, git 41 |
| run-agent-times | 4 | 1.15 | 0.29 | git 29, python3 13 |
| phone-screens | 7 | 1.15 | 0.16 | python3 26 |
| helper | 12 | 1.14 | 0.10 | git 163, python3 24 |
| run-agent-dirs | 8 | 1.05 | 0.13 | git 16, python3 13 |
| release-tools | 12 | 0.96 | 0.08 | bash tool runs |
| wsl-tools-app | 5 | 0.86 | 0.17 | bash stand-ins |
| test-run-release | 5 | 0.80 | 0.16 | nested test/run |
| test-speedup | 12 | 0.78 | 0.07 | measure.sh |
| agent-prompts | 19 | 0.77 | 0.04 | python3 21 |
| wsl-tools-guard | 9 | 0.68 | 0.08 | bash stand-ins |
| test-run-features | 6 | 0.58 | 0.10 | nested test/run |
| usage-guard-launches (core) | 5 | 0.55 | 0.11 | python3 16 under `unshare` |
| wsl-tools-term | 7 | 0.50 | 0.07 | bash |
| wsl-tools-win | 5 | 0.49 | 0.10 | bash |
| wsl-tools | 8 | 0.39 | 0.05 | python3 16 |
| autopilot (core) | 7 | 0.36 | 0.05 | git 24 |
| judge-loop-docs | 9 | 0.34 | 0.04 | git 9 |
| doc-skills | 11 | 0.29 | 0.03 | grep |
| phone-md | 2 | 0.27 | 0.14 | python3 7 |
| hooks-missing (core) | 4 | 0.26 | 0.07 | python3 8 |
| context-trims | 6 | 0.26 | 0.04 | python3 13 |
| records | 8 | 0.21 | 0.03 | grep, awk |
| test-engine | 3 | 0.19 | 0.06 | bash |
| defer-artifact (core) | 5 | 0.17 | 0.03 | node 4 |
| evaluator-layout | 12 | 0.10 | 0.01 | grep |
| installed-text (core) | 4 | 0.09 | 0.02 | git 6 |
| judge-loop-person | 2 | 0.09 | 0.04 | python3 1 |
| install-keychain (core) | 3 | 0.07 | 0.02 | python3 1 |
| terminal-setup (core) | 1 | 0.06 | 0.06 | python3 2 |
| evaluator-phone (core) | 3 | 0.03 | 0.01 | none |

The cost per test is a process start (python3 about 0.1 s each) or a nested runner, not sleeping. No quick file starts tmux, `install.sh` or a real claude. The start counts are a lower bound (starts by absolute path were not counted).

## Ten slowest quick tests

1485 ms test-run "TEST_TIMING=1 names the slowest tests"; 529 and 520 ms two assistant server tests; 501 ms test-run "prints the ms of each step and file"; 407 ms phone-screens "a card is a screen in the same look"; 384 and 319 ms two restore-sessions tests; 359 ms test-run-release "faults and repeat without --release"; 292 and 282 ms run-agent-times.

## Instant tests

110 of 278 quick tests take under 50 ms, 2.34 s together (30 under 10 ms, 0.15 s). The other 168 sum to 22.66 s. The fast ones cover 21 of the 29 features, which is every feature with a quick test; 8 features have none (install-check, update-by-claude, updates, usage-api, user-settings, weekly-roundup, windows-install, wsl-real). A per-feature instant set averages about 5 tests and 0.1 s.

## The two 5-minute features

- Autopilot machine files (recorded, loaded run): report 92.9 s, run 63.9, autopilot 55.7, findings 40.5, phases 32.6, directions 29.0, recover 28.5. Fixed waits are already small (`AUTOPILOT_POLL=0.1`). The cost is structural: none of the 7 files has a `setup_file`, so each test replays a whole run, and each status poll is a python start of about 0.1 s; about 5.8 s a test in autopilot-report.
- Run-agent machine files: revive 59.0, schedule 50.8, env 42.4, handoff 26.2, start-folder 19.9, groups 18.9, agents 17.8, mcp 16.7, step 13.2 and 12 smaller. A real fixed delay sits in the code under test: `skills/run-agent/scripts/runner.sh:109-118`, `started()` sleeps 1 s per poll until claude shows, then `sleep 2` to confirm, with no override variable: at least 2–3 s per fired run. About 38 fire waits across 8 files, an estimated 80–120 s of the 338 s.
- Unverified: seconds per test inside these files and the exact count of fired runs (those features were not run).

## Running one test

`test/run --only <feature>` is the smallest unit `test/run` takes (`:58`). `test/lib/fastbats` takes a file and `--filter-tags`, no name filter. `bats -f "<name>" <file>` runs one named test in 0.31 s. The docs tell a session to use `test/run --only <id>` while adding a test (`TESTING.md:68`) and plain `test/run` for a change (`TESTING.md:51`, `.claude/CLAUDE.md:23-26`).

## Where the limits live

- `test/run`: values `:344-346` (5, 60, 10 s), header `:30-34`, per-test fail `:391, :469-470`, per-file fail `:474-476`, run fail `:688-690`.
- CI triples the per-test and per-file limits off Linux (`.github/workflows/install.yml:77-78`).
- Docs: `TESTING.md:51, :70`; `.claude/CLAUDE.md:24`; `AGENTS.md:29`; `ARCHITECTURE.md:42`; `docs/test-speed.md:5, 18, 40, 130, 467, 472`.
- Tests that assert the caps: `test/machine/test-run-change.bats:141-154`, `test/machine/test-run-release.bats:52-55`.
- Why it was added: `docs/test-speed.md:110` ("No time limit was written down or enforced … a test added for a bug was free"); the 10 s cap came in 04743f2 (2026-12-06) and was narrowed to change runs in 6e627b7.

## What an under-a-second change run takes

The median commit of the last two days touched 1 feature: idle, about 3–3.5 s today (1.6 s core plus 1–1.5 s for the feature).

- Result cache by content hash (the test file, its helpers and fixtures, the paths its feature's prefixes cover, tool versions): skips the unchanged core on almost every commit; a rerun after a fix is about 0.2 s. Risk: a missed input.
- Instant tests first (under 50 ms, of the touched features and core): about 0.3–0.5 s; the other 168 tests run in the next stage.
- One named test while fixing: 0.3 s.
- One python process per file instead of one per call: restore-sessions, report-writer and helper each drop to about 1 s or less, nothing lost (the usage guard's suite went 37 s to 22 s this way).
- A shorter run-agent runner confirm and one scenario per file for autopilot: helps `--only` runs and CI, not change runs.

Ranked first: a staged `test/run`. While fixing, one named test. At commit, the touched features' tests, skipping any whose content hash passed before, instant tests first (0.2–1 s). The rest of the touched quick files right after in the same command; the whole quick tier at push or in CI.

Sources: Fowler "The Rise of Test Impact Analysis"; Datadog Test Impact Analysis docs; `plans/research/test-wait-commit-gate.md`.

## What replaces the hard 10 s cap

1. Print the run's seconds and three slowest files without failing: nothing enforced locally.
2. Per-test limit only: misses many small tests piling up.
3. Warn locally, record a trend, fail only in CI: a change run never fails on time and ends with a `time: <n> s; slowest: …` line; CI keeps the 5 s per-test and 60 s per-file limits for the quick tier and checks the tier's total against a recorded budget. `test/results/file-ms.txt` is already written each run.
4. No limit: the suite grew from 0 to 503 tests in a day when none existed (`docs/test-speed.md:110`).

Ranked first: 3. Sources: thoughtbot "Test Budget"; Apache Beam pre-commit triage guide; pytest-test-categories.

## Ruled out before (not to be proposed again)

`TEST_JOBS` equal to the cores (the user's rule); 3, 6 or 8 files at once; a PATH without the Windows folders; `BATS_TEST_TIMEOUT`; bats `--jobs`; a ShellSpec or pytest rewrite; a background run that reports later; a merge queue; Intel macOS runners.
