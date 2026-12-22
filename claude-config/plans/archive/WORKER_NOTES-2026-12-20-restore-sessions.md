# Worker notes: restore-sessions brings back every open session (plans/PLAN.md of 2026-12-20)

Built 1:37 to 2:05 PM ET, 2026-12-20. Commit 3607108 on local `main`, not pushed (nobody asked for a push), so CI has
not run it: the macOS and Windows jobs are unchecked. The notes of the plan before are in
plans/archive/WORKER_NOTES-2026-12-20-code-cleanup.md.

## Acceptance criteria

1. R1-R4: met. `test/skills.bats` (two sessions of one repo and one in plans/, idle for hours, each with a left-behind
   process file, are in the plan; `keep <id>` and the words of a session ended two days before are accepted), and the
   same with real sessions in `e2e.sh run` and `skill`.
2. R10: met. `e2e.sh skill` with 4 sessions: no AskUserQuestion in the transcript. `e2e.sh ask` with 9: one question that
   lists the nine, nothing opened before the answer.
3. R5, R6: met. `e2e.sh skill` types the command in pane 0:1.1: it is 0:1.1 afterwards, windows hold 4 and 2 panes.
4. R7-R9: met. `e2e.sh run`: text in alpha's box prints a plain line, beta's pane reads `now newcomer`, gamma's
   `not back: solo worker (the pane is at a shell prompt)`.
5. R11-R13: met. The real reply was `stop at …` and one line for each of the 4 sessions, nothing else; with recent ones,
   others and problems the order is checked in the bats test.
6. R14-R16: met for Continue (`, continued` and one new `Continue` turn in the transcript; none for the one with text in
   its box). The summary menu: built and tested on a screen drawn from the capture of Dec 12, not verifiable here with a
   real one (below).
7. The user's next real restart: the evaluator asks him. Not verifiable by the worker.
8. `test/run`: `PASS 71 tests`, 72 of 72, ceiling same. `./install.sh --check`: `all checks passed`.

How to show it: `E=~/.cache/claude-config-cleanup/rs4; F=skills/restore-sessions/evals/e2e.sh; bash $F prep $E; bash $F
skill $E; bash $F clean $E; bash $F run $E; bash $F remove $E`. Private tmux server `rs-e2e`
(`tmux -L rs-e2e attach`), no window opens. `remove` at the end, or the user's next restore offers the test sessions.
Each command counts 1 or 2 of the usage guard's 30 (29 were used at 2:00 PM).

## For the evaluator

- R1's sign is not enough by itself. Closed by SIGTERM, a real Claude 2.1.353 deleted its process file, and none of the
  user's interactive sessions has left one since Oct 24. By R1's words the next restart would have reopened nothing. So
  a session also counts as open when its transcript was last written in the last 60 s before the stop: Claude writes
  closing lines as it goes. In the December restores the open sessions wrote 1 to 7 s before the stop (12 s on Dec 6).
  Cost: a session he closes other than by /exit in the last minute before a restart comes back too.
- The menu: four tries on 2.1.353 did not bring it up (copies of sessions of 27k and 163k tokens, days old; a copy of the
  Dec 12 session itself; `CLAUDE_CODE_RESUME_THRESHOLD_MINUTES=1 CLAUDE_CODE_RESUME_TOKEN_THRESHOLD=100`). What would
  settle it: a restart after which Claude shows it.
- "Mid-task" now also covers a prompt without an answer and a compaction in the middle of a turn.
- R12: two recent sessions with the same project and agent are offered once (the name means the newest). A session
  without an agent is called `<project> claude`. The count leaves out sessions that are open now.
- R15 read to the letter: a session that is busy by itself for 60 s (a background task reported back) ends `, mid-task,
  not continued` although it works.
- R5: when the restore is typed in the top-left pane, that window gets no pet. A full window gets none either.
- Later in the same chat, "also <name>" runs with `--only`, so nothing else is touched. With nothing to reopen it prints
  `nothing to reopen`. "And remove this session": tried once on the private server; the Claude ended after its reply
  and its pane was a shell.
- `apply.sh`'s warnings (a Windows Terminal window that did not open) are in report.md only, as R11-R13 want.
- Windows Terminal windows were not opened in this session's runs, so as not to disturb the user; that code is unchanged.
- The duplicate resume line and shell-screen code are gone with the screen check; nothing needs a second copy.
- `hooks/usage-guard/test.sh.bak` was there before and is not mine.
