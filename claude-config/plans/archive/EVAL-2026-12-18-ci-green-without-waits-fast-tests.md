# Eval — 2026-12-18 — Finish the CI-green merge without the waits, then make the local test run and the CI verdict fast
Verdict: replan

**Answer:** The work goes back to the planner, because you said the worker keeps missing the point and the test suite itself needs drastic cuts.

## Fix next
**Answer:** One thing must change first: the test suite must be cut down, and not only made faster.

1. You said "Send back to planner; worker keeps missing the point. Our testing suite is bloated and needs drastic cuts. We do not have a large enough app to justify our long test wait times."
2. A test run after a one-line edit sometimes took 2.0 to 2.5 seconds for 9 of the 31 files tried, where the current plan asks for under 2. <!-- FAIL Done 2 / R9 R11, near miss; main 4e8cb43 in a clean clone, test/results/cache.txt removed before each run, 2 to 8 runs a file. Reached 2.00 s or more: local-tools/common/phone-shot.sh (1.84-2.22), md2screens.py (1.81-2.50), md2html.py (1.87-2.46), local-tools/wsl/win-app.sh (1.69-2.10), term-open.sh (1.80-2.23), local-tools/macos/phone-bidi.py (1.67-2.16), skills/run-agent/scripts/runner.sh (1.83-2.26), agents/judge.md (1.66-2.10), agents/orchestrator.md (1.77-2.00) -->

## Criteria
**Answer:** Three of the plan's four checks pass, and the one for local test runs is a near miss on the 2-second goal.

- [x] Pull request 8 is merged, its merged version passed all five jobs three times out of three, and main's newest version passes them too. <!-- PASS Done 1 / R1 R3 R5; runs 50195995035 attempts 1-3, 50396906151; plans/phone/01-merged.png 780x1098 -->
- [ ] A repeated test run took 0.2 seconds and no run failed on time, but after a one-line edit only 22 of 31 files always finished in under 2 seconds. <!-- FAIL Done 2 / R6-R12; plans/phone/02-twice-p1.png 780x1494, -p2.png 780x718, 03-edits.png 780x1404, 04-typed.png 780x1584 -->
- [x] On pull request 18 the tests for what changed were done within 1.7 minutes of each job's start, and the whole Mac job took 9.0 minutes. <!-- PASS Done 3 / R13-R18; run 50386391331; plans/phone/05-ci.png 780x1136 -->
- [x] Four pull requests lost their Mac job before it started today, and the automation restarted each one until it passed. <!-- PASS Done 4 / R2; runs 50345938602 (attempts 2 and 3), 50356214509, 50374365320, 50379972737, all triggered by github-actions[bot]; plans/phone/06-mac.png 780x1366 -->

## Worth a look
**Answer:** Nine other things stood out, and the biggest is that the local speed comes largely from leaving slower tests to GitHub.

1. An edit to the test runner used to run 86 tests here and now runs 14, with 48 slower ones left to GitHub, so a mistake there can show up only after a push.
2. The suite still holds 795 tests over 35 features, so the last round moved and sped up tests and did not make the suite smaller. <!-- the "features:" line of test/run on main 4e8cb43 -->
3. Three of main's seven test runs today were red, each for a different reason: tests that hung, a slow Windows test and a refused download; the last four runs passed. <!-- 50355400977, 50371905383, 50378375056 -->
4. Four saved changes to the wiki are still not pushed, so the public help pages are out of date. <!-- wiki/: 3341a8f, 51f0500, 9a2e3c5, b4261e4 -->
5. When a pull request changes the tests themselves, every test counts as changed, so the first answer takes up to 9.5 minutes on the Mac. <!-- run 50395236953 -->
6. Run alone, the restore-sessions and report-writer tests took 1.0 to 1.1 seconds, where the plan wanted each under 1. <!-- R10; helper 0.88-0.91 -->
7. Main's Mac job went over 10 minutes once today, at 11.1, and GitHub can keep a Mac job waiting about 10 minutes before it starts. <!-- 50384151630; queue seen on 50396906151 -->
8. Edits to the worker's instructions and the usage guard were not timed, because your guard blocked the worker from doing that.
9. Two leftovers sit in your folder and do no harm: a backup file in the usage guard's folder and one set-aside change in git's stash. <!-- hooks/usage-guard/test.sh.bak; stash@{0} -->

## User said
**Answer:** You said one thing during the eval.

- About what happens next, you said "Send back to planner; worker keeps missing the point. Our testing suite is bloated and needs drastic cuts. We do not have a large enough app to justify our long test wait times."
