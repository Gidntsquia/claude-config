# Lifting the usage guard for a round that edits it
Answers: how to lift the usage guard temporarily so a worker can edit it, what the guard-state rule blocks, what guard allow lifts, how hooks are wired and reload, is test.sh.bak stale.

Researched 2026-12-20, 3:55 PM ET, tier `repo`.

## The guard-state rule
Two parts, both only when `is_worker()` is true (usage_guard.py:601-611, called at :623).
- Path rule `protected()` (:190-202), used by `file_hook` (:555-561) for Edit, Write, NotebookEdit, MultiEdit. Paths go through `realpath`. Refuses everything under `~/.cache/claude-guard`, under `HERE` (realpath of the script folder = this clone's `hooks/usage-guard/`) and under `realpath(~/.claude/hooks)`; plus `~/.claude/settings.json`, `~/.claude/settings.local.json`, `<REPO>/settings.json`, `~/.claude/agents/worker.md`, `<REPO>/agents/worker.md`, `~/.local/bin/guard`, any `.claude/settings*.json`.
- Text rule `TAMPER` (:42, checked :322): any Bash/Monitor command whose text holds `.cache/claude-guard`, `claude-guard/`, `guard allow|revoke|recount`, `usage_guard.py` or `usage-guard/guard`, even `git add hooks/usage-guard/usage_guard.py`. Also a command writing a protected path (`tamper()` :218, :327) and guard text in the first 200 lines of a script the command runs, except scripts inside HERE.

## What guard allow lifts
`guard allow <2h|45m|until 9pm>` (max 24 h) writes `~/.cache/claude-guard/<project>/allow`, read only at :333 (Bash launches) and :495 (Agent): it lifts the parallel limit and the daily cap, never the guard-state rule. It refuses inside a Claude session (guard_cli.py:22-36, :81). No file, env var or flag turns off the guard-state rule or the hook; README says the only off switch is deleting the settings entries.

## Wiring and reload
`~/.claude/settings.json` is a regular file, not a symlink, and differs from the repo's; both hold the same 7 guard entries (lines 95-172 in `~/.claude/settings.json`), the three PreToolUse ones with `"onFailure": "block"`. When `~/.claude/hooks/usage-guard/usage_guard.py` is missing, each entry prints one "script missing ... guard is off" message per session and exits 0, so removing the symlink `~/.claude/hooks/usage-guard` turns the guard off at once with no settings edit. `~/.claude/agents` is a symlink to the repo's `agents/`. Docs (code.claude.com/docs/en/hooks): hook edits are picked up by the file watcher; `disableAllHooks: true` turns off every hook, also per run via `--settings`.

## Risk
Because `~/.claude/hooks/usage-guard` links into the clone, a worker's half-done edit runs at once in every session; a syntax error exits 1 and `onFailure: block` blocks every Bash/Agent/Edit call in every session (inferred, not tried).

## Who counts as a worker
`agent_type == "worker"` in the hook input, marker in `~/.cache/claude-guard/sessions/<session_id>`; subagents of a marked session. Any other session or agent name is never guarded (a copy of worker.md under another name escapes).

## Tests
`test.sh` runs in a `mktemp -d` HOME; `test/usage-guard-cases.bats` runs it through `test/fixtures/usage-guard/suite.sh` with `env -i`. `test/run` and `bash hooks/usage-guard/test.sh` pass the text check (scripts in HERE exempt); typing `bats test/usage-guard-cases.bats` is refused (line 29 holds `usage_guard.py`). `hooks/usage-guard/test.sh.bak` (untracked, Nov 30) is a stale older test.sh (real clock, lacks the 11:55 PM case of 18a5c55); safe to delete, but a worker cannot.

## Options for this round
1. Hand-edit both settings.json files: most work, error-prone.
2. `guard allow`: does not lift the guard-state rule.
3. User removes the symlink before, `ln -s` (or `./install.sh`) after: one command each, global and immediate; workers elsewhere unguarded meanwhile.
4. Frozen copy of the hook alone: TAMPER still blocks `git add` of guard files; worker.md still protected.
5. Worker started with `--settings` holding `{"disableAllHooks": true}`: this session only, but drops run-agent's UserPromptExpansion hook and edits still run live elsewhere.
6. Plain `claude` or another agent name: escapes, loses worker role, and shows the hole.
Researcher's pick: user replaces the symlink with a frozen copy (`rm ~/.claude/hooks/usage-guard && cp -r ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard`), starts the worker with `--settings ~/guard-off.json` (`{"disableAllHooks": true}`), and after the evaluator passes restores the link (`rm -rf ~/.claude/hooks/usage-guard && ln -s ~/files/claude-config/hooks/usage-guard ~/.claude/hooks/usage-guard` or `./install.sh`, then `./install.sh --check`). Not tried.
