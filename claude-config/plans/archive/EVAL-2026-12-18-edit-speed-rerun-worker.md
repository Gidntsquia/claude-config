# Eval — 2026-12-18 — Finish the CI-green merge without the waits, then make the local test run and the CI verdict fast
Verdict: rerun worker

**Answer:** The work goes back to the worker on Opus at medium effort, because a test run after a one-line edit still takes over 2 seconds in 7 of the 18 parts tried.

## Fix next
**Answer:** One thing must be fixed first: the 2-second goal after a one-line edit holds for the status line and 9 other parts, but not for 7 parts.

1. After one line was added to one file on a clean copy of main, plain test/run passed but took 14.4 seconds for the test runner itself, 7.0 for phone pictures, 6.0 for the Windows window tools, 4.4 for run-agent, and 3.2 each for restore-sessions, report-writer and assistant, where the plan asks for under 2. <!-- FAIL Done 2 / R9 R11; files edited: test/run, local-tools/common/phone-shot.sh, local-tools/wsl/win.sh, skills/run-agent/SKILL.md, skills/restore-sessions/SKILL.md, agents/report-writer/build.py, assistant/mcp/server.py; slower of two runs each, fcc515d, idle machine; rerun with plans/eval-r76-sweep.sh <file>... inside a scratch clone (it runs git checkout on each file); raw lines in plans/eval-r76-sweep.log -->
2. An edit to the worker's agent file took 3.1 seconds the first time and 1.7 the second, so it is over the goal only when the other test results are not stored yet. <!-- agents/worker.md; the first run also ran the usage-guard-launches and hooks-missing files -->

## Criteria
**Answer:** Two of the plan's four checks pass; the edit speed fails in 7 parts, and the automatic Mac rerun has not been seen on a live stranded job.

- [x] Pull request 8 is merged into main, and its merge commit passed all five jobs three times out of three. <!-- PASS Done 1 / R1 R3; run 50195995035 attempts 1-3; main's newest run 50219303617 five passing; plans/phone/01-merged.png 780x1084 -->
- [ ] Plain test/run on a clean copy took 0.18 seconds the second time and the status line edit now takes 1.35 seconds, but the same edit goes over 2 seconds in 7 of 18 parts; no run failed on time. <!-- FAIL Done 2 / R6-R12; plans/phone/02-twice-p1.png 780x1526, -p2.png 780x976, 03-edit.png 780x1422, 04-elsewhere-p1.png 780x1506, -p2.png 780x708, 05-statusline.png 780x1438 -->
- [x] On the newest pull request the tests for what changed finished within 1.8 minutes of each job's start, and the Mac job took 9.4 minutes. <!-- PASS Done 3 / R13-R18; run 50218069851; plans/phone/06-ci.png 780x978 -->
- [ ] The rerun script chose correctly when given GitHub's record of a real stranded Mac job and left four ordinary failures alone, but no Mac job has been stranded since it went live, so only the next one can prove it. <!-- UNPROVEN Done 4 / R2; replay of run 50162671696 attempt 1 with a stand-in gh; declines 50208547187, 50210701606, 50217569235, 50218170500; nothing for the worker to fix; plans/phone/07-mac.png 780x1278 -->

## Worth a look
**Answer:** Seven other things stood out, and the one that affects other people is that the wiki updates were never pushed.

1. Four saved changes to the wiki were never pushed, so the public help pages are out of date; one is from this work and three are earlier evaluator updates. <!-- wiki/: 3341a8f, 51f0500, 9a2e3c5, b4261e4; AI-Tells.md there is untracked and not this work -->
2. A test that uses Maven failed once on Ubuntu, and the worker took it for a failed download without proof and now lets the download try three times, although you ruled out retries for flaky tests earlier; it passed in both runs since. <!-- cf3fb8d test/machine/standins.bats; failed run 50217337119 -->
3. Run alone, the restore-sessions tests take 2.6 seconds and the report-writer tests 1.5, where the plan wanted each under 1. <!-- R10 -->
4. The fast local run leaves slower tests to GitHub, 169 of them after a run-agent edit, so a mistake there can show up only after a push; the plan asks for this.
5. The three green runs of pull request 8 are one run started three times, not three separate runs.
6. A pull request's Mac tests are now two steps of up to 20 minutes each, so a stuck run can take longer to fail.
7. A leftover file, the usage guard's test.sh.bak, sits unsaved in your folder and is not part of this work.

## User said
**Answer:** You said one thing during the eval.

- About what happens next, you said "Back to the worker, opus medium".
