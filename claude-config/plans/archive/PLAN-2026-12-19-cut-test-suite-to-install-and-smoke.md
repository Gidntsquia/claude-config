# Spec: Cut the test suite to an install-and-smoke run plus past-bug tests, on plain bats, with a test ceiling that stops it growing back

## Ask

First message: "Replan based on plans/EVAL.md"

From that file, the user's words: "Send back to planner; worker keeps missing the point. Our testing suite is bloated and needs drastic cuts. We do not have a large enough app to justify our long test wait times."

Answers, the last one on each decision:

- How to tell the cut is right: "Whole suite, one short run (Recommended)"; "Pull request verdict under 5 min"; and typed: "Our testing approach doesn't feel right; it seems rare that the tests catch any actual issues, and it definitely greatly slows down our coding process. Investigate how we should approach this backed by online research"
- How deep to cut: "I set the goals, you decide the details"
- Which jobs run on a pull request: "All five, each small (Recommended)"
- Approach: "Option 1, and I don't see a solution to the coding agent suite growing issue here—I want that solved too" (Option 1 was "Smoke per OS + past bugs")
- Test machinery: "Plain bats + static checks (Recommended)"
- Rule for workers: "Research a solution that has worked—it is important to me that this is fixed so we don't keep running into this issue"
- Growth fix, chosen from the research: "Count ceiling + rules + review (Recommended)"
- Steps the user takes: "Paste reworded lines into agents/worker.md" (the usage-guard lock and required CI check on main were offered and not picked)
- Judged loop time limit: "12 hrs"

Earlier words that still hold (archived plan of 2026-12-17): "I also don't like the hard cap; it's simply lead to more headaches than anything"; "None deleted seems that we didn't try very hard in that regard".

Open: none.

## What to build

"Replan based on plans/EVAL.md", "Our testing suite is bloated and needs drastic cuts. We do not have a large enough app to justify our long test wait times.": change the testing approach so tests stop slowing the work, by cutting the suite from 795 tests to at most 100 that each stand for a real install, one smoke call of a tool, a bug that reached a real machine or a piece of branching logic, run by one short command, and by building a test ceiling so coding agents cannot grow it back.

## Done when

1. `test/run`, with no arguments and nothing cached or left out, runs every test and ends `PASS <n> tests` with n at most 100 and `time:` at most 30 s on this machine (R1–R8, R13–R15).
2. On a pull request the five jobs (ubuntu, macos-15, windows, wsl, docker) each run that same command and all finish within 5 minutes of the push, counted on a run where every job got its runner within a minute (R16–R18).
3. Adding one `@test` to the finished suite makes `test/run` end `FAIL tests <n+1> over ceiling <n>`; deleting one makes it pass again and lowers the ceiling (R9–R12).
4. `git ls-files` shows no fastbats, pyhost, result cache, tiers, fault patches, repeat or trust-report files, and `test/run` is at most 120 lines (R13–R15).
5. `TESTING.md`, `.claude/CLAUDE.md`, `AGENTS.md` and `ARCHITECTURE.md` hold no line that asks for a test per change or blocks deleting a test (R19–R21).

## Facts

Research ran before round 1 (a folder with files and an EVAL), after round 1 (the user asked for online research on the approach) and after round 2 (the user asked for a proven fix for growth); tier `repo` plus open questions.

- The suite is 795 tests in 35 features and 21,637 test lines against 38,216 shipped; 104 tests test the test machinery: `plans/research/suite-cut-size.md`, "Totals" and "Largest cuts".
- Of 23 real defects found here, 13 would show in one real run on the OS, 9 need a focused test, none a static check; 16 tests carry a real `escape:` tag: `plans/research/testing-approach-repo-record.md`, the defects table and "escape tags".
- Ranked approaches (install smoke per OS, static checks, tests for real bugs, unit tests for branching logic) and their sources: `plans/research/testing-approach-evidence.md`.
- Growth: 587 to 797 tests in 12 days; about 80% from worker habit plus three rules (`.claude/CLAUDE.md:28-29`, `ARCHITECTURE.md:44` with `TESTING.md:7`, `AGENTS.md:10`), none from the evaluator; the 10 s cap failed 6 sessions with every test passing because it counted seconds: `plans/research/suite-growth-repo-workflow.md`.
- What has a record of holding is an enforced count that falls by itself and rises only with a person's approval (Notion's ratchet); written rules alone slip: `plans/research/suite-growth-proven-fixes.md`, "Ranked by evidence".
- Plain bats costs 0.08 s a file plus 0.09 s a test; an install scenario costs 43–56 s, so 30 s needs one shared install per run: `plans/research/testing-approach-repo-record.md`, "plain bats cost".
- Pull-request verdict today: median 9.7 min, macOS last in 26 of 30 runs, 4 of 19 runs lost the Mac job to the runner queue: `plans/research/suite-cut-ci-waits.md`.
- Sessions cannot edit `agents/worker.md`, `settings.json` or `hooks/usage-guard/` (the usage guard blocks it); the guard counts each command naming `judge-loop.py` as one of 30 launches a day, about 7 loop rounds.
- All 93 fault patches apply (`git apply --check`, 2026-12-18); the last full planted-bug run was 2026-12-06, "caught 72 of 72": `plans/research/suite-cut-value.md`.
- Unverified: how many findings `shellcheck` and `ruff` report on shipped code (`command -v shellcheck ruff` printed nothing here). R14 builds both outcomes.
- Unverified: seconds of `hooks/usage-guard/test.sh` alone (the guard blocked timing it). R6 builds both outcomes.
- Unverified: whether a `macos-15` runner starts within a minute on a given push (run 50162671696 got none). R18 builds both outcomes.

## Requirements

Parts from: "Our testing suite is bloated and needs drastic cuts. We do not have a large enough app to justify our long test wait times." and "I don't see a solution to the coding agent suite growing issue here—I want that solved too".

A. The cut: serves done-check 1

1. (user, "Plain bats + static checks") Before deleting anything, run `bin/release/faults --release` once and save its output as `plans/last-faults.txt`; R4 reads it.
2. (user, "Option 1") One install scenario per run: a single fresh install into a scratch home, made once and shared by every test that needs an installed home, then `./install.sh --check` with every line `PASS`.
3. (user, "Option 1") One smoke test per feature in `test/features.txt`: a single real call of the feature's tool with its expected output line; a feature with several tools gets one call of each in that one test.
4. (default) Tests kept besides R2–R3: every test with an `escape:` tag; then, from `plans/last-faults.txt`, each test that is the only catcher of a patch to `hooks/usage-guard/`, run-agent scripts, `install.sh`, the status line, `autopilot.py` or `judge-loop.py`.
5. (default) Every other test is deleted, with its fixtures and helpers that nothing kept uses. When R2–R4 give more than 100, the R4 catcher tests go slowest first until 100 remain (assumed: "roughly 60–100" is a hard top).
6. (default) `hooks/usage-guard/test.sh` runs as one test on Linux. If it takes at most 5 s alone: on every run; else: only when `git diff --name-only origin/main` names `hooks/usage-guard/`, and always in CI.
7. (default) `test/docker/` and `test/wsl/` tests move into the one suite; each skips with one line where its system is absent. No tiers, no `# core`, `# heavy` or `# linux only` marks, no feature tags check.
8. (default) `plans/WORKER_NOTES.md` lists each deleted group by feature with its test count and what no longer has a test, one line each.

B. The ceiling that stops growth: serves done-check 3

9. (user, "Count ceiling + rules + review") `test/ceiling.txt` holds one number, the count of `@test` plus `def test_` after the cut. `test/run` counts them first and above the number ends `FAIL tests <n> over ceiling <c>: delete a test or ask the user to raise test/ceiling.txt`, running nothing.
10. (user) Below the number, `test/run` rewrites `test/ceiling.txt` to the count and prints `ceiling lowered to <n>`. Nothing fails on seconds anywhere.
11. (user) A new test carries a comment line above it, `# why: bug <commit or issue>` or `# why: branch <file:function>`; `test/run` fails a test added since `origin/main` without one, naming it.
12. (user, "review") `test/run` ends with `tests: <n> of <c>; added <a>, deleted <d>, ceiling <same|raised from <x>>` against `origin/main`. The repo's `.claude/CLAUDE.md` says the evaluator reports that line and that a raised ceiling the user did not ask for is a fail.

C. The machinery: serves done-checks 1 and 4

13. (user, "Plain bats + static checks") `test/run` is at most 120 lines: `bash -n` over shipped shell files, static checks, the ceiling, then `bats test/` and `pytest`, ending `PASS <n> tests` or `FAIL <failed> of <n>` and `time: <s> s`. Its only option is `--test "<words>"`.
14. (user) Static checks: `shellcheck --severity=error` and `ruff check --select E9,F,PLW1514` over shipped code, when installed; absent, one line `skipped: <tool> not installed`. If they report findings: fix each in the shipped file; else: nothing more. CI's ubuntu job installs both.
15. (user) Deleted with their tests: `test/lib/fastbats`, pyhost, the result cache, the change picker, `test/budget.txt`, `test/features.txt` counting, `test/faults/`, `bin/release/faults`, `repeat` and `trust-report`, `test/results/`, the time limits and the 20 `repeat-shard` jobs.

D. CI on pull requests: serves done-check 2

16. (user, "All five, each small") `install.yml` keeps five jobs: ubuntu, macos-15, windows, wsl, docker. Each does a checkout, its setup, then `test/run` once; no touched/rest split, no machine step, no `TEST_JOBS`.
17. (default) The ubuntu job also runs `bash -n` and the smoke tests under the `bash:3.2` Docker image, the check for macOS's shell that needs no Mac.
18. (default) Each job has `timeout-minutes: 5`. `rerun-mac.yml` stays. If a Mac job gets no runner: it is rerun as today; else: nothing more.

E. Rules and pages: serves done-check 5

19. (user, "Count ceiling + rules + review") `.claude/CLAUDE.md` "Every change" becomes: run `test/run` before a commit; add a test only for a bug that reached a real machine or a branch the change adds; extend an existing test before adding one; delete a test freely, saying why in the commit.
20. (default) `TESTING.md` is rewritten to at most 40 lines for the new suite; `ARCHITECTURE.md:44-46`, `AGENTS.md:10` and every `AGENTS.md` bullet about deleted machinery are removed or reworded to match; a `CHANGELOG.md` line goes under `## Unreleased`.
21. (user, "Paste reworded lines into agents/worker.md") `plans/WORKER_NOTES.md` ends with a block for the user to paste, since sessions cannot edit that file: at `agents/worker.md:86-87` replace "build the behavior, unit-test it, and note" with "build the behavior and note"; at `:119-120` replace "run the project's change tests and every changed slow test file alone" with "run the project's tests".

also, built after the above: the escape-5 bug gets its test (`# why: bug`); the 4 unpushed wiki commits (3341a8f, 51f0500, 9a2e3c5, b4261e4) are pushed after `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes`; `stash@{0}` (a `# x` line on `statusline.sh`) is listed in WORKER_NOTES for the user, as is the user's untracked `hooks/usage-guard/test.sh.bak`, both left as they are.

## Judged loop

Mode: number
Capture: test/run >"$LOOP_OUT/run.txt" 2>&1; cp test/ceiling.txt "$LOOP_OUT/"
Guard: test/run && grep -rhc 'escape:' test --include='*.bats' | awk '{s+=$1} END {exit !(s>=16)}' && ./install.sh --check
Time limit: 12h
Metric: test/run | sed -n 's/^time: \([0-9.]*\) s.*/\1/p'
Direction: lower
Target: 30

## Constraints

- Bash, Python and bats as the repo has them: bats from `test/vendor/bats-core` or PATH, pytest, no new test tool besides shellcheck and ruff.
- The worker does not edit `settings.json`, `agents/worker.md` or `hooks/usage-guard/`, and leaves `hooks/usage-guard/test.sh.bak` alone.
- No limit on seconds fails a run, locally or in CI, apart from each CI job's 5-minute timeout.
- Work on a branch and open a pull request; start a second CI run of a commit only after the first has its macOS runner.

## Acceptance criteria

- [ ] Done 1 / R2–R7: `test/run` in a clean clone prints `PASS <n> tests`, n ≤ 100, and `time:` ≤ 30 s, with no `cached:` or `left out:` line.
- [ ] Done 1 / R1, R4, R8: `plans/last-faults.txt` exists; `grep -rc 'escape:' test` totals at least 16; WORKER_NOTES lists the deleted groups.
- [ ] Done 3 / R9–R12: add a copied `@test` and see the `over ceiling` line; delete one and see `ceiling lowered to`; add one without `# why:` under the ceiling and see it named; the last line reads `tests: <n> of <c>; added … deleted … ceiling …`.
- [ ] Done 4 / R13–R15: `wc -l test/run` ≤ 120; `git ls-files | grep -E 'fastbats|pyhost|test/faults|bin/release/(faults|repeat|trust-report)|budget.txt'` prints nothing; `grep -c repeat-shard .github/workflows/install.yml` is 0.
- [ ] Done 4 / R14: with shellcheck and ruff on PATH, `test/run` prints no finding; without them, the two `skipped:` lines.
- [ ] Done 2 / R16–R18: the pull request's run shows five jobs, each one `test/run` step, all green within 5 minutes of the push.
- [ ] Done 5 / R19–R21: `grep -n 'test first\|see it fail\|deleted only when' TESTING.md .claude/CLAUDE.md AGENTS.md ARCHITECTURE.md` prints nothing; `wc -l TESTING.md` ≤ 40; WORKER_NOTES ends with the paste block.
- [ ] Judged loop: `plans/loop/results.tsv` shows a kept candidate at or under 30, or the 12 h ran out with the best one kept.
