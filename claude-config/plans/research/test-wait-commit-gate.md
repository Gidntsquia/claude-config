# What blocks a commit here, what a change run costs, and gates that do not make the author wait

Answers: what blocks commits until tests pass, is there a git hook, how long plain test/run takes per commit, which commits went over 10 s, time-boxed gate, result cache by content hash, gate at push instead of commit, which test-speed ideas were built.

Researched 2026-12-17, 4:47–4:49 PM ET, branch `ci-green` at 8b01c2f. Recorded times come from `test/results/file-ms.txt` (written 4:32 PM ET), which ran about 1.8 times slower than an idle run (core files: 3.05 s recorded, 1.85 s fresh in a clean worktree).

## What "blocking commits" is

Nothing refuses a `git commit` by machine. `.git/hooks/` holds only samples, `core.hooksPath` is unset, `hooks/usage-guard/usage_guard.py` never looks at `git commit` or `test/run`, and the Bash hooks in `settings.json:94-157` only count launches. CI starts on `push` to main and on `pull_request` (`.github/workflows/install.yml:7-9`). The block is instructions the sessions follow:

- `.claude/CLAUDE.md:23-26`: "Plain `test/run` is the one command a change runs … a change is done when it ends `PASS <n> tests`. It fails over 10 s … when it prints `left out: ... test/run --only <feature>`, run that too."
- `plans/PLAN.md:73` (R16): "With all five jobs passing in one run, the worker merges with `gh pr merge --merge`"; `:101`: "Three `install` runs on the same commit after the fix each pass all five jobs"; `:84`: "One push per batch of fixes".
- `agents/worker.md` names no test command and no CI wait; `:108` only says to run the scenes a change can have broken. Its usage-limit handoff commits with no test run (`:155-165`).
- `agents/evaluator.md:194`: "watch the run the push started: `gh run watch <run id> --exit-status`"; `:196` stops at a failed CI run; `:50` does not rerun a suite recorded as passed that took over 60 s.

## What a change run is

- Plain `test/run` is a change run when the tier is quick, there is no `--release` and `CI` is not true (`test/run:70-71`).
- Changed paths come from `git status --porcelain --untracked-files=all`, the user's untracked files included (`:241-246`); a feature is touched when a path starts with a prefix in column 3 of `test/features.txt` (`:247-261`).
- The run holds the `# core` quick files, the quick files of touched features and any changed quick file (`:262-288`).
- `left out: <n> heavy tests of <id>: test/run --only <id>` is printed at `:307`.
- The limit is `MAX_RUN_S="${TEST_MAX_RUN_S:-10}"` (`:346`), checked for change runs only (`:688-692`); over it the run adds `FAILED time: run took <n> s (limit 10 s)` and ends FAIL.
- Files run one at a time (`TEST_JOBS` default 1, `:338`) under `test/lib/fastbats` (`:564`).

## Local seconds today

- Core floor: 1.85 s wall, 8 files, 32 tests (fresh run, clean worktree of HEAD).
- Quick tier: 33.9 s for 35 files and 261 tests (`docs/test-speed.md:494`, 2026-12-16); `file-ms.txt` holds 26 of the 35 files, summing 35.9 s.
- Ten slowest recorded quick files: report-writer 4.7 s, assistant 3.2, test-run 3.1, helper 2.9, phone-screens 2.7, run-agent-times 2.1, run-agent-dirs 2.1, release-tools 2.0, statusline 2.0, agent-prompts 1.9.
- `test/run --only <feature>`, summed recorded file times: autopilot 343.8 s, run-agent 338.2 s, phone-pictures 71.9 s, test-runner 47.7 s, judge-loop 29.5 s.
- Machine tier: 849 s over 48 of 76 files (partial). Full-tier records are old: macOS 603 tests in 23 min (2026-11-29), Ubuntu 796 tests in 60 min (2026-11-27).
- `test/results/test-times.txt` holds only the last run's tests; no per-test record of the whole quick tier exists.

## The commits of 2026-12-16 and 2026-12-17

35 commits on `ci-green`. Median per commit: 1 feature touched, 9 quick files picked, 6.2 s of recorded file time. 11 of 35 would have gone over 10 s (recorded file sum plus about 1 s of runner):

- Seven that touched `test/run`, `test/lib/` or `test/features.txt` (14–15 files, 11.9–12.1 s): 2bf5135, 6e627b7, ec6fa3d, ff806f0, 17e8c9d, 43f9364, cccdb16.
- ebcaae0 (4 features, 13 files, 11.5 s), 031477b (17 files, 17.4 s), 255f368 (8 features, 11 files, 12.9 s), 75f2879 (report-writer ledger, 9.7 s plus runner).

At idle some of these may pass, since the recorded times ran about 1.8 times idle.

## Change runs that fail on time alone

- `AGENTS.md:43`: `agents/evals/report-writer/ledger.jsonl` modified pulls in `test/quick/report-writer.bats` (13 s).
- `plans/WORKER_NOTES.md:38`: 24 s, 12 features touched, 146 tests passed, only the 10 s line failed.
- `plans/WORKER_NOTES.md:82`: 85 tests pass, `FAILED time: run took 13 s (limit 10 s)`.
- `CHANGELOG.md:54`: a change under `local-tools/` took 21 s with Deadlock open.
- `docs/test-speed.md:467, 471-472`: a busy machine pushes a change run over 10 s; a three-feature change ran 11–13 s on 4 CPUs.

## Earlier speedups: built and not built

Built: change run picked by path prefix; the 10 s, 5 s and 60 s limits; slow tests in `test/machine/`; the guard suite in one python process; `AUTOPILOT_POLL` waits; one tmux server per file; 66 duplicate tests deleted; `--release` for release tiers; slowest file first; fastbats (60.6 s to 33.9 s); run limit for change runs only (6e627b7); pytest out of the change run.

Not built: a CI dependency cache (about 34 s a job); a result cache keyed by content hash; `TEST_JOBS` equal to cores (the user set it back to 1).

## Gates that do not make the author wait, ranked for this repo

1. Run only what the change touches. Built. The full run still happens before a merge.
2. A time-boxed gate: core files, then touched files until about 9 s; the rest named on a `deferred:` line and run at push or in CI. One place in `test/run` (`:688-692` and the file loop).
3. A result cache keyed by a content hash of each test file plus the files its feature's prefixes cover (and `test/helpers/`, fixtures); a file that passed on the same inputs is skipped. Risk: a missed input.
4. Gate at push, not commit: here that is a wording change in `.claude/CLAUDE.md`, since the commit gate is an instruction.
5. A background run that reports later: fits poorly, an agent session may never read it.
6. A merge queue: too much for a one-person repo.

Sources: Thoughtworks "pre-commit: don't git hooked"; Fowler "The rise of test impact analysis"; GitLab test intelligence handbook; Bazel, Nx and Turborepo test caching docs; `plans/research/test-speed.md`, `test-speed-10s.md`, `ci-red-gaps.md`; `docs/test-speed.md`.

## The smallest change that keeps every one of those commits under 10 s

- Moving `test/quick/test-run.bats` (3.1 s) and `test/quick/report-writer.bats` (4.7 s) to `test/machine/` fixes 9 of the 11; ebcaae0 and 031477b stay over.
- A 9 s time-box fixes all 11 with no file moved. Deferred per commit: test-run.bats (3.1 s) for the seven runner commits; helper.bats (2.9 s) for ebcaae0; release-tools, test-run and assistant (8.3 s) for 031477b; report-writer.bats (4.7 s) for 255f368 and 75f2879. The deferred files still run under `--only` and in the pull request's quick job.

## Unverified

- Whether `test/run` already has any result cache: `grep -nciE "cache|sha|hash" test/run` gave 2 matches that were not read.
