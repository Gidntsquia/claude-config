# Spec: Make GitHub CI green on every job and fix each cause found, so a red run means a real defect

## Ask
First message: "my CI on github is failing. I want it fixed. Investigate"

- What the fix is for: "Green and trustworthy (Recommended)".
- Which of the problems found to fix, typed: "This is not for me to decide; I set the goal, you decide the approach based on research and thinking it through". Planner's decision: the Windows and macOS push failures, the weekly job's three flaky tests and the docker job that proves nothing are all in; the Node 20 warnings are not (see Open).
- How the user tells it is right: "One fully green run (Recommended)".
- How the worker pushes: "Worker merges when green".

Open: the Node 20 deprecation warnings on `actions/checkout@v4` and `astral-sh/setup-uv@v5` — planner's default: not in this plan, because no job fails on them and the newer action versions were not looked up.
Open: pull request #5 (`planner-phased-plans`) — planner's default: not touched; it turns green when its branch takes main after this merge.
Open: a manual start of the weekly job (20 runners, about 2 hours each) — planner's default: not started; the user chose one green push run as proof.

## What to build
"my CI on github is failing. I want it fixed. Investigate": CI that is "Green and trustworthy": every job of the `install` workflow passes, and each cause found is fixed where it starts, so the next red run points at a real defect.

## Done when
1. A pull request from branch `ci-green` has one run of workflow `install` in which `test (ubuntu-latest)`, `test (macos-latest)`, `test (windows-latest)` and `docker` all pass, and the worker has merged it into main (R1–R12, R19–R20).
2. The docker job's log shows the count of install scenarios it ran, and the count is above zero (R13–R15).
3. `test/run --only usage-guard` passes with the clock set to 11:50 PM ET, and `test/run --only run-agent` passes (R16–R18).
4. `plans/WORKER_NOTES.md` links the green run and lists, per cause in Facts, the commit that fixed it (R20).

## Facts
Research ran before round 1 (the folder has files and an EVAL; 4 researchers) and once more during round 1 (1 researcher, on three gaps); tier repo and external. All researched 2026-12-16, 6:51–6:57 PM ET.

- It is several separate breaks: `plans/research/ci-red-history.md`, "One break or several". Last green push run: d3bf827, Nov 29; Windows red on every push since Dec 9.
- Windows fails three tests and the run limit; the cause of each (W1–W4): `plans/research/ci-red-macos-windows.md`, "Windows, run 49929038489".
- macOS fails two tests, the run limit and the machine step's 20 min timeout (M1–M3): same file, "macOS, run 49903917873". In the latest run GitHub had no Mac runner; that is rerun, not fixed.
- Three Windows timing failures came once and went (15.3 s and 17.6 s against 15 s; an inner run 13 s against 10 s): same file, "Windows, run 49903917873".
- The fastbats fix that prints line 17 under bash 3.2.57 and 5.3, tested in a `bash:3.2` container: `plans/research/ci-red-gaps.md`, "The fix that printed 17 under both".
- `install.sh` writes `projects` and `repo` in MSYS form on Windows, three readers cannot resolve it, and no test checks it: same file, "Windows paths in `~/.claude/claude-config.json`". No doc says the assistant runs on native Windows: same file.
- `TEST_MAX_RUN_S` is documented as the change-run limit, and no test pins it: same file, "What `TEST_MAX_RUN_S` limits".
- The weekly job's three flaky tests with cause and fix (a, b, c): `plans/research/ci-red-weekly-repeat.md`, "Cause (a)" to "Fixes, ranked".
- The docker job has run no install scenario since Dec 6, and failed once on a Docker Hub 429: `plans/research/ci-red-linux-docker.md`.
- Job logs: `gh run view --log-failed` returned 0 lines; `gh api repos/:owner/:repo/actions/jobs/<id>/logs` works.
- The last evaluation's unpushed commits are pushed (main and wiki equal their remotes): `ci-red-history.md`, "PR #5 and the remotes".
- Unverified: that `mirror.gcr.io` escapes Docker Hub's limit (no page found confirms it); R13 builds both outcomes.
- Unverified: whether the 16 install scenarios pass inside the container (none has run there since Dec 6); R15 builds both outcomes.
- Unverified: whether macOS still fails at 75f2879 (no runner; only 5 weekly-roundup files changed since the failing run); R6–R8 are built either way.

## Requirements
Parts from: "my CI on github is failing. I want it fixed."

A. The push jobs on Windows and macOS: serves done-check 1
1. (default) `test/run` applies the run limit to change runs only: the `|| [ -n "${TEST_MAX_RUN_S:-}" ]` clause at `test/run:675` goes, and the comment above it says so. `TEST_MAX_RUN_S` and its comment leave the workflow's `test/run quick` step.
2. (default) A new test, written first, pins R1: a change run over `TEST_MAX_RUN_S` prints `FAILED time: run took <n> s (limit <m> s)`; a `test/run quick` with the variable set prints no `FAILED time: run` line.
3. (default) `docs/test-speed.md:18` and `CHANGELOG.md:47` lose "macOS, Windows 30"; TESTING.md's lines on the limit stay true as written.
4. (default) The workflow's `test/run machine` step sets `TEST_JOBS` to `3` on macOS and `4` on Linux; `timeout-minutes: 20` stays.
5. (default) The Windows quick step's `TEST_MAX_TEST_S` is `30` (assumed: twice the old 15, over the 17.6 s seen); inner runs started through `suite` in `test/helpers/test-run.bash` get `TEST_MAX_RUN_S=60`, unless the test is about the limit.
6. (default) `test/quick/phone-screens.bats:91` counts lines without BSD `wc` padding, so line 93 compares `2 of 4`.
7. (default) `test/lib/fastbats` takes the three changes of `ci-red-gaps.md`, "The fix that printed 17 under both"; its output under bash 4 and later is byte-for-byte what it was.
8. (default) `test/quick/phone-md.bats:25` builds its expected `<base href>` from `pwd -W` on Windows and `pwd -P` elsewhere.
9. (default) `install.sh` writes `projects` and `repo` into `claude-config.json` through `cygpath -m` on Windows, unchanged elsewhere. `test/machine/install-windows.bats` gains a test, written first, that both values start with a drive letter and a colon.
10. (default) `test/quick/agent-prompts.bats:227` writes the root through `cygpath -m` on Windows.
11. (default) The projects-root test at `test/quick/assistant.bats:85-94` skips on Windows with the reason "needs tmux, which Windows Git Bash lacks"; `assistant/mcp/server.py` is unchanged (assumed: the assistant is not a native-Windows feature).
12. (default) A failure not listed in Facts that shows in a run of `ci-green` is fixed at its cause, and never by a skip without a reason or a raised limit without a measured time; WORKER_NOTES.md names its test, cause and commit.

B. The docker job: serves done-check 2
13. (default) `bin/release/docker-image.sh:24` pulls `mirror.gcr.io/library/ubuntu:24.04`; the build at line 34 is tried up to 3 times, 20 s apart. If the mirror pull fails: the next try builds from `ubuntu:24.04`; else: the mirror image is used.
14. (default) Line 37 runs `test/machine/install-*.bats`; `docker run` at line 36 gets `--init`.
15. (default) `test/docker/install.bats` fails when the container's output holds no `ok` line that is not a skip, and prints `scenarios run: <n>`. If a scenario fails in the container: a defect in `install.sh` or the test is fixed, and a scenario that needs what the container lacks skips there with its reason; else: no further change.

C. The weekly job's flaky tests: serves done-check 3
16. (default) `hooks/usage-guard/test.sh`: `N0` at line 368 and every other `date +%s` the suite adds minutes to (lines 157–174) are noon ET of `$DAY`. A test, written first, runs the suite with a stand-in `date` at 11:50 PM ET and fails before the change. The "It fails 4 cases between 11:40 PM and midnight ET" sentence leaves AGENTS.md.
17. (default) `skills/run-agent/scripts/jobs.py` `finish()` writes `done/<id>.json` and removes the job file before it appends the `jobs.log` line; a test, written first, reads the done file the moment the log line appears.
18. (default) `window_run_fires_at_its_time` in `test/machine/run-agent-schedule.bats` deletes `$T/sched.out` at its start.

D. Proving it on GitHub: serves done-checks 1 and 4
19. (user, "Worker merges when green") All commits go to branch `ci-green`, pushed with a pull request against main. The worker reads each run's failed jobs through the `gh api` call in Facts, fixes and pushes again. A Mac job that no runner picked up is rerun with `gh run rerun <id> --failed`.
20. (user, "One fully green run", "Worker merges when green") When one run has all four jobs passing, the worker merges the pull request with `gh pr merge --merge` and writes the run's URL and the per-cause commit list into WORKER_NOTES.md.
21. (default) `CHANGELOG.md` gets its lines under `## Unreleased`; ARCHITECTURE.md is changed only where a line it holds became untrue.

## Constraints
Bash, Python and bats as the repo has them; tests first, as TESTING.md says. Locally the worker runs plain `test/run` and `test/run --only <feature>` only; the docker tier and both other systems are proven by the pull request's runs. `settings.json` is not edited. One push per batch of fixes, because each run costs about 15 runner minutes per job.

## Acceptance criteria
- [ ] Done 1 / R1–R12, R19: the pull request's run page shows four passing jobs; `gh pr view` shows it merged.
- [ ] Done 1 / R1–R3: `grep -n TEST_MAX_RUN_S .github/workflows/install.yml` prints nothing; the new run-limit test is in `test/results/` output as passed.
- [ ] Done 1 / R7: `docker run --rm --init -v "$PWD/test":/w:ro -w /w bash:3.2 bash lib/fastbats fixtures/test-engine/cases.bats` prints `line 17` for the `false` case.
- [ ] Done 1 / R9: the Windows job's `test/run --only windows-install` step log shows the new test passing.
- [ ] Done 2 / R13–R15: the docker job's log holds `scenarios run: <n>` with n above 0.
- [ ] Done 3 / R16–R18: the last lines of `test/run --only usage-guard` and `test/run --only run-agent`; `grep -n "11:40" AGENTS.md` prints nothing.
- [ ] Done 4 / R20: WORKER_NOTES.md holds the run URL and one commit per cause.
