# Budget guards and human overrides for coding agents
Answers: how to keep a coding agent token-efficient under a budget, what has measured results, how a user can OK a blocked hook action the agent cannot forge, what permissionDecision ask does in auto mode.

Researched 2026-12-20, 3:54 PM ET, tier `external`. Claude Code installed: 2.1.353.

## Hook decisions (code.claude.com/docs/en/hooks, "Decision control")
- PreToolUse `hookSpecificOutput.permissionDecision`: `allow`, `deny` (reason shown to Claude), `ask` (prompts the user; reason can appear in the prompt), `defer` (only under `-p`; interactive falls back to the normal flow). Precedence deny > defer > ask > allow. Exit 2 blocks even if JSON says allow.
- `ask` in auto mode goes to the user's permission prompt, not the classifier, except calls Claude Code's own checks flag. In a `-p` run `ask` ends as a denial (so autopilot's headless builders would see it as a block). Docs say nothing on `ask` inside subagents or a `--agent` session; a `claude --agent worker` pane is an ordinary interactive session.
- `additionalContext` (inside `hookSpecificOutput`) reaches Claude as a system reminder next to the tool result; 10,000 characters per string.
- PermissionRequest returns `decision.behavior` allow/deny plus `updatedPermissions`; PermissionDenied fires on auto-mode denials.
- The guard today blocks with `sys.exit(2)` (`block()`, usage_guard.py:135-138) and emits only `permissionDecision: "allow"` with a note (:550). `guard allow` refuses whenever `CLAUDECODE`/`CLAUDE_CODE_ENTRYPOINT` is set or a parent is `claude` (guard_cli.py:22-35), and the hook blocks a worker command naming `guard allow`, so `! guard allow 2h` in the worker's pane is probably refused too (not tried): approval needs a separate terminal.

## Cost signals Claude Code exposes
`/usage`, `/cost`; status-line JSON `cost.total_cost_usd`, `context_window.*`, `rate_limits.five_hour`/`seven_day`; OTel `claude_code.cost.usage`, `claude_code.token.usage`, event `claude_code.api_request` with `cost_usd` and token fields. The model sees these only if a hook or file passes them on.

## Approaches to token efficiency under a budget
- Remaining budget shown in context (Budget Tracker / BATS, arxiv 2511.17006): with the tracker, ReAct at 50 calls beat ReAct at 100 (12.8% vs 12.6%); raising the cap alone did not help.
- Pre-run cost estimate after exploring the repo: "budget alerts" avoided about 31% of execution cost (arxiv 2604.22750).
- Developer-written skills aimed at known waste patterns (overlapping retrieval, near-duplicate scripts, rerunning tests; up to 22.75% of cost): up to 41.73% less cost; agent-written skills about half as well (arxiv 2609.30725).
- TokenEconomizer: 18-31% lower cost on 277 SWE-bench tasks (vendor figure).
- Lower effort: cheaper but 1.8-10.3 points lower Pass@1.
- Hard caps stop spend (51 of 51 `-j 4` suite runs blocked) but no source measures what the agent does next; written rules alone: evidence against (suite-growth-proven-fixes.md).
- Pattern: showing the budget and an action's price before acting beats a wall met at the end. Researcher's pick: keep the cap as backstop; add early warnings that carry per-action cost and a cheaper alternative.

## Human override the agent cannot forge
(a) out-of-band approval (CIBA, phone, signed token); (b) hook returns `ask` so Claude Code's own prompt appears, answered only by a keypress; (c) UserPromptSubmit hook turning a typed phrase into a one-shot grant (forgeable via `tmux send-keys` unless blocked); (d) a command outside Claude (today's `guard allow`). Researcher's pick: (b) for blocks the user may approve (daily cap overrun etc.), keep exit-2 deny for the guard-state rule, optionally a one-shot grant file keyed by the approved command's hash.

unverified: `ask` from a PreToolUse hook in a `claude --agent worker` session and inside a subagent — docs silent; next probe: a scratch hook returning ask in a scratch HOME. Requirement: if the prompt appears, the approval path is `ask`; else the worker's block line names a one-line command the user runs in another pane.
