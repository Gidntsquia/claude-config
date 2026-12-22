# Eval — 2026-12-21 — The usage guard asks you instead of blocking
Verdict: rerun worker

**Answer:** The work goes back to the worker, because January's daily totals can miss days and launches you approve are not counted.

## Fix next
**Answer:** Two things must be fixed first, starting with the daily totals that miss days.

1. A day's totals are saved only when a worker starts on the very next day. With counts for December 18 and December 20, a worker start on December 21 saved December 20 and left December 18 without a totals file. <!-- save_yesterday() in hooks/usage-guard/usage_guard.py; scratch HOME, SessionStart hook -->
2. A launch you approve with Yes is not counted. The day's count was 11 before the approved launch and still 11 after it, although the worker's notes say it is caught afterwards. <!-- ask() exits before runs/<tool_use_id> is written, so post_hook returns early; PreToolUse then PostToolUse with one tool_use_id -->

The old guard copy is still in use while the worker fixes these, so it will stop shell commands that name the guard's files. The worker's notes say its Read and Edit tools worked on the clone. <!-- restore line, still to be run: rm -rf ~/.claude/hooks/usage-guard && ln -s ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard && ./install.sh --check -->

## Criteria
**Answer:** Three of the plan's five checks pass; the guard being switched back on and January's numbers do not yet.

- [ ] The guard and the worker's instructions were edited, but the guard in use is still the old copy, and it stopped 9 other commands of the worker on December 20. <!-- FAIL Done 1 / A1-A3; plans/phone/01-lift.png 780x1276 -->
- [x] Of the 56 commands blocked since November 20, 50 now run, 6 ask you and none is stopped, while 3 launches at once and a launch with no spending limit are still stopped. <!-- PASS Done 2 / C1-C4, D5; plans/phone/02-replay.png 780x1002 -->
- [x] A real worker's edit of a guarded file asked Yes or No and Yes applied it, and with a scheduled run's settings it was refused with the line for you to type, which the worker wrote down. <!-- PASS Done 3 / C5-C8; plans/phone/03-prompt-p1.png 780x1494, 04-sched-p1.png 780x1494 -->
- [x] The guard stopped a launch with no plan, warned at 24 and 29, asked past the plan and at launch 31, and named the cheaper command for an Opus check. <!-- PASS Done 4 / D1-D7; plans/phone/05-plan.png 780x1276, 06-cap.png 780x1470; test.sh 338 passed; the 12:05 AM booking was read in worker.md and the message, not run -->
- [ ] Yesterday's totals were saved for both projects tried, but an earlier missed day was not, and your own settings still delete session records after 30 days. <!-- FAIL Done 5 / B1-B2; plans/phone/07-next.png 780x1154 -->

## Worth a look
**Answer:** Five other things stood out, and the two lines missing from your own settings matter most.

1. Your own settings need two changes that only you can make: keeping session records for 3650 days, and letting the guard see finished edits so that your Yes is logged. <!-- ~/.claude/settings.json: "cleanupPeriodDays": 3650; PostToolUse matcher "Bash|Monitor|Edit|Write|NotebookEdit|MultiEdit" -->
2. For files in your Claude settings folder, the worker's captures show Claude Code's own question without the guard's reason, which is small because Yes and No still work.
3. The worker left two test terminals open and two copies of your Claude login in the temporary folder, readable only by your account. <!-- tmux -L gpane, tmux -L ugpane; /tmp/claude-1000/s/346434343702/scratchpad/pane/home, /tmp/claude-1000/s/792820930063/scratchpad/pane/h -->
4. A real scheduled run was not tried, and the next scheduled worker will settle it.
5. A worker booking itself for 12:05 AM was not tried either, and the first day that reaches 30 launches will settle it.

## Amended
**Answer:** Two amendments were added to the plan this round.

- Every past day with launches gets its totals saved at the next worker start, not only yesterday.
- A launch you approve with Yes counts toward the day and toward the launch plan.

## User said
**Answer:** You said one thing during the eval.

- About what happens next, you said "Option 1, fable low worker".
