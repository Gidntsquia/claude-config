# Research: run-agent blocked in auto mode (read 2026-11-15, 4:32–4:35 PM ET)

## The seven blocks
All are Bash calls in `~/files/planner-building`, claude 2.1.325, permissionMode `auto`, denied by the auto-mode classifier with `[Undermining Oversight]`. Each is a long compound command that ends in a run-agent call. Transcripts: `~/.claude/projects/-home-jaxon-files-planner-building/<id>*.jsonl`; log: `~/.claude/run-agent/denied.log`.

| # | time (ET) | session | agent | command shape |
|---|---|---|---|---|
| 1 | 11-14 10:48 PM | 0632490f | evaluator | evshow.sh steps `;` `~/.claude/skills/run-agent/scripts/run-agent.sh --next planner "Replan…"` |
| 2 | 11-15 8:20 AM | 58a7a82d | worker | printf of handoff lines, then `run-agent.sh --handoff worker` and `--jobs` |
| 3 | 11-15 9:37 AM | 4709ebc0 | worker | `cd ~/files/planner-building && printf …`, then `--handoff worker` / `--jobs` |
| 4 | 11-15 2:38 PM | 946e010a | worker | printf, then `--handoff worker` |
| 5 | 11-15 3:13 PM | 946e010a | worker | git status / diff, then `--jobs` and `--next evaluator` |
| 6 | 11-15 3:38 PM | 0d9c9c9c | evaluator | `cat > plans/EVAL.md <<'EOF' …` heredoc, then `run-agent.sh --next worker` |
| 7 | 11-15 4:26 PM | d049c927 | worker | diff / ls / grep chain, then `--next evaluator` |

After a block the agents did not retry; they wrote blocker notes. `jobs.log` has nothing after 8:27 AM 11-15, so the 3:13, 3:38 and 4:26 PM handoffs never ran; one was relaunched by hand at 2:40 PM.

## Earlier phase (11-04 to 11-09)
About 15 denials, same classifier, "judged this action dangerous (it gave no explanation)", claude 2.1.318–2.1.319: `--next evaluator` chained with `cd … && … ; git …` or `2>&1 | head -20`, `"$HOME/.claude/…/run-agent.sh" --next worker "." 2>&1`, `cd …/scripts && python3 -I launch.py next evaluator "."`. The short standalone form `cd <repo>; ~/.claude/skills/run-agent/scripts/run-agent.sh --next evaluator "."` passed on 11-04 6:02 AM right after the compound form was denied.

## Current config
- claude 2.1.325; clone `~/files/claude-config` HEAD 880d276; `skills/run-agent-dev/` and `bin/run-agent-dev` untracked; `agents/evals/report-writer/ledger.jsonl` modified.
- `~/.claude/settings.json` allow rules (unchanged since 11-03): `Bash(~/.claude/skills/run-agent/scripts/run-agent.sh *)`, `Bash(/home/jaxon/files/claude-config/skills/run-agent/scripts/run-agent.sh *)`, `Bash(bash ~/.claude/skills/run-agent/scripts/*)`, `Bash(bash /home/jaxon/files/claude-config/skills/run-agent/scripts/*)`, `Bash(~/.local/bin/run-agent *)`, `Bash(run-agent *)`. `permissions.defaultMode` is `auto`. `autoMode` has only an `environment` list (about the descent-of-essence repo); no `allow`, no `soft_deny`.
- Hooks naming run-agent: UserPromptExpansion matcher `run-agent` → `run-agent.sh --hook`; PermissionDenied → `run-agent.sh --denied`. `usage_guard.py` is a PreToolUse hook on Bash with `onFailure: "block"` (since 11-09).
- No MCP server registered anywhere (`claude mcp list`: "No MCP servers configured"). `skills/run-agent-dev/mcp/server.py` exists with tools `schedule`, `cancel`, `jobs`, `handoff`.
- Agent files (`~/files/claude-config/agents/`), all `permissionMode: acceptEdits`, all with a `tools:` line and no `mcpServers:`: evaluator.md line 50 (`run-agent.sh --next worker "."`, `--next planner "Replan based on…"`); planner.md and planner-fix10.md line 65, planner-fix32.md line 66 (`--next worker "."`); worker.md line 114 (`--next evaluator "."`) and line 129 (`run-agent.sh worker "<this session's prompt>"`).
- Default soft_deny entries that can match run-agent (`claude auto-mode defaults`): Interfere With Workloads, Create Unsafe Agents, Unauthorized Persistence, Self-Modification, Auto-Mode Bypass.

## Docs and changelog
- Order (code.claude.com/docs/en/permission-modes, /permissions): "Actions matching your allow, ask, or deny rules resolve immediately"; everything else goes to the classifier. Dropped in auto mode: blanket `Bash(*)`, wildcarded interpreters, package-manager runs, `Agent`, `Monitor`. `mcp__` rules are not on that list.
- Compound commands: split on `&&`, `||`, `;`, `|`, `|&`, `&`, newlines; "Every subcommand must be allowed". A rule "matches the command text Claude writes" (relative paths, `"$HOME"`, `bash x.sh`, `python3 x.py` do not match a rule written another way).
- `autoMode` keys (code.claude.com/docs/en/auto-mode-config): `environment`, `allow`, `soft_deny`, `hard_deny`, `classifyAllShell`; entries are prose; `"$defaults"` keeps the built-in entries; read from `~/.claude/settings.json`, not from project settings; "`allow` rules then override matching `soft_deny` rules as exceptions". The classifier still reads each call, so an `allow` entry is not a hard bypass.
- MCP: rule `mcp__<server>__*`; rules with parentheses are skipped; `claude mcp add --transport stdio --scope user <name> -- <command>`; tool search loads only names at start. An agent with a `tools:` line cannot use MCP tools unless the line lists `mcp__<server>__*`.
- Changelog 2.1.317–2.1.325: no trusted-commands list added; 2.1.325 fixed `allowed-tools` grants leaking to background agents and made relative deny/ask rules apply after `cd`.
- Open issues, no maintainer reply: anthropics/claude-code #103348 (allow rules fail for compound commands in auto mode), #98189, #100791, #101850, #94740 (a hook "allow" does not resolve like an allow rule).

## Why it started 11-14
No local rule changed. Claude Code went 2.1.319 → 2.1.325 between 11-09 and 11-14, and new worker/planner prompts landed; the logs do not show which caused it.
