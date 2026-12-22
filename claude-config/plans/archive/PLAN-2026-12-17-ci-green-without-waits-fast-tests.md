# Spec: Finish the CI-green merge without the waits, then make the local test run and the CI verdict fast

## Ask
First message: "Fixing the flaky test is revealing a larger issue--the testing suite takes way too long, especially since we have it blocking commits until they pass. Investigate how much time was spent simply waiting in these worker sessions"

- What the plan builds from the findings, typed: "Cut all waits. This is inefficient"
- Where macOS runs, typed: "Keep as is, but it must be much faster. Further, while testing, we shouldn’t wait for the whole suite every time—we should first test the smallest amount we can and then do the rest later once it’s solved. I want the main focus of this to be completing the original aim in a time efficient manner"
- The local run, typed: "The testing suite needs to be rethunk; our tests should not take that long. Best would be under a second. However, I also don’t like the hard cap; it’s simply lead to more headaches than anything"
- How the user tells it is right, typed: "CI and test suite in general finish in a timely manner"
- Is "the original aim" the open CI work (five green jobs, flaky macOS job fixed, branch merged): "Both, in one plan"
- How macOS gets faster, typed: "I set the goal, you decide on approach". The no-runner case and the commit rule: "See previous". Standing instruction: approach is the planner's; the goals above are the user's.

Carried from the plan this replaces (`plans/archive/PLAN-2026-12-17-ci-green-fix-causes-wsl-job.md`) and its eval, still unmet:
- "Green and trustworthy", "Worker merges when green", "No limits raised, no new skips" (for tests in CI).
- "One of the jobs is flaky. A flaky test is a failing run. I want it fixed. Use a low fable worker"
- "Option 1, fable on low. I've done other work on this branch; let it be, I want it merged along with this work"

Open: the earlier amendment ruled out a retry, and the flaky job's cause is GitHub's — planner's default: R2, a rerun only of a Mac job that ran no step, the run red until it passes.
Open: what "timely" is in numbers — planner's default: the numbers in Done 2 and Done 3.
Open: Node 20 warnings; `INSTALL.md:29` against the wiki — planner's default: not touched, as before.

## What to build
"Fixing the flaky test is revealing a larger issue--the testing suite takes way too long, especially since we have it blocking commits until they pass. Investigate how much time was spent simply waiting in these worker sessions": the open CI work is merged without sessions sitting on CI, and the tests are reworked so a change run takes about a second, never fails on time, and a pull request's first verdict comes in minutes, "CI and test suite in general finish in a timely manner".

## Done when
1. Pull request #8 has one `install` run with ubuntu, macos, windows, docker and wsl passing, it is merged into main with the other session's commits, and three runs of one commit are green (R1–R5).
2. On an idle machine, plain `test/run` on a clean tree run twice ends `PASS` in under 1 s the second time; after a one-line edit in one feature it ends in under 2 s; no local run fails on time (R6–R12).
3. A pull-request run shows a `machine: touched` step finished within 5 min of the job's start on ubuntu, macos and wsl, and the whole macOS job under 10 min (13.6 today) (R13–R18).
4. A Mac job cancelled before any step is rerun with nobody typing, and its run is red until the Mac tests ran and passed (R2).

## Facts
Research ran before round 1 (the folder has files and an eval; 3 researchers) and after round 1 (2 researchers, on the macOS job and the local seconds); tier repo and external. All 2026-12-17, 4:47–5:13 PM ET.

- The investigation's answer: of 572 min in the five CI worker sessions, 307 were waiting (CI 257, local tests 46, sleeps 5) and 40 were work; about 84 min were avoidable: `plans/research/test-wait-worker-sessions.md`, "Totals" and "Avoidable waits".
- Nothing refuses a commit by machine; the block is `.claude/CLAUDE.md:23-26`, and 11 of 35 commits went over 10 s: `plans/research/test-wait-commit-gate.md`, "What blocking commits is".
- A CI verdict is 15 min at the median, macOS ends last in 22 of 23 runs, other jobs end by 7 min: `plans/research/test-wait-ci-runs.md`, "Per job".
- The macOS machine step is 2108 file-seconds on 3 slots; 522 s exist only on macOS; six autopilot files (440 s) hold no OS-specific code: `plans/research/test-wait-macos-job.md`, "Files that hold no OS-specific code".
- The no-runner cancel is GitHub's Mac shortage until January or February; a rerun of that job is the one option that hides nothing: same file, "The no-runner cancel".
- Quick tier: 278 tests, 25.7 s; core 1.58 s; cost is process starts, not sleeps; where every limit lives: `plans/research/test-wait-local-seconds.md`, "Seconds per quick file", "Where the limits live".
- `skills/run-agent/scripts/runner.sh:109-118` sleeps 1 s a poll and 2 s to confirm, with no override: same file, "The two 5-minute features".
- Ruled out before, not to be built: same file, last heading.
- Pull request #8 is open at 8b01c2f; its newest run 50162671696 is red only because the Mac job got no runner (`gh pr view 8`, 6:44 PM ET).
- Not probed (planner's knowledge of GitHub): a `workflow_run` workflow starts only once its file is on the default branch; R2 builds both outcomes.
- Unverified: per-test seconds inside the macOS picture files (CI prints none); R17 builds both outcomes.
- Unverified: which python the macOS machine step runs; R16 keeps one autopilot file on macOS for that reason.

## Requirements
Parts from: "Fixing the flaky test is revealing a larger issue--the testing suite takes way too long, especially since we have it blocking commits until they pass. Investigate how much time was spent simply waiting in these worker sessions"

Order of work: group A on `ci-green` first and merged; groups B and C on a new branch `test-speed` with its own pull request, merged by the same rule as R1.

A. Fixing the flaky test, the open CI work: serves done-checks 1 and 4
1. (user, "Worker merges when green") Work goes to `ci-green`, pull request #8. With five jobs passing in one run the worker runs `gh pr merge 8 --merge`. The other session's commits stay as they are; their one `skip "no tmux"` line is allowed.
2. (default; replaces the earlier "no retry" for this case only) New `.github/workflows/rerun-mac.yml`, on `workflow_run` of `install` ending failed or cancelled: every job whose name holds `macos`, whose conclusion is `cancelled` and whose `steps` list is empty gets `gh run rerun <run id> --failed`, up to attempt 4. A job that ran a step is never rerun. If the file is not yet on main: the worker applies the same rule by hand; else: the workflow does.
3. (user, amendment 2026-12-16) Three `install` runs of the commit that merges each pass all five jobs, a rerun under R2 counting as the same run; their URLs go in `plans/WORKER_NOTES.md`, with the flaky job named as the Mac no-runner cancel and R2 as its fix.
4. (default, from "Avoidable waits") While waiting on a run the worker reads job results as they end, acts on the first failed job that ran a step, never reruns such a job unchanged, and before each push runs plain `test/run` and every changed `test/machine/*.bats` file alone.
5. (user, "No limits raised, no new skips") A red CI test is fixed in the code it trips on; no CI limit grows.

B. The testing suite, blocking commits: serves done-check 2
6. (user, "I also don’t like the hard cap") No local run fails on time. The run-limit failure (`test/run:688-690`) is removed; over-limit tests and files print `slow: <name> <s> s` locally and fail only with `CI=true`. Every run ends its report with `time: <n.n> s; slowest: <file> <s>, <file> <s>, <file> <s>` above the `PASS`/`FAIL` line.
7. (default) Growth is stopped in CI: `test/budget.txt` holds the Linux quick tier's seconds, set to twice the file-seconds of the first green ubuntu run after R10, rounded up to 10; the ubuntu quick step fails above it.
8. (user, "first test the smallest amount we can") `test/run --test "<words>"` runs only the tests whose name holds the words, in under 0.5 s for one test; `test/lib/fastbats` gains the name filter.
9. (user, "Best would be under a second") Result cache for change runs: a quick file is not started when the hash of its inputs equals a stored pass. Inputs: the test file, `test/run`, `test/lib/`, `test/helpers/`, `test/fixtures/`, and every file under the prefixes of the file's features. The run prints `cached: <n> files`; `TEST_CACHE=0`, `CI=true` and `--release` never use it. The check adds under 0.2 s.
10. (default) `test/quick/restore-sessions.bats`, `report-writer.bats` and `helper.bats` each run in under 1 s idle with the same test names and assertions, by one long-lived process per file in place of one start per call.
11. (default) A change run starts changed test files first, then the touched features' files fastest first, then core.
12. (default) `.claude/CLAUDE.md` "Every change", `TESTING.md`, `AGENTS.md:29`, `ARCHITECTURE.md:42` and `docs/test-speed.md` say: `test/run --test` while fixing; plain `test/run` before a commit; changed machine files before a push; `left out` features are CI's. The tests that assert the 10 s cap assert R6 instead.

C. Time spent simply waiting, the CI verdict: serves done-check 3
13. (user, "do the rest later once it’s solved") `test/run machine --release --touched <base>` runs the machine files of features whose prefixes match `git diff --name-only <base>...HEAD`; `--untouched <base>` runs the others. A diff touching `test/run`, `test/lib/`, `test/helpers/` or `.github/` makes every file touched.
14. (user, "Keep as is, but it must be much faster") On pull requests the ubuntu, macos and wsl jobs run step `machine: touched`, then step `machine: rest`; on push to main one full step. Every file still runs before a merge.
15. (default) Machine steps start only when the quick step passed.
16. (default) A test file with the line `# linux only: <why>` is left out off Linux, and the run prints `left to Linux: <n> files`. It goes on `autopilot-report`, `-run`, `-recover`, `-findings` and `-phases`; `autopilot-directions` stays on macOS.
17. (default) The macOS machine step prints seconds per test for `autopilot.bats`, `evaluator-phone.bats`, `phone-screens.bats` and `phone-cuts.bats`. If Firefox starts are over half of a file's seconds: that file takes its pictures with one Firefox start; else: the file is unchanged.
18. (default) `runner.sh` reads `RUN_AGENT_POLL_S` (default 1) and `RUN_AGENT_CONFIRM_S` (default 2); the run-agent test helper sets 0.1 and 0.2. `autopilot-report.bats` and `autopilot-run.bats` build their run once in `setup_file` for tests that only read it.
19. (default) `agents/worker.md` gains R4's waiting rule in three lines; the wiki steps in `AGENTS.md` follow.

also, built after the above: `bin/release/session-waits <log>...` printing the per-session table of `test-wait-worker-sessions.md`; a cache for `brew install tmux` and bats in CI; the stale numbers named in `test-wait-ci-runs.md` and `test-wait-macos-job.md` corrected; `CHANGELOG.md` and `ARCHITECTURE.md` lines.

## Constraints
Bash, Python and bats as the repo has them; a test first for each runner change, as `TESTING.md` says. Fable worker on low effort, as the user said. `TEST_JOBS` stays 1 locally. `settings.json` and the usage guard's files are not edited. Windows, macOS, docker and WSL are proven by pull-request runs. Nothing under "Ruled out before" is built.

## Acceptance criteria
- [ ] Done 1 / R1, R3: `gh pr view 8` shows merged; `plans/WORKER_NOTES.md` holds three run URLs of one commit, each with five passing jobs.
- [ ] Done 4 / R2: a run whose Mac job had zero steps shows a second attempt started by `rerun-mac`, or, before the file is on main, the worker's `gh run rerun` in the notes; no job that ran a step has a second attempt.
- [ ] Done 1 / R5: `git diff main...HEAD -- .github` raises no `TEST_MAX_*` value.
- [ ] Done 2 / R6: `TEST_MAX_RUN_S=0 test/run` ends `PASS`; its output holds a `time:` line.
- [ ] Done 2 / R8, R9: `time test/run` twice on a clean tree, the second under 1 s with a `cached:` line; `time test/run --test "<one name>"` under 0.5 s; after editing a file under one feature's prefix, that feature's files run again.
- [ ] Done 2 / R10: `bash test/lib/fastbats <file>` under 1 s for each of the three files, test count unchanged.
- [ ] Done 2 / R7, R12: the ubuntu log shows the budget check; `grep -n "limit 10 s" .claude/CLAUDE.md TESTING.md` prints nothing.
- [ ] Done 3 / R13–R15: a pull-request run's macOS, ubuntu and wsl jobs show `machine: touched` and `machine: rest`; the first ends within 5 min of the job's start.
- [ ] Done 3 / R16–R18: the macOS job of a green run is under 10 min; its log holds `left to Linux: 5 files`; `test/run --only run-agent` passes locally.
- [ ] R19: `helper-mcp/check-wiki-quotes` passes.
