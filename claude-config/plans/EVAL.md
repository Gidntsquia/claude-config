# Eval — 2026-12-21 — The usage guard asks you instead of blocking, second round
Verdict: ship

**Answer:** The work is shipped on your word: it is pushed, the new guard is switched on, and you added the two lines to your own settings.

## Fix next
**Answer:** Nothing needs fixing.

## Criteria
**Answer:** All seven checks pass.

- [x] The new guard is switched on: I replaced the old copy after the push, and the install check passes for it. <!-- PASS Done 1 / A1-A3 restore half; ./install.sh --check PASS usage-guard; the old copy stopped 2 of the worker's commands on Dec 21; plans/phone/01-lift.png 780x1252 was drawn before the switch -->
- [x] Of the 58 commands the old guard blocked since November 20, 52 now run, 6 ask you and none is stopped. <!-- PASS Done 2 / C1-C4, D5; plans/phone/02-replay.png 780x822 -->
- [x] An edit of a guarded file asks you when you are there, and in a scheduled run it is refused with the line for you to type. <!-- PASS Done 3 / C5-C8; hook replies this round, the real pane was seen by the worker and in the previous eval; plans/phone/03-edit.png 780x1164 -->
- [x] A launch with no plan or no spending limit is stopped, warnings come at 24 and 29, and going past the plan or past 30 asks you. <!-- PASS Done 4 / D1-D7; plans/phone/04-plan-p1.png 780x1526; hooks/usage-guard/test.sh 351 passed, plans/phone/07-tests.png 780x936; the 12:05 AM booking was read, not run -->
- [x] January's numbers are kept: daily totals are saved, and your own settings now keep session records for 3650 days. <!-- PASS Done 5 / B1-B2; the user ran plans/guard-settings.sh at 10:54 PM ET; plans/phone/05-days.png 780x1394 was drawn before that -->
- [x] Missed days are now saved: one worker start on a copy of your real counts saved totals for all 20 December days. <!-- PASS amendment 1; 7 November days saved as zero and 15 not saved, their transcripts are gone; about 67 s in the background -->
- [x] A launch you approve is counted: the day went from 11 to 12 and the plan from 3 to 4, and a No left both unchanged. <!-- PASS amendment 2; plans/phone/06-yes.png 780x1196 -->

## Worth a look
**Answer:** Four other things stood out, and the most serious is that an approved launch that ends in an error may not be counted.

1. A launch you approve may go uncounted when it ends with an error, which would make the day's count read a little low; this was not tried in a real session. <!-- no PostToolUseFailure hook is registered in settings.json and usage_guard.py ignores that event -->
2. When a session's very first launch is on Opus and you approve it, the day's count goes up but the launch plan does not, so the worker gets one launch more than it planned. <!-- the model ask exits before the plan is stored; seen in a scratch home -->
3. Earlier workers left two test terminals open and two copies of your Claude login in the temporary folder. <!-- tmux -L gpane, tmux -L ugpane; /tmp/claude-1000/s/346434343702/scratchpad/pane, /tmp/claude-1000/s/792820930063/scratchpad/pane -->
4. A real scheduled run and a worker booking itself for 12:05 AM were not tried, and the first of each will settle it.

## User said
**Answer:** You said three things during the eval.

- About what happens next, you said "Ship it".
- About your settings, you said "Give me a script that changes those for me".
- After running that script, you said "Done. Check my work".
