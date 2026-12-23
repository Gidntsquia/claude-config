---
name: restore-sessions
description: After the computer stopped (a Mac restart, a Windows Update restart, a WSL update), reopen the Claude Code sessions that were open, in tmux sessions 0 and 1 (2x2 tiled, pet in the top-left pane), and continue the ones cut off mid-task. User-invoked only.
argument-hint: [stop time] [also <session>] [except <session>] [and close this session]
disable-model-invocation: true
---

# /restore-sessions: reopen the sessions a stop of the computer ended (Mac, WSL or Windows)

One command does all of it: `~/.claude/skills/restore-sessions/scripts/restore.sh`, run with Bash and a timeout of
600000 (it waits up to 2 minutes for interrupted sessions). It finds every session that was open at the stop, reopens
them, waits until they are back and prints the lines the user reads.

The user typed: `$ARGUMENTS`

## 1. Run it

Turn what the user typed into options, and run it at once. Without words, run it without options. Ask nothing first.

- a time ("2026-10-15 04:56") → `--stop "<time>"`
- a session the user wants too ("also the web shop worker") → `--fix "keep web shop worker"`, one `--fix` per
  session, the user's own words for its project and agent
- a session the user does not want ("except the planner in web-shop") → `--fix "drop web-shop planner"`
- a place for one → `--fix "<id> -> S:W"` or `"<id> -> S:W.P"`
- the session the user types in should go ("and remove this session", "close this assistant session") →
  `--close-this-session`. It ends after your reply. Only on such words.

## 2. Answer

**Exit 0:** your whole reply is the printed lines, copied as they are, one a line: `stop at …`, then the closing lines.
Nothing before them, between them or after them: no table, no explanation, no advice, no work folder. Do not check the
panes yourself and do not take a screenshot. A line that starts `not back:`, `blocked on the summary menu:` or
`not found:` is a problem and is copied like the rest.

**Exit 4** (more than 8 sessions; nothing is changed yet): one AskUserQuestion, header `Restore`. The question is
`Reopen these <N> sessions?` and under it the printed sessions, one a line. Options `Yes`, `Change something` (the user types
what: "drop web-shop planner"), `No`. Then do not ask again:
- Yes → the same command with `--yes`.
- Changes → the same command with them as `--fix` and with `--yes`. If none was named, ask for them in one line.
- No → reply `Nothing was changed.`

**Exit 1** (`no stop time: …`): ask for the stop time with AskUserQuestion, saying why, and run it with `--stop`.

Any other exit: say in one line what it printed.

## Later in the same chat

"also <name>" after a restore → the same command with `--only --fix "keep <name>"` (and the `--stop` of before, if there
was one). `--only` reopens nothing else. Reply with its lines as above.

## Rules

- Never end a tmux server, session, window or pane, and never move one. Type nothing into a pane yourself: the script
  types the resume line, the answer to Claude's summary menu, and `Continue` into a session that was cut off mid-task
  and where nobody is typing.
- Every clock time is US Eastern with its `EDT`/`EST` suffix.
- `RS_TMUX_L`, `RS_PROJECTS` and `RS_SESSIONS` are test hooks the scripts read themselves. Never set them.
- The detail of a run (panes, screens of the problems, why each other session was left out) is in
  `~/.cache/restore-sessions/<time of the run>/report.md`. Read it when the user asks about a run; do not name it unasked.

## Gotchas

- restore-sessions, seen with Claude Code 2.1.353 (2026-12-20): an orderly stop (SIGTERM, a WSL or Windows restart) lets Claude delete `~/.claude/sessions/<pid>.json` and write closing lines to its transcript, 1 to 12 s before the stop `journalctl` gives; only a killed Claude leaves its file. So `find_sessions.py` counts a session as open at the stop by either sign (transcript written in the last 60 s). There is no process file while the trust question ("Trust this repository?") is up. Grey suggestions are dim (SGR 2) in `capture-pane -e`. The "Resume from summary" menu could not be brought up on 2.1.353 (nor with `CLAUDE_CODE_RESUME_THRESHOLD_MINUTES` and `CLAUDE_CODE_RESUME_TOKEN_THRESHOLD`); the test draws it from a capture of 2026-12-12. `evals/e2e.sh` (`prep`, then `run`, `skill`, `ask`, each after a `clean`) drives real Claudes on the private server `rs-e2e`; a server started from a Claude session needs `env -i`, or its Claudes inherit that session's variables.
