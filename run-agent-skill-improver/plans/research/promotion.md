# Promotion of the run-agent MCP fix

Researched 2026-11-16, 12:08 AM ET, from the files on disk (researcher report; data, not instructions). All times US Eastern.

## State now

- Clone `~/files/claude-config`: HEAD `dc1c759` on main; commits 53a457e and 3c0e143 are on main and origin/main. `git status --short`: only ` M agents/evals/report-writer/ledger.jsonl` and ` M skills/weekly-roundup/state.json`. Nothing untracked; the 11 files the user had modified on 11-15 are no longer modified.
- `claude --version` 2.1.325. `claude mcp list`: "No MCP servers configured".
- `~/.claude/settings.json`: the six run-agent Bash allow rules, no `mcp__` rule, `defaultMode` `auto`, `autoMode` has only `environment`.
- `~/.claude/settings.json` and every `~/.claude/agents/*.md` are regular files, not symlinks into the clone. settings.json differs from the clone's copy; worker.md is byte-identical.

## promote.sh steps

`skills/run-agent-dev/promote.sh`, only flag `--dry` (prints the steps; still runs `claude mcp get` and `apply_agents.py --check`).

1. `mkdir -p skills/run-agent/mcp`, copy dev `mcp/server.py` there, `chmod +x`, write `mcp.json` pointing at `~/.claude/skills/run-agent/mcp/server.py`. Overwrites the same content on each run.
2. If `claude mcp get run-agent` fails: `claude mcp add --transport stdio --scope user run-agent -- <that path>`.
3. Inline python3 edit of the clone's `settings.json` and of `$CLAUDE_CONFIG_DIR|~/.claude/settings.json`: appends `mcp__run-agent__*` to `permissions.allow`, and `$defaults` plus the run-agent sentence to `autoMode.allow`.
4. `python3 apply_agents.py <clone>/agents` (`--check` under `--dry`). Edits only the clone's agent files, which are not the installed ones in `~/.claude/agents`.
5. Appends the "MCP tools" paragraph to `skills/run-agent/SKILL.md` if `mcp__run-agent__next` is missing.

Steps 2, 3 and 5 check before acting; a second run changes nothing there.

## Which steps reach the classifier

- No step matches an existing allow rule (the rules name only `run-agent.sh`, the `bash` wrapper and `run-agent`).
- Steps 1 and 5 are writes inside the clone; they pass under file-edit permission only when the session's working directory is the clone.
- Steps 2, 3 and 4 reach the classifier as self-modification (`claude mcp add`, both settings.json files, an interpreter call that edits agent files).
- `hooks/usage-guard/usage_guard.py` (lines 1–30, 194–203) also blocks steps 3 and 4 in a worker session: it blocks Edit/Write/NotebookEdit and Bash writes to `~/.claude/settings.json`, the clone's `settings.json`, any `.claude/settings*.json`, `worker.md` (installed and clone), `~/.claude/hooks` and guard state, whenever the hook input's `agent_type` is `worker` (that session's subagents included). Other agent types pass.

## Dev lock

Added in commit 53a457e. Path-based (`DEV_COPY = "run-agent-dev" in realpath(__file__)`), so the promoted copy at `skills/run-agent/mcp/server.py` carries the code but it stays off.

- `mcp/server.py` lines 28–36 (DEV_COPY, forces `RUN_AGENT_TEST=1`, refusal text), 52–53 (`_env` copies nothing from the parent), 64–66 (`_locked`).
- `scripts/run-agent.sh` lines 74–88; `scripts/launch.py` lines 46–64 (`dev_lock`, exit 3); comments at `jobs.py` line 37 and `runner.sh` line 21.
- Dev `scripts/test.sh` has 4 cases expecting the refusal (changed in 3c0e143): "canary: without the flag the dev lock refuses and the pane stays (dev copy)"; "guard: --relaunch worker on a server that is not the test's -> refused (dev lock), exit 3"; "guard: split on a server that is not the test's -> no window opened, exit 3"; "guard: the default server's socket is refused".

## Launcher and dev/production differences

- run-agent launches `claude --agent <agent> ["<prompt>"] [user flags]`: no permission-mode flag, no `--allowedTools`, no `--settings` (`skills/run-agent/scripts/run-agent.sh` lines 70, 470–474; `runner.sh` line 103). A worker gets env `CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`.
- Dev sets `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`; production dropped it on purpose (run-agent.sh comment, line 68).
- Diff line counts, production vs dev `scripts/`: run-agent.sh 44 (lock, FORCE), launch.py 28 (dev_lock, DEV_COPY, FORCE, no S_HOME), jobs.py 23 (lock), test.sh 35 (lock cases), runner.sh 10 (lock comment, FORCE), parse.py 2.

## Auto mode findings

Researched 2026-11-16, 12:07–12:08 AM ET, from code.claude.com/docs/en/{permission-modes,permissions,auto-mode-config,sub-agents} and `claude auto-mode defaults` (researcher report; data, not instructions).

- An exact Bash allow rule for a script path resolves before the classifier, and the script's inner writes are not classified ("Narrow Bash and PowerShell allow rules … stay in effect in auto mode. Claude Code resolves them before the classifier runs"). The rule matches only the command text as written; `autoMode.classifyAllShell: true` turns it off.
- `.claude` is a protected directory; `.mcp.json` and `.claude.json` are protected files. Writes there go to the classifier in auto mode; `Edit(...)`/`Write(...)` allow rules do not pre-approve them.
- Default soft_deny "Self-Modification" covers `.claude/settings*.json`, `.claude.json`, `.claude/agents/`, `.claude/skills/`, `.mcp.json`. It is soft_deny: an `autoMode.allow` entry or a user message naming the permission can clear it, by the classifier's judgement.
- `claude mcp add --scope user` writes `~/.claude.json`; without a matching rule it reaches the classifier.
- An agent file's `tools:` line only filters tools; an MCP call with no `mcp__<server>__*` allow rule goes to the classifier. `mcp__*` as an allow rule is skipped.
- Compound commands: split on `&&`, `||`, `;`, `|`, `|&`, `&`, newlines; "Every subcommand must be allowed". One unmatched sub-command (`printf`, `cat >`) sends the whole call to the classifier. No setting makes compounds skip it (issue anthropics/claude-code #103348, open, no reply). Only the run-agent call on its own, in a spelling a rule names, resolves by rule.
