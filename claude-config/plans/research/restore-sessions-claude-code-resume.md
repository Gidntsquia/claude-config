# What Claude Code 2.1.353 offers for resuming sessions, and how to tell a resumed session is back

Answers: does Claude Code restore sessions after a reboot by itself; resume flags; `claude agents --json` fields; `~/.claude/sessions/<pid>.json`; turning off grey prompt suggestions; which signal shows a resumed session is idle; what `--resume` does when the id is open elsewhere.

Researched 2026-12-20, 1:22-1:23 PM ET, against the installed `claude` 2.1.353 and code.claude.com/docs.

## Resume flags (installed version)

- `-r, --resume [value]`: a session ID or name, or the picker with an optional search term.
- `-c, --continue`: the latest conversation in this folder.
- `--session-id <uuid>`: the ID of a new session. `--fork-session`: a new ID with `--resume`/`--continue`.
- `--bg` with `--resume <id>`: continues that session in the background under the same ID, or starts a copy and says so when it is already running.
- `claude attach <id|name>`, `logs`, `stop|kill`, `rm`, `respawn [--all]` act on background sessions.
- Source: `claude --help`, `claude --version`.

## No built-in restore for terminal sessions

- Restart handling covers background (`--bg`) sessions only: after a reboot they show as needing input, failed (within 48 h) or stopped, and `claude respawn <id>` / `--all` restarts them. `~/.claude/daemon/roster.json` is used to reconnect.
- Sessions in tmux panes get nothing similar.
- Source: https://code.claude.com/docs/en/agent-view

## `claude agents --json`

- Works without a terminal; lists live interactive and background sessions.
- Fields seen here: `pid`, `cwd`, `kind`, `startedAt` (ms), `sessionId`, `name`, `status` (`busy`/`idle`).
- The docs add `id` and `state` for background sessions, and `waitingFor` (permission prompt, input needed, sandbox request, worker request, dialog open) when `status` is `waiting`. `--all` adds finished background sessions; `--cwd <path>` filters by folder.
- Source: `claude agents --json`, `claude agents --help`, https://code.claude.com/docs/en/agent-view

## `~/.claude/sessions/<pid>.json` (undocumented)

- One file per process: `pid`, `sessionId`, `cwd`, `startedAt`, `procStart` (guards against pid reuse), `version`, `kind`, `entrypoint`, `tmux` (for example `0:@0.%1`, the pane), `name`, `agent`, `status`, `statusUpdatedAt`, `updatedAt`, `messagingSocketPath`.
- Files stay after the process dies: 151 dead against 3 live on this machine, back to 2026-09-05, 137 with a `tmux` pane.
- The `status` saved in a dead one is mostly `busy` (105 of them), so it does not show the state at shutdown.
- The restore-sessions scripts do not read these files.

## Prompt suggestions (the grey text)

- Off by the setting `promptSuggestionEnabled: false` (default true), by `CLAUDE_CODE_ENABLE_PROMPT_SUGGESTION=false` for one session (wins over the setting), or by the toggle in `/config`.
- Unverified: whether a suggestion shows in a freshly resumed session before its first new turn. The docs list skips for a cold prompt cache, "after the first turn of a conversation, in some sessions" and a response that ended in an error; no page speaks of resume.
- Sources: https://code.claude.com/docs/en/settings-reference#promptsuggestionenabled, https://code.claude.com/docs/en/interactive-mode#turn-prompt-suggestions-off

## Hooks

- `SessionStart` matcher `resume` fires for `--resume`, `--continue` and `/resume`; it shows the process started, not that it is idle. `fork` is a separate matcher.
- `Notification` `idle_prompt` fires about 60 s after a response ends, so a resumed session that has run no turn gives none. `permission_prompt` and `elicitation_dialog` fire after about 6 s. `Stop` fires only at the end of a turn.
- Sources: https://code.claude.com/docs/en/hooks#sessionstart, https://code.claude.com/docs/en/hooks#notification

## `--resume` across folders and when the id is open elsewhere

- `claude --resume <id>` works from any folder: the current project and its worktrees first, then every other project, and only when exactly one holds the ID; otherwise `No conversation found with session ID: <id>`.
- The docs do not say whether the resumed session runs in the original folder or the current one.
- `--add-dir`, `--mcp-config`, `--settings`, `--plugin-dir` are not restored. The model and permission mode are (bypassPermissions is not).
- ID is a running background session: `--resume` attaches to it, and exits 1 when the command line has config flags such as `--model`. `apply.sh` line 205 types `claude --resume $id --model $model`.
- ID is open in another terminal: nothing stops a second process; both write one transcript and messages can go missing.
- Sources: https://code.claude.com/docs/en/sessions#resume-by-session-id-or-name, https://code.claude.com/docs/en/sessions#resume-a-running-background-session

## Approaches to restoring after a reboot

1. Built-in background sessions come back by themselves, but only for sessions run with `--bg`, not tmux panes.
2. tmux-resurrect/continuum restore panes and folders, not the running claude; each pane still needs `claude --resume <id>` and the IDs saved before shutdown.
3. Community tools (claude-session-keeper, claude-session-restore, cmux auto-resume): unreviewed, and they duplicate the skill.

Recommended: keep the skill and have it read `~/.claude/sessions/*.json` (dead pid, `tmux` field) as the session-to-pane list beside the transcripts, because that data is already on disk and maps sessions to panes.

## Signals that a resumed session is up and waiting, best first

1. `claude agents --json` has a row with the `sessionId`, a live `pid` and `status: idle`; `waiting` with `waitingFor: dialog open` catches a dialog.
2. The same fields in `~/.claude/sessions/<pid>.json` (undocumented).
3. A `SessionStart` hook with matcher `resume` (started, not idle).
4. Pane text, weakest: a grey suggestion or a dialog fools `capture-pane -p`.

Recommended: poll `claude agents --json` for the session ID and `status: idle`, because it is the documented script interface and ignores what is drawn in the pane.

## Out of date in assistant-agent/plans/research/I-online-2026-11-17.md

- `agents --json` is now run here and works; its field list there lacks `sessionId`, `name`, `startedAt`, `id`/`state`, `--all`, `--cwd`.
- Its `--resume` entry lacks attach-to-background, `--bg --resume`, the cross-project search and the two-process transcript clash.
