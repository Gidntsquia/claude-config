# Spec: Make GitHub CI green by fixing what each red test trips on, not the test; tests that catch nothing are replaced or removed; a real WSL job is added

## Ask
First message of this session: "modify the plan. Instead of changing the tests, I want to fix the underlying issues that the tests have an issue with. If they don't actually catch any issues and are just red, remove the tests or replace them with better ones"

The plan it modifies (`plans/archive/PLAN-2026-12-16-ci-green-every-job.md`): "my CI on github is failing. I want it fixed. Investigate"; what the fix is for: "Green and trustworthy (Recommended)"; how the worker pushes: "Worker merges when green".

- A test that has its own bug but does catch real bugs: "Repair it, keep it (Recommended)".
- The assistant's projects-root test on the Git Bash Windows job: "Fix it", then "Fix the home lookup (Recommended)".
- The Windows job, typed: "I misremembered; we do have a windows only run, but I forget how we implemented it." (His earlier "The 'windows' run is the one that runs on Tmux via WSL. That must work" is withdrawn by this.)
- The three Windows tests over their time limits: "Make the runner faster (Recommended)".
- How the user tells it is right: "One fully green run (Recommended)", "No limits raised, no new skips".
- Typed after the plan was written: "There should be a WSL test too". What the WSL job runs: "Tests plus real-WSL checks (Recommended)". Must it pass before the merge: "Yes, five green jobs (Recommended)".

Open: `INSTALL.md:29` and `wiki/Setting-Up-WSL.md:11` disagree on whether native Windows gets the status line — planner's default: not touched.
Open: Node 20 warnings on `actions/checkout@v4` and `astral-sh/setup-uv@v5`; pull request #5; a manual start of the weekly job — planner's default: not in this plan, as before.

## What to build
"modify the plan. Instead of changing the tests, I want to fix the underlying issues that the tests have an issue with. If they don't actually catch any issues and are just red, remove the tests or replace them with better ones": every job of the `install` workflow passes because the code each red test trips on is fixed, with no limit raised and no skip added, a test that catches nothing is replaced or removed, and a new job runs the tests inside real WSL.

## Done when
1. A pull request from `ci-green` has one `install` run in which `test (ubuntu-latest)`, `test (macos-latest)`, `test (windows-latest)`, `docker` and `wsl` all pass, and the worker has merged it (R1–R22).
2. `git diff main...ci-green` adds no `skip` line, no `# not on Windows` line and no larger `TEST_MAX_*` value; the two Windows-red tests in `test/quick/agent-prompts.bats` and `test/quick/assistant.bats` are unchanged from main and pass on Windows (R1–R3, R8, R17).
3. The docker job's log shows `scenarios run: <n>` with n above zero (R10).
4. `test/run --only usage-guard` passes with the clock at 11:50 PM ET, and `test/run --only run-agent` passes with `run-agent-env.bats` unchanged (R7, R13, R14).
5. The `wsl` job's log shows the quick and machine tiers ending `PASS <n> tests` inside WSL, and the four real-WSL checks of R22 (R20–R22).

## Facts
Research ran before round 1 (the folder has files; 3 researchers) and once after round 2 (2 researchers, on the user's question about the Windows job); tier repo. All 2026-12-16, 7:12–7:20 PM ET.

- Per red item, whether the product or the test is wrong, and the fix at the cause: `plans/research/ci-red-fix-or-replace.md`, "Verdict per failure" (ids W1–W4, M1–M3, T-a–T-c, F-a–F-c, D).
- The worker's uncommitted changes on `ci-green`, hunk by hunk; nothing is committed or pushed and `ci-green` equals main: same file, "The worker's uncommitted hunks on ci-green".
- How this repo decides a test is worth keeping (planted faults, `escape:` tags, `test/results/fault-catches.txt`): same file, last heading.
- The Windows job is Git Bash with no tmux and no WSL, and is the only check of the native install INSTALL.md offers: `plans/research/ci-windows-job-and-wsl.md`, "The Windows job".
- A WSL2 job on `windows-latest` through `Vampire/setup-wsl@v7`, its inputs, cost (72–172 s setup) and the clone-into-`$HOME` pattern: same file, "A real WSL job on a GitHub Windows machine".
- No job runs real WSL today; the Windows-side calls are tested against stand-ins only: same file, "How WSL is tested".
- Windows per-file seconds, and that no per-step time exists: `ci-red-fix-or-replace.md`, "Windows timing".
- Earlier causes and fixes still in force: `plans/research/ci-red-gaps.md` (fastbats, paths), `ci-red-weekly-repeat.md`, `ci-red-linux-docker.md`, `ci-red-macos-windows.md`.
- Job logs: `gh run view --log-failed` returned 0 lines; `gh api repos/:owner/:repo/actions/jobs/<id>/logs` works.
- Unverified: whether Git Bash hands `HOME` to Windows Python as a folder Python can open (no call made); R3 builds both outcomes.
- Unverified: where the seconds of T-a, T-b and T-c go on Windows (logs hold whole files only); R8 builds both outcomes.
- Unverified: why the worker piped `catalog.py` output through `tr '\\' '/'` (read from the diff, not run); R2 builds both outcomes.
- Unverified: whether `powershell.exe` answers from inside WSL on a GitHub machine (no source found either way); R22 builds both outcomes.
- Unverified: that `mirror.gcr.io` escapes Docker Hub's limit, and whether the 16 install scenarios pass in the container; R9 and R10 build both outcomes.

## Requirements
Parts from: "Instead of changing the tests, I want to fix the underlying issues that the tests have an issue with. If they don't actually catch any issues and are just red, remove the tests or replace them with better ones"

Hunks named "stays" are the worker's uncommitted ones; "withdrawn" hunks are reverted with `git checkout -- <file>` or by hand where a file holds both kinds.

A. The underlying issues: serves done-checks 1, 2 and 4
1. (default, W1) `install.sh` writes `projects` and `repo` through `cygpath -m` on Windows; the `native()` and `--check` hunks and the new `install-windows.bats` test stay.
2. (default, W1) `planner-mcp/catalog.py`, `assistant/mcp/server.py` `_files_root` and `agents/report-writer/cards.mjs`: on Windows, a `projects` value that starts with `/` and is no folder is passed through `cygpath -m` when `cygpath` is on PATH. The `agent-prompts.bats` hunks are withdrawn. If that test then fails on backslashes: `catalog.py` prints paths with forward slashes; else: no further change.
3. (user, "Fix the home lookup") `assistant/mcp/server.py:33-39` takes home from `HOME` when it is set and a folder, else from `os.path.expanduser("~")`. If `HOME` reaches Python in a form it cannot open: it goes through R2's `cygpath -m` step first. The `assistant.bats` skip hunk is withdrawn.
4. (default, M2) `test/lib/fastbats` takes the three changes of `ci-red-gaps.md`, "The fix that printed 17 under both"; the hunk stays.
5. (default, W4) `test/run` applies the run limit to change runs only; `TEST_MAX_RUN_S` leaves the workflow; the `test/run`, docs and `test-run-change.bats` hunks stay.
6. (default, M3) The workflow's `test/run machine` step sets `TEST_JOBS` 3 on macOS and 4 on Linux; the hunk stays.
7. (default, F-c) `skills/run-agent/scripts/jobs.py` `finish()` writes `done/<id>.json` and removes the job file before it calls `log()`. A test, written first, reads the done file the moment the log line appears.
8. (user, "Make the runner faster") The workflow's Windows `TEST_MAX_TEST_S: 30` hunk and `suite`'s `TEST_MAX_RUN_S=60` hunk are withdrawn. `test/run` with `TEST_TIMING=1` prints one `time: <step> <ms>` line per step (lint, features, records, picking, each file); the Windows quick step sets it. The step with the most milliseconds inside T-a, T-b and T-c is cut first, then the next, until all three pass at 15 s and 10 s on Windows. If one is still over after the runner's steps are cut: that test is split so each new test starts one inner `test/run`, asserting what it asserted; else: the tests are unchanged.

B. Tests that catch nothing: serves done-checks 1 and 3
9. (default, D) `bin/release/docker-image.sh` hunks stay: mirror pull, 3 tries 20 s apart, `--init`, `test/machine/install-*.bats`. If the mirror pull fails: the next try builds from `ubuntu:24.04`; else: the mirror image is used.
10. (default, D) `test/docker/install.bats` is the replacement: it prints `scenarios run: <n>`, n being the `ok` lines that are no skip, and fails at zero. If a scenario fails in the container: the defect in `install.sh` is fixed, or the image gains the package it lacks; else: no further change.
11. (default, W3) `test/quick/phone-md.bats:25`: the string compare is replaced by a check that `report/01.png`, resolved against the page's `<base href>`, is an existing file. The `pwd -W` hunk is replaced by this.
12. (user's rule) Any other red test where the code is right: when `test/results/fault-catches.txt` lists no fault it catches and it carries no `escape:` tag, it is replaced by a test of the same behaviour or, with another test of its feature left, removed.

C. Tests with their own bug that catch real bugs: serves done-checks 1 and 4
13. (user, "Repair it, keep it"; F-a) `hooks/usage-guard/test.sh`: `N0` at line 368 is noon ET of `$DAY`. One new case sends a confirmation that crosses midnight. A test, written first, runs the suite with a stand-in `date` at 11:50 PM ET. The "fails 4 cases between 11:40 PM and midnight ET" sentence leaves AGENTS.md.
14. (user, "Repair it, keep it"; F-b) `window_run_fires_at_its_time` in `test/machine/run-agent-schedule.bats` deletes `$T/sched.out` at its start.
15. (user, "Repair it, keep it"; M1) `test/quick/phone-screens.bats:91` counts without BSD `wc` padding; the hunk stays.

D. Proving it on GitHub: serves done-checks 1 and 2
16. (user, "Worker merges when green") Commits go to `ci-green`, pushed with a pull request against main. The worker reads failed jobs through the `gh api` call in Facts, fixes and pushes again; a Mac job no runner picked up is rerun with `gh run rerun <id> --failed`. With all five jobs passing in one run, the worker merges with `gh pr merge --merge`.
17. (user, "No limits raised, no new skips") A failure not listed in Facts is fixed in the code it trips on, else handled by R12; no skip is added and no limit raised.
18. (default) `plans/WORKER_NOTES.md` holds the green run's URL and, per id in Facts, one line: code fixed, test repaired, replaced or removed, with its commit.
19. (default) `CHANGELOG.md` gets its lines under `## Unreleased`; ARCHITECTURE.md changes only where a line became untrue.

E. The WSL job: serves done-checks 1 and 5
20. (user, "There should be a WSL test too") The workflow gains job `wsl` on `windows-latest`: `Vampire/setup-wsl@v7` with `distribution: Ubuntu-24.04`, WSL2, `additional-packages: tmux python3 git bats curl`, and `timeout-minutes: 10` on that step. The commit under test is cloned into `$HOME` inside WSL and the steps run as a non-root user with `shell: wsl-bash {0}`; values reach them through `env:`.
21. (user, "Tests plus real-WSL checks") Inside WSL the job installs what the ubuntu leg installs, then runs `test/run quick` and `test/run machine` with `CI=true` and `TEST_JOBS: 4`. A failure there is handled by R17.
22. (user, "Tests plus real-WSL checks") `test/run wsl` is a new release-only tier like `docker`, running `test/wsl/*.bats`; the job runs it with `--release`. `test/wsl/real.bats`, feature `wsl-real` in `test/features.txt`, checks: `./install.sh --no-terminal` in a scratch home, with `CLAUDE_CONFIG_INSTALL_OS` unset, links `local-tools/wsl/win.sh`; `/mnt/c` is a folder; `wslpath -w "$HOME"` prints a path starting `\\wsl`; `powershell.exe -NoProfile -Command '$PSVersionTable.PSVersion.Major'` prints a number. If `powershell.exe` cannot start there: that check prints `# powershell.exe: not available on this machine` and passes (the user's choice); else: it asserts the number.

## Constraints
Bash, Python and bats as the repo has them; tests first, as TESTING.md says. Locally the worker runs plain `test/run` and `test/run --only <feature>` only; Windows, macOS, docker and WSL are proven by the pull request's runs. `settings.json` is not edited. One push per batch of fixes.

## Acceptance criteria
- [ ] Done 1 / R1–R22: the pull request's run page shows five passing jobs; `gh pr view` shows it merged.
- [ ] Done 2 / R2, R3: `git diff main...ci-green -- test/quick/agent-prompts.bats test/quick/assistant.bats` shows no change to the two tests; both show `ok` in the Windows job's log.
- [ ] Done 2 / R8, R17: `git diff main...ci-green | grep -E '^\+.*(skip |# not on Windows|TEST_MAX_)'` shows no new skip and no larger limit; the Windows log holds `time:` lines.
- [ ] Done 2 / R5: `grep -n TEST_MAX_RUN_S .github/workflows/install.yml` prints nothing.
- [ ] Done 1 / R4: `docker run --rm --init -v "$PWD/test":/w:ro -w /w bash:3.2 bash lib/fastbats fixtures/test-engine/cases.bats` prints `line 17` for the `false` case.
- [ ] Done 3 / R9–R10: the docker job's log holds `scenarios run: <n>`, n above 0.
- [ ] Done 4 / R7, R13, R14: the last lines of `test/run --only usage-guard` and `test/run --only run-agent`; `grep -n "11:40" AGENTS.md` prints nothing.
- [ ] Done 5 / R20–R22: the `wsl` job's log holds two `PASS <n> tests` lines from inside WSL and four `ok` lines from `test/wsl/real.bats`, or three plus the `not available` line.
- [ ] R11: the phone-md test fails when `phone-shot.sh:37` writes a wrong base href.
- [ ] R18: WORKER_NOTES.md holds the run URL and one line per id.

## Amendments
- 2026-12-16 "One of the jobs is flaky. A flaky test is a failing run. I want it fixed. Use a low fable worker"
  - [ ] The flaky job is named in `plans/WORKER_NOTES.md` with the test or step that fails only sometimes and its cause, and that cause is fixed in the code it trips on (no retry, skip or raised limit).
  - [ ] Three `install` runs on the same commit after the fix each pass all five jobs (ubuntu, macos, windows, docker, wsl); their URLs are in `plans/WORKER_NOTES.md`.
- 2026-12-17 "Option 1, fable on low. I've done other work on this branch; let it be, I want it merged along with this work"
  - [ ] The commits on `ci-green` that are not this plan's work (the phone-shot card kind, its picture tests, the evaluator instruction changes) stay on the branch unchanged in intent, are pushed, and go into main in the same merge as this work.
    Replaces: Done 2's "no `skip` line" for the one `skip "no tmux"` line in `test/machine/phone-screens.bats` that came with that work.
