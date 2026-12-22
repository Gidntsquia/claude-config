# Eval — 2026-12-20 — restore-sessions brings back every session that was open, says little, asks rarely, and continues the work
Verdict: ship
Shipped: commit 3607108 pushed to main on origin; CI run 50678280430 passed.

**Answer:** The work is shipped, because you said "Ship it" after all five restore checks held in the test and in a replay of this morning's stop.

## Fix next
**Answer:** Nothing needs fixing.

## Criteria
**Answer:** All five of the plan's checks pass here, and your next real restart is the one that settles them.

- [x] A replay of this morning's 12:44 AM stop found the same three open sessions the old restore reopened, asked nothing, and offered the rest only as a list or a count; the test also brings back two sessions in one repo plus one in a plans folder, and asks once for nine. <!-- PASS done 1 / R1-R4, R10; plans/phone/rs-01-all-back-p1.png 780x1436, -p2 780x1386; replay in scratchpad replay-m4x8 -->
- [x] The test's full run prints one line per reopened session, one recent line, one count of the rest and the problems, and nothing else. <!-- PASS done 2 / R11-R13; plans/phone/rs-02-lines-p1.png 780x1506, -p2 780x978 -->
- [x] In the test, text typed in a box and a new worker in a pane print plain lines, and only a pane left at a shell prints a problem. <!-- PASS done 3 / R7-R9; plans/phone/rs-03-no-false.png 780x1408 -->
- [x] In the test, sessions cut off mid-task get Continue typed and end with continued, a session with your text in its box is left alone, and the summary menu is answered. <!-- PASS done 4 / R14-R16; plans/phone/rs-04-continue-p1.png 780x1520, -p2 780x718 -->
- [x] The test, the replay and the worker's real run all leave the pane you typed in where it was, with at most four panes per window. <!-- PASS done 5 / R5, R6; plans/phone/rs-05-pane.png 780x1402 -->
- [x] The restore test passed in 4 seconds and the count stayed at 72 of 72 with the ceiling unchanged; the full suite's pass is the worker's run. <!-- PASS test/run; tests: 72 of 72; added 0, deleted 0, ceiling same; plans/phone/rs-06-tests.png 780x1018 -->

## Worth a look
**Answer:** Seven things stood out, the most serious that the test with real Claudes could not be repeated today.

1. The end-to-end test with real Claudes was not repeated, because this project had used 29 of its 30 daily launches; the checks rest on the worker's run, the stand-in test and the replay.
2. Your next real restart is the final judge, and the plan asks you to say then whether all five checks held.
3. A session counts as open when its history was written in the minute before the stop, so a session you closed without /exit in that minute comes back too.
4. The "Resume from summary" menu has not been seen with a real Claude since Dec 12, so its handling is tested only on a drawn copy.
5. A session that works by itself for over a minute is marked "mid-task, not continued" although it is working, which affects only the wording of its line.
6. The Mac and Windows jobs had not run before the push; after it, CI passed on Ubuntu, Windows, macOS, WSL and Docker.
7. The worker's older test folder still holds sessions that add to the "others not reopened" count. <!-- ~/.cache/claude-config-cleanup/e2e -->

## User said
**Answer:** You said one thing during the eval.

- About what happens next, you said "Ship it".
