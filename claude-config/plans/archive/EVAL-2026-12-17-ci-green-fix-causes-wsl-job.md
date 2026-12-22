# Eval — 2026-12-17 — Make GitHub CI green by fixing causes; add a WSL job
Verdict: rerun worker

**Answer:** The work goes back to the worker on fable at low effort, because no CI run is green, nothing is merged and the flaky Mac job is not fixed.

## Fix next
**Answer:** Five things must be done first, starting with one CI run where all five jobs pass.

1. No CI run of the open pull request has all five jobs passing, and the newest one failed every job at the first step on two `sleep` lines in a picture test. <!-- Done 1; run 49987227866, FAILED lint: test/machine/phone-screens.bats:85 and :86; ebcaae0 removes them, unpushed -->
2. The work is not merged into main. <!-- Done 1; PR #8 OPEN -->
3. The flaky macOS job is named, but its cause is not fixed, and you count a flaky run as a failing run. <!-- Amendment 2026-12-16 first box; run 49971842362 not acquired by a runner; macos-15-intel tried and reverted in 899994e -->
4. No commit has three runs in a row that pass all five jobs. <!-- Amendment 2026-12-16 second box -->
5. You said "Option 1, fable on low. I've done other work on this branch; let it be, I want it merged along with this work". <!-- Amendment 2026-12-17 -->

## Criteria
**Answer:** Four of the plan's eight checks pass; the green run with a merge, the no-skip check, the flaky fix and the three green runs fail.

- [ ] The open pull request has no CI run with all five jobs passing, and nothing is merged. <!-- FAIL Done 1; plans/phone/01-runs-p1.png 780x1470, -p2 780x834; runs 49979860255, 49980482598, 49987227866 -->
- [ ] Both Windows tests are back to main's text and passed on Windows, and no limit grew, but one new skip line came in with your picture test, which you now want kept. <!-- FAIL Done 2 as written, now replaced by amendment 2026-12-17; plans/phone/02-diff.png 780x1268; Windows log ok 7, ok 13 -->
- [x] The Docker job printed 63 install scenarios run. <!-- PASS Done 3; plans/phone/03-docker.png 780x596; run 49980482598 -->
- [x] The Ubuntu job passed the quick and machine tiers, which hold the usage-guard and run-agent tests, and the late-night note is gone from the repo facts page. <!-- PASS Done 4 from CI logs, local runs skipped per EVAL_NOTES; plans/phone/04-guard.png 780x694 -->
- [x] The WSL job passed both test tiers inside WSL and all four real-WSL checks. <!-- PASS Done 5; plans/phone/05-wsl.png 780x1088; PASS 271, 475, 4 -->
- [ ] The flaky macOS job is named, but its cause is not fixed. <!-- FAIL amendment 1; plans/phone/06-flaky.png 780x1498 -->
- [ ] No commit has three green runs in a row. <!-- FAIL amendment 2; plans/phone/07-three.png 780x596 -->
- [x] The worker notes hold the run links and one line per fix. <!-- PASS R18 -->

## Worth a look
**Answer:** Five other things stood out, most of all that the branch carries work from another session, which you now want merged.

1. The branch carries the phone card work and three commits that change the evaluator's instructions, which came from another session; you said to keep it and merge it.
2. The skip line and the two `sleep` lines that broke the newest run come from that picture test, not from the CI fix.
3. Three local commits on the branch are not pushed, and one of them removes the two `sleep` lines.
4. An untracked backup of the usage-guard test script sits in the repo, which is harmless but easy to commit by mistake. <!-- hooks/usage-guard/test.sh.bak -->
5. The usage-guard and run-agent checks rest on the CI logs, because your eval notes say not to rerun long suites here.

## Amended
**Answer:** One amendment was added to the plan this round.

- Your other work on the branch stays, is pushed, and goes into main in the same merge, and its one skip line is allowed.

## User said
**Answer:** You said one thing during the eval.

- About what comes next, you said "Option 1, fable on low. I've done other work on this branch; let it be, I want it merged along with this work".
