# run-agent: a scheduled job fired but never ran `claude`, and was logged as success

Found Fri 2026-10-30 (verified ~4:20 PM ET). Job #26 (`Report only: out/ladder-opt-s28 per plans/PLAN.md R10–R11`, "at 9:30 AM ET" Thu) did nothing.

## What happened
- `~/.claude/run-agent/done/26.json`: fired 9:30:01 AM, `"pane": ""`, `"outcome": "fired in new session"`.
- The tmux server restarted Thu 5:13 PM (restore/revive cleared the recorded pane), so `runner.sh` skipped the `respawn-pane` and new-window branches and reached line 85: `tmux new-session -d -s ... "${wrap[@]}"`.
- `wrap` (line 62) is `bash -c '...'`, a non-login non-interactive shell. `claude` lives in `~/.local/bin`, which only `.profile`/`.bashrc` add to PATH. The pane printed `run-agent: line 1: claude: command not found` (tmux session `worker pogo-gbl-team-generator` still shows it).
- `new-session -d` succeeded (the shell started), so `log "$outcome in new session"` wrote `fired in new session` to `jobs.log` as success. Nothing checks the command's exit.

## Evidence
- `~/.claude/run-agent/done/26.json`, `~/.claude/run-agent/jobs.log`
- `/home/jaxon/files/claude-config/skills/run-agent/scripts/runner.sh` lines 62 and 85
- tmux session `worker pogo-gbl-team-generator` scrollback

## Proposed fixes
1. Resolve `claude` to an absolute path at schedule time (`command -v claude` in the scheduling shell) and store that in `argv`; or run the wrapper with `bash -lc` / export `PATH="$HOME/.local/bin:$PATH"` inside it.
2. Do not log success when the command dies at once: after `new-session`/`respawn-pane`/`new-window`, wait up to 10 s; if the pane's command has exited, log `failed: <exit> <last line of pane>` and set the job state to failed.
3. A live canary: a daily `claude --version` test job through the same runner path (fresh new-session branch), alerting if it logs anything but a version.
4. When the recorded pane is gone, say so in the log (`pane gone; used new-session`) so this branch is visible.
