# Spec: Quick tests under 2 minutes, the full suite under 10 and only for a release

## Ask
"I want to drastically speed up the testing suite. It currently take 30 minutes+, which is totally unacceptable. It's too slow. A fast test is the only good test. Search online for best testing practices and investigate where we went wrong."
- Slow run: "All of them"
- Target for the run waited on after each change: "Under 2 minutes"
- Allowed cuts: "Rewrite slow tests", "Move slow tests to a later tier", "Delete overlapping tests", "Change the runner"
- Proof: "Planted faults still caught", "Timed before and after", "Repeat runs agree"
- Full run: "Option 1, and I only want the full test suite to be run on new releases, not on any random changes. For example, the full test suite should not have ran on the previous plan—check my session logs" (option 1: "Under 10 minutes"). Reading confirmed ("Yes, that reading"): `test/run all`, `repeat` and `faults` run only for a release; an ordinary change runs the quick tier once it is under 2 minutes.
- Per change: "Whole quick tier, under 2 min"
- Trust tools: "Speed them up too"
- Stay fast: "The run fails over budget"
- Enforcement of release-only: "The commands refuse"

## What to build
"I want to drastically speed up the testing suite. It currently take 30 minutes+, which is totally unacceptable. It's too slow. A fast test is the only good test. Search online for best testing practices and investigate where we went wrong." The purpose: plain `test/run` finishes in under 2 minutes after every change, and "the full test suite" runs "on new releases, not on any random changes".

## Done when
1. `test/run` on this machine ends `PASS` in under 120 s, three runs in a row (R1–R8).
2. `test/run all --release` here ends `PASS` in under 10 minutes; `bin/release/faults --release` prints `caught 78 of 78`; `bin/release/repeat 10 --release` agrees 10 of 10 (R9–R10).
3. `test/run all`, `bin/release/repeat 10` and `bin/release/faults` without `--release` each print `release-only: add --release` and exit within a second (R11–R14).
4. A quick test made to take 6 s makes `test/run` end `FAIL` with a `FAILED` line naming it and its time (R15–R16).
5. `docs/test-speed.md` shows what went wrong and the before and after seconds per file (R17–R18).

## Facts
Research ran after round 1, because the user asked for it and round-2 options rested on it, and once more after round 2 for the session logs the user named; tiers repo and external. Headings are in `plans/research/test-speed.md`.
- Quick takes 437 s here on 12 cores with 4 slots; `test/run all` took 8.9 and 8.2 min here; CI jobs 4–10 min: "Measured times".
- Seconds by cause, with files, helpers and line numbers: "Where the quick seconds go".
- Expected gain of each change: "Changes ranked by wall-clock cut".
- The six causes for R17: "Where it went wrong".
- Which instructions made the last worker run 38 minutes of suites: "Suite runs during the previous plan".
- Time budgets, test sizes and staging from DORA, Fowler, Google, Bazel: "Published practice".
- `setup_file`, `--timing`, and why `--jobs` or another framework is not used: "bats options".

## Requirements
Parts from: "drastically speed up the testing suite … Search online for best testing practices and investigate where we went wrong"

A. Speed up the testing suite: serves done-checks 1 and 2
1. (user, "Change the runner") `TEST_JOBS` defaults to the machine's core count; CI keeps the values its workflow sets.
2. (default) No quick file runs over 60 s: `test/quick/autopilot.bats` and `test/quick/usage-guard.bats` are split by behaviour into smaller files that share `test/helpers/`.
3. (user, "Rewrite slow tests") The fixed waits in `skills/autopilot/scripts/autopilot.py` (0.5 s, 1 s, 0.5×attempt) scale with `AUTOPILOT_POLL`; with it unset they are unchanged.
4. (user, "Rewrite slow tests") Each run-agent test file starts one tmux server in `setup_file`; every test gets its own session and scratch folders. Tests that kill or close the server keep their own.
5. (user, "Rewrite slow tests") `hooks/usage-guard/test.sh` runs its cases in one python process that imports the guard; one test per hook command still starts it as a real process.
6. (user, "Move slow tests to a later tier") A quick test still over 5 s after R3–R5 moves unchanged to `test/machine/`.
7. (user, "Delete overlapping tests") A test is deleted only when another test asserts the same behaviour on the same inputs.
8. (user, "Timed before and after") `test/run` is timed 3 times before any change and 3 times after, on this machine with nothing else running; each after-run is under 120 s. CI quick jobs: under 5 minutes each (assumed).
9. (user, "Under 10 minutes") `test/run all --release` here ends `PASS` in under 10 minutes.
10. (user, "Planted faults still caught", "Repeat runs agree") After all changes, `bin/release/faults --release` prints `caught 78 of 78` and `bin/release/repeat 10 --release` agrees 10 of 10; each runs once, as this plan's proof.

B. Full suite only on new releases: serves done-check 3
11. (user, "The commands refuse") `test/run all|machine|docker`, `bin/release/repeat` and `bin/release/faults` without `--release` print `release-only: add --release` and exit 2, starting nothing. With `--release`, or with `CI=true`, they run.
12. (user, "Whole quick tier, under 2 min") `test/run`, `test/run quick` and `test/run --only <feature>` never refuse.
13. (default) `bin/release/trust-report all` passes `--release` itself; `.github/workflows/install.yml` is unchanged.
14. (user, "Speed them up too") `bin/release/faults` runs, per planted fault, only the tests tagged with that fault's feature. The weekly CI repeat keeps 300 runs per OS.

C. Best testing practices, kept: serves done-check 4
15. (user, "The run fails over budget") `test/run` quick fails with `FAILED <feature>: <test name> took <n> s (limit 5 s)` for a test over `TEST_MAX_TEST_S` (default 5), and `FAILED time: <file> took <n> s (limit 60 s)` over `TEST_MAX_FILE_S` (default 60).
16. (default) The macOS and Windows CI jobs set both limits to three times the default (assumed), because their runners have 3–4 cores.

D. Where we went wrong: serves done-check 5
17. (default) `docs/test-speed.md` (name assumed) holds the six causes from "Where it went wrong", the practices from "Published practice", and a per-file table of seconds before and after.
18. (user, "Delete overlapping tests") The same page lists each moved test and each deleted test by name with the test that still covers it; with none, the list reads "none".

also, built after the above: `TESTING.md` loses its `bin/release/repeat 10` before-commit line and states the two limits, the move rule (R6) and `--release`; `.claude/CLAUDE.md` says a change runs plain `test/run` only; a `CHANGELOG.md` line; the limits and the release-only rule as a decision in `ARCHITECTURE.md`.

## Constraints
- Stack as the repo has it: bash, bats-core through `test/run`, pytest, python3 stdlib. No new framework, no GNU parallel, no bats `--jobs`.
- While building, the worker runs `test/run --only <feature>` and plain `test/run`; the release-only commands run once, for R9 and R10.
- Tests first, tagged `feature:test-runner` for R11–R15; every feature in `test/features.txt` keeps a test; no `sleep`, no `BATS_TEST_TIMEOUT`.
- `test/faults/` patches and `settings.json` are not edited. `TESTING.md` stays at most 80 lines.
- macOS tools stay bash 3.2; Windows Git Bash still passes the quick tier.

## Acceptance criteria
- [ ] Done 1 / R1–R8: three timed `test/run` runs here, each `PASS` under 120 s; the before and after times are in `docs/test-speed.md`.
- [ ] Done 2 / R9: `time test/run all --release` here, `PASS` under 10 minutes.
- [ ] Done 2 / R10: the last lines of `bin/release/faults --release` and `bin/release/repeat 10 --release`.
- [ ] Done 3 / R11–R13: each refused command's output and exit code 2; `CI=true test/run machine` starts tests; `test/run --only test-runner` passes.
- [ ] Done 3 / R14: `bin/release/faults --release install` output shows only install-tagged tests ran.
- [ ] Done 4 / R15–R16: a scratch quick test that waits 6 s gives the `FAILED … took` line and `FAIL`; the workflow file shows the tripled limits.
- [ ] Done 5 / R17–R18: `docs/test-speed.md` opened: six causes, the table, the moved and deleted lists.
- [ ] Also line: `grep -n "repeat 10" TESTING.md` is empty; `test/run` records check passes.
