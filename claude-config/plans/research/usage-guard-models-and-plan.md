# Which models workers' launches use, and how the guard can hold a launch plan
Answers: which headless launches workers made this month and on which model, which must keep their model, how the guard can require a cheaper model, where a per-session launch plan can live out of the worker's reach.

Researched 2026-12-20, 4:31 PM ET, tier `repo`. Script: /tmp/claude-1000/s/717220657436/scratchpad/log.py.

## Launches 2026-11-19 to 12-20 (guard log ALLOW lines)
1. judge-loop.py commands: claude-config 34, deadlock-mod 50, terminal-pet 16, plus about 10 deadlock wrappers calling it; judges run on Opus (session.py:15-28 hardcodes it).
2. terminal-pet `scripts/capy_panel.sh` judge rounds, about 45 lines with wrappers; Opus (capy_panel/common.py:82-83).
3. `skills/restore-sessions/evals/e2e.sh`, 14: haiku sessions, sonnet driver (`RS_E2E_MODEL`, e2e.sh:3,18,103).
4. Fresh readers `claude -p --tools Read,Grep,Glob`: claude-config 12-19/20, 14, all `--model opus`; deadlock-mod 12-20, 5 with no `--model` (sonnet).
5. report-writer `-p --agent report-writer` (terminal-pet), 3, Opus from its agent file.
6. autopilot orchestrator, 2, sonnet.
7. Interactive `claude --agent planner|worker` tmux starts, 9, agent-file models.
8. Probes, 2.
With no `--model` a headless launch gets sonnet (settings.json `"model": "sonnet"`, no ANTHROPIC_MODEL).

## Must keep their model
judge-loop judges (SKILL.md:58 "A judge is a headless session on Opus at medium effort"); report-writer on Opus (`KEEP` usage_guard.py:37, commit 49c58af); e2e.sh (already haiku/sonnet; lowering the driver tests on a weaker model than users run). Nothing requires Opus for fresh readers.

## Ways to set a model
1. Required-flag rule like the budget flags (shellscan.py `NEED` :16, `claude_args` :418); `CLAUDE_GUARD_FLAGS` only reaches scripts that read it (:550, :583, :830), and none do.
2. `ANTHROPIC_MODEL` via SessionStart `CLAUDE_ENV_FILE`: below `--model` in priority, so it changes only launches with no `--model`, which already get sonnet.
3. PreToolUse `updatedInput` on Bash: replaces the command string only, not a script's argv; can be denied in auto mode after review.
Researcher's pick: block a direct `claude -p` asking for `--model opus|fable` and name the sonnet command, with a KEEP list for agents (report-writer); judges, e2e.sh and report-writer keep their model; lowering judges is a judge-loop decision for the user.

## Per-session plan storage
Today: `~/.cache/claude-guard/sessions/<session_id>` empty marker for worker sessions (:601-610); per project `<date>.count`, `.fe`, `.dispatched`, `allow`, `live/`, `runs/`, `confirm/`. SessionStart gets `session_id`, `agent_type`, `source`. The worker cannot write under `~/.cache/claude-guard` (TAMPER :42, file_hook :190-200); the CLI refuses allow/recount inside Claude (README:89).
Design found (Cookbook reserve-then-refuse + Roo human reset): (1) before its first launch the worker appends `## Launch plan — <time> ET` to plans/WORKER_NOTES.md, one line per criterion and `Total: N`; (2) on the first launch the hook reads Total, writes `~/.cache/claude-guard/<project>/plan/<session_id>.json` (total, used, time), ignores later edits; no section → block saying to write one; (3) launches past the plan are blocked with the count; (4) only the user raises it (terminal command or pane prompt). Held per session in total, not per criterion (the guard cannot tell which criterion a command serves). The daily cap of 30 still applies. Unchecked: whether a run-agent relaunched worker inherits the day's plan.
