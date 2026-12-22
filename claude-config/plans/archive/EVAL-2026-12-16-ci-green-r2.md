# Eval — 2026-12-16 — Make GitHub CI green by fixing causes; add a WSL job
Verdict: rerun worker
phone path

**Answer:** The work goes back to the worker, because you said one job is flaky and one test that was to stay unchanged was changed.

## Fix next
**Answer:** Two things must be fixed, first the job you saw fail only sometimes.

1. One of the five CI jobs passes on some runs and fails on others, and you count a flaky run as a failing run.
2. The projects-root test in the assistant tests was rewritten, while the plan said it stays as it was on main and passes on Windows.

## Criteria
**Answer:** Eight of ten criteria pass; the flaky run and the unchanged assistant test fail.

- [ ] The last CI run of the pull request shows all five jobs green and the pull request is merged, but you said "One of the jobs is flaky. A flaky test is a failing run. I want it fixed." <!-- FAIL Done 1; plans/phone/01-ci-run-p1.png 780x1688, plans/phone/01-ci-run-p2.png 780x1618; run 49960669144 success, PR #6 MERGED 8ae2b50 -->
- [ ] The pick test is unchanged and passes on Windows, but the projects-root test had its four checks rewritten to compare folders. <!-- FAIL Done 2 R2 R3; git diff 75f2879 198d6e8 -- test/quick/assistant.bats: 4 assert_output lines became is_folder; Windows log ok 7 and ok 13 -->
- [x] No skip line and no larger time limit was added, and the Windows log holds timing lines. <!-- PASS Done 2 R8 R17; grep matched only docs lines and the test that sets the limit to 1 s; 43 time: lines in the Windows job log -->
- [x] The workflow no longer sets the whole-run time limit. <!-- PASS R5; grep TEST_MAX_RUN_S install.yml printed nothing -->
- [x] The test engine names the failing line under the old bash 3.2. <!-- PASS R4; docker bash:3.2 printed "(in test file fixtures/test-engine/cases.bats, line 17)" -->
- [x] The docker job really runs its install scenarios. <!-- PASS R9 R10; docker log "scenarios run: 63" -->
- [x] The usage-guard and run-agent tests pass in CI, and the late-night note left the repo facts page. <!-- PASS R7 R13 R14; ubuntu and macos logs PASS 270 and PASS 475; grep 11:40 AGENTS.md printed nothing; local runs skipped per EVAL_NOTES -->
- [x] The WSL job runs both test tiers inside WSL and the four real-WSL checks pass. <!-- PASS R20-R22; wsl log PASS 270, PASS 475, PASS 4, ok 1-4 real WSL -->
- [x] The markdown-picture test fails when the page points at the wrong folder. <!-- PASS R11; scratch copy, phone-shot.sh:37 parent.parent: not ok 1 "the picture resolves to ... which is no file" -->
- [x] The worker notes hold the green run's link and one line per fix. <!-- PASS R18; plans/WORKER_NOTES.md -->

## Amended
**Answer:** One amendment was added to the plan this round.

- The flaky job is found, its cause is fixed in the code, and three runs in a row on one commit pass all five jobs.

## User said
**Answer:** You said one thing during the eval.

- About the CI run, you said "One of the jobs is flaky. A flaky test is a failing run. I want it fixed. Use a low fable worker".
