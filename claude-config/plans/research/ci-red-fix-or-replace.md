# CI red: per failing test, is the product wrong or the test

Answers: for each red CI test, whether non-test code is defective or the test is wrong, which tests catch a planted fault, which of the worker's uncommitted ci-green hunks only change a test, limit or skip, how this repo decides a test is worth keeping.

Researched 2026-12-16, 7:12–7:14 PM ET, by three researchers (tier repo). Nothing was run; files and CI logs were read.

## Verdict per failure

| Id | Test | Kind | What is wrong | Fix at the cause |
|---|---|---|---|---|
| W1 | `test/quick/agent-prompts.bats:222-245` (research pick reads `projects`) | product defect | `install.sh:706` writes `projects` and `repo` in MSYS form (`/c/...`); `planner-mcp/catalog.py:95-102` raises `NoCatalog`, `assistant/mcp/server.py:49-55` falls back to `~/files`, `agents/report-writer/cards.mjs:19-24` skips the folder | `install.sh` writes through `cygpath -m`; `catalog.py` and `cards.mjs` also turn a `/x/...` value into native form on Windows, so a hand-written config works and the test's line 227 stays as it is |
| W2 | `test/quick/assistant.bats:85-100` (projects root order) | disputed, see "W2" below | on Windows the module load fails `ModuleNotFoundError: launch`: `server.py:33-39` uses `os.path.expanduser("~")`, which Windows Python takes from USERPROFILE, not the test's HOME | either read HOME first in `server.py`, or skip on Windows because the assistant drives tmux |
| W3 | `test/quick/phone-md.bats:19-27` (`<base href>`) | test wrong | `local-tools/common/phone-shot.sh:37` writes `file:///C:/...`, the form a Windows browser resolves; the test expects the MSYS form, which would not resolve | replace the string compare: resolve `report/01.png` against the page's base href and check the file exists (catches "pictures not found" on every OS; the test was added with that fix, cabccb8) |
| M1 | `test/quick/phone-screens.bats:79-97` (screen continues as "Criteria (2)") | test wrong, worth keeping | padding comes from the test's own `wc -l` at line 91 under BSD `wc`; `md2screens.py:206` writes `2 of 4` correctly | count without padding; the test likely catches `test/faults/phone-pictures/screen-split-loses-answer.patch` |
| M2 | `test/quick/test-engine.bats:10-21` (fastbats agrees with bats) | product defect (runner) | `test/lib/fastbats:101` reports the `@test` line, not the failing line, under bash 3.2; every plain `test/run` on a stock Mac runs it (`test/run:339-342`, `:554`) | the three changes in `ci-red-gaps.md`, "The fix that printed 17 under both" |
| W4 | no test: `test/run:674-678` run limit | product defect (runner) | the limit applies whenever `TEST_MAX_RUN_S` is set; `install.yml:76` set 30 s on a tier that takes 135–193 s | limit applies to change runs only; the variable leaves the workflow |
| M3 | no test: macOS machine step, 20 min timeout | runner default | `test/run:337` defaults to 1 file at a time (17e8c9d, a rule for the user's machine); the step set no `TEST_JOBS` and printed `== machine (76 files, 1 at a time)` | `TEST_JOBS` in the workflow, or `test/run` defaults to the core count when `CI=true` |
| T-a | `test/quick/release-tools.bats:10-20` (faults refuses bad patches) | time, cause not measured | 15.3 s against 15 s on Windows; likely catches `test-runner/missed-fault-counted-caught.patch` | see "Windows timing" |
| T-b | `test/quick/test-run-release.bats:30-48` (release-only commands exit 2) | time, cause not measured | 17.6 s against 15 s on Windows | see "Windows timing" |
| T-c | `test/quick/test-run-features.bats:10-17` (features line) | limit hit in a test not about the limit | its inner change run took 13 s against the 10 s run limit; the assertion itself held | inner runs of tests not about the limit run without the run limit |
| F-a | `hooks/usage-guard/test.sh:368-375` through `test/machine/usage-guard-cases.bats` | test wrong, worth keeping | guard is right at midnight (`usage_guard.py:48-59,100-109`); the suite fixes `DAY` once and adds minutes to the real clock, so 11:40 PM–midnight calls land on the next day | `N0` is noon ET of `$DAY`; add a case where a confirmation crosses midnight, which no case checks today. The suite catches all 3 usage-guard faults |
| F-b | `test/machine/run-agent-schedule.bats:67-73` `window_run_fires_at_its_time` | test wrong, worth keeping | the helper is called twice and reuses `$T/sched.out`; `ra_id` matches the first call's line | delete the file at the helper's start. Carries `escape:3` and went red with the old fix removed |
| F-c | run-agent-env "a claude that fails to start is logged…" | product defect (small) | `jobs.py` `finish()` `:169-186` logs first, then writes `done/<id>.json`, then removes the job file; a `--jobs` call or a killed runner in the gap sees a log that says `failed` with the job still pending | write the done file and remove the job file before `log()`; the test then passes unchanged. It catches no planted fault but covers a user path |
| D | `test/docker/install.bats` | test checks nothing | `docker-image.sh:37` globs `test/quick/install-*.bats`; 04743f2 (Dec 6) moved the 16 scenarios to `test/machine/`; the test only checks for no `not ok`, so all-skipped passes. Catches no fault | replace: glob `test/machine/install-*.bats`, `--init`, assert scenarios run and passed is above zero |

Weekly run on Dec 14: 70 of 300 failed, 68 on F-a, 1 on F-b, 1 on F-c, nothing else. All three are now in `test/machine/`, which the weekly run no longer runs but every push does.

## W2

Two researchers read it differently. One: `server.py:33,39` reading `~` from USERPROFILE is the defect, and the skip's reason ("needs tmux") hides it. The other: `INSTALL.md:29` says native Windows installs agents, skills, settings, CLAUDE.md and the status line, and that tmux needs WSL; the assistant drives tmux (`server.py:8`), so it is no native-Windows feature and USERPROFILE is the right home for Claude Code's folder. Not settled: whether Git Bash hands HOME to native Python in Windows form.

## Windows timing

CI logs hold per-file seconds only. Windows quick tier, 193 s wall, `TEST_JOBS` 6: report-writer 112 s, release-tools 93 s, statusline 85 s, agent-prompts 61 s, test-run-features 60 s. Where a test's time goes is read from the code, not measured: `bin/release/faults` clones a scratch copy and starts an inner `test/run --only x` with bats; an inner change run does lint, features, records and `git status`, then bats on 2 files. AGENTS.md: bats costs about 2 s per skipped test on Windows.

## The worker's uncommitted hunks on ci-green

Nothing is committed or pushed: `ci-green` equals `main` (75f2879), no pull request, no runs. `plans/WORKER_NOTES.md` is about the earlier plan.

- Fix non-test code, can stay: `test/run` run limit (R1) and its docs (R3); `test/lib/fastbats` (R7, not run under bash 4+ here); `install.sh` `native()` plus the `--check` comparison at `:265` (R9); `bin/release/docker-image.sh` mirror, retries, `--init`, glob, one bats per file under `== <file>` (R13–R14); workflow `TEST_JOBS` 3 on macOS, 4 elsewhere for the machine step (R4).
- New tests that pin a fix, can stay: `test/machine/test-run-change.bats` "the run limit is for a change run…" (R2); `scn_windows` checks and the `install-windows.bats` test that both values start with a drive letter (R9); `test/docker/install.bats` `# scenarios run: <n>`, which counts files with a non-skip `ok`, not scenarios (R15).
- Repair a test that was itself wrong: `phone-screens.bats:91` (R6); `phone-md.bats:25` expected value from `pwd -W` (R8).
- Only a skip, a raised limit or a loosened assertion: `assistant.bats:86` Windows skip (R11); workflow Windows `TEST_MAX_TEST_S` 15 to 30 and `suite`'s `TEST_MAX_RUN_S=60` (R5); `agent-prompts.bats:227-247` root through `cygpath -m` and two assertions piped through `tr '\\' '/'` (R10).
- Not started: R12, R16, R17, R18, R19, R20; R21 has no new CHANGELOG line.

## How this repo decides a test is worth keeping

TESTING.md: a test earns its place when a planted fault turns it red (`bin/release/faults`; "a test that stays green when its feature is broken proves nothing"; per-test catches in `test/results/fault-catches.txt`), or it carries `escape:<id>` and went red with an old fix removed (`bin/release/redgreen.sh`), or it carries `standin:<id>` and is compared with the real tool in the machine tier. A feature whose last test is deleted fails the run. On those terms: F-a, F-b, M1 and T-a are kept; W3 guards a real old bug and gets a better assertion; F-c and W1 catch no planted fault but cover a user path; D meets none.

Unverified: which fault patches W1, W2, W3, M1, M2 and T-a catch (`bin/release/faults agent-prompts assistant phone-pictures test-runner --release` was not run: release-only, loads the machine).
