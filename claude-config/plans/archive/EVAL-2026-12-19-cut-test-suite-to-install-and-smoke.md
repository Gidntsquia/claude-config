# Eval — 2026-12-19 — Cut the test suite to an install-and-smoke run, with a ceiling that stops it growing back
Verdict: ship

**Answer:** The work is shipped, because all five of the plan's checks hold and you said to ship it. <!-- 2582952 on origin/main, pull request #21 merged 9:45:13 AM ET; CI run 50500635920 success, five jobs, 9:45:14 to 9:47:08 AM ET; ./install.sh exit 0, --check "all checks passed" -->

## Fix next
**Answer:** Nothing needs fixing.

## Criteria
**Answer:** All five of the plan's checks pass, and the time of a full run on this computer is the worker's measurement, not mine.

- [x] The worker ran every test in four fresh copies, and each run passed 71 tests in 25.2 to 27.0 seconds against a limit of 30. <!-- PASS Done 1 / R1-R8 R13-R15; worker's result, not rerun (EVAL_NOTES: no test/run in an eval); saved output plans/loop/round-4/cand-1/out/run.txt 27.2 s on 2057965; tests: 72 of 72; added 37, deleted 764, ceiling same; plans/phone/e19-01-time.png 780x1600 -->
- [x] On GitHub all five systems ran the same test command and passed 2 minutes 2 seconds after the push, against a limit of 5 minutes. <!-- PASS Done 2 / R16-R18; run 50471578753; plans/phone/e19-02-ci.png 780x1292 -->
- [x] In a scratch copy one added test was refused, one deleted test lowered the ceiling from 72 to 71, and a new test without a reason was named. <!-- PASS Done 3 / R9-R12; the last two with --test "smoke doc-skills"; plans/phone/e19-03-ceiling-p1.png 780x1510, -p2.png 780x604 -->
- [x] No file of the old test machinery is left, and the test command is 120 lines, exactly the most allowed. <!-- PASS Done 4 / R13-R15; plans/phone/e19-04-clean.png 780x1454 -->
- [x] None of the four rule pages asks for a test with every change or blocks deleting a test. <!-- PASS Done 5 / R19-R21; plans/phone/e19-05-rules-p1.png 780x1522, -p2.png 780x1528, -p3.png 780x856 -->

## Worth a look
**Answer:** Seven other things stood out, and the most serious is the thin margin under 30 seconds.

1. The version just before this one took 30.4 seconds once, and the worker measured 37 to 39 seconds with the two optional code checkers installed, though being slow never fails a run. <!-- d6895ed; shellcheck and ruff, not installed here -->
2. The line "PASS 72 tests" on GitHub counts skipped tests too: Windows skipped 31 of the 72, Linux 12 and the Mac 4.
3. One browser picture test spends 12 to 14 seconds on GitHub's Linux and Docker machines and then skips, so only the Mac really runs it there. <!-- test/tools.bats "the real browser draws a three-screen page"; 13591 ms and 12402 ms -->
4. The cut gives up detail, most of all in run-agent, where 173 tests went and the window layouts and time spellings are no longer tested.
5. Two lines still wait for you to paste into the worker's instructions, which until then tell it to unit-test what it builds. <!-- agents/worker.md:86-87 and :119-120; text at the end of plans/WORKER_NOTES.md -->
6. The trial branches of the speed work are still on this computer, and 32 minor code-checker remarks sit in the guard's folder, which only you may change. <!-- loop/r1-c1 to loop/r4-c3; hooks/usage-guard/*.py -->
7. Three test files still sit in the old folders because the guard blocked the worker from moving them, and the worker's move command alone would break them, because each also loads its helpers by the old path. <!-- test/quick/hooks-missing.bats, test/quick/statusline.bats, test/machine/usage-guard-cases.bats: `load ../helpers/common` must become `load helpers/common` -->

## User said
**Answer:** You said two things during the eval.

- About what happens next, you said "Ship it".
- About the worker's blocked edits, after the ship, you said "I saw there were some lines that the worker was blocked from doing; show those to me".
