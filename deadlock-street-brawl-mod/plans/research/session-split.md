# Splitting a refactor across worker sessions (researched 2026-12-12, about 11:18 PM ET)

Answers: Is splitting a large refactor across several coordinated sessions more token efficient than one long session, how can a worker split work, which model and effort per phase, prompt-cache and pricing facts.

## Verdict

The evidence does not falsify the claim for sequential sessions with a file hand-off. It does falsify it for parallel subagents or worktrees. The measured data suggest the bigger, more reliable saving is the effort level per phase, not the number of sessions. Nothing found compares sequential sessions with one long session on a refactor.

## Means the worker has

- `mcp__run-agent__run` / `run-agent.sh`: each run is a fresh `claude --agent` session that replaces the caller's tmux pane, so the coordinator does not stay open. `--model opus --effort medium` are real flags. Results come back as `plans/WORKER_NOTES.md` and git commits on the same tree. Sessions run one after another; from an agent nothing runs in parallel (`~/.claude/skills/run-agent/SKILL.md:39-46,67-75`; `~/.claude/agents/worker.md:129,144-160`).
- Agent tool: the worker may start only `helper` (Sonnet, low) and `report-writer`; the usage guard rewrites other types. Opus-on-medium sub-sessions are not possible through Agent (`worker.md:7,101-113`; `~/.claude/hooks/usage-guard/usage_guard.py:499,527-542`).
- Headless `claude -p` from Bash: needs `--max-budget-usd` and `--max-turns`, at most 2 at once, 30 launches a day; the coordinator stays open while it waits.
- `worker.md`'s default is Sonnet on medium; Opus on medium is passed as flags on the run. A relaunch or usage-limit handoff copies the session's model and effort.
- No token or dollar figures for past worker sessions on this repo are recorded. Unverified: the actual tokens per worker session here (transcripts not read).

## Pricing and cache

- Per MTok (https://platform.claude.com/docs/en/about-claude/pricing): Opus 5.5 input $4, 5-min cache write $5, 1-h write $8, cache read $0.20, output $20; Sonnet 5.5 is half of each.
- Cache lifetime in Claude Code: the main conversation on a subscription gets 1 hour; subagents, forks and compaction 5 minutes (https://code.claude.com/docs/en/prompt-caching).
- A subagent warms its own cache. A new session after a commit starts cold: about 50k tokens, roughly $0.25 to $0.40 on Opus.
- Compaction invalidates the conversation cache and can lose "subtle but critical context"; Anthropic: "compaction isn't sufficient" for multi-session builds (https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
- Re-reading a long context: 400 requests at 150k tokens is about $12 on Opus 5.5.

## Session split vs one long session

- For: Anthropic measured an Opus orchestrator with Sonnet subagents at about a third less than one Opus session per part, at the same score, on work larger than one context window (https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence).
- Against: for "one dependent chain, or fits in a single context without a long cost tail", one model at lower effort "came out ahead in every case measured". Multi-agent research used about 15x the tokens of chat, and the same post says coding has "fewer truly parallelizable tasks" (https://www.anthropic.com/engineering/multi-agent-research-system). AgentForge: 2.7x a single agent on SWE-bench Lite (arXiv 2604.13120). Cognition argues for one linear agent, without measurements.
- Here: the two big files are about 60k tokens; the phases are sequential and touch the same files. Fresh sequential sessions save the re-read and compaction cost: a moderate share, not a multiple. Parallel subagents would cost more and risk conflicting edits.

## Session plan

Four sequential worker sessions chained by `mcp__run-agent__run`, each handing the next the Next section of `plans/WORKER_NOTES.md` and its commits. No parallel subagents, no worktrees.

1. S1: baselines at HEAD first (the golden replay JSON over the 21 logs, the `SBH_STAMP`-fixed bundle); then the comment and name pass, dead scripts deleted, lint config. Gate: identical bundle for comment-only edits, golden replay, `npm run check`.
2. S2: split `core.ts`, break up `call058`. Gate: `npm run check`, golden diff of 0, normalised bundle compare.
3. S3: split `main.ts`, the state object for the 60 `let`s, split `step`. Gate: as S2, plus one in-game match by the user.
4. S4: shrink the yardstick, clean the scripts. Gate: `npm run check`, rules 14 differences all 0, the report replay.

Each session is handed its plan group, the golden file and baseline bundle paths, the seam table in `refactor-audit-0514.md`, and the lint config. No phases can run in parallel: the name pass and the splits touch the same files, `main.ts` imports the core modules, the scripts import core exports.

## Model and effort

- Effort applies to thinking, text and tool calls; medium is Opus 5.5's default (https://platform.claude.com/docs/en/build-with-claude/effort).
- SWE-bench Pro, Opus 5.5: low 87.4% at $0.11 a task, medium 92.8% at $0.21, high 95.3% at $0.29. Sonnet 5.5 on high: 87.6% at $0.11.
- "the bill is decided by the tasks the cheaper model fails". For checkable tasks, low with a re-run of failures on high reached about 97% at $0.17.
- No evidence specific to renames or file moves.

Recommended by the researcher: Opus on medium for S2 and S3, Opus on low for S1 and S4 with a step up to medium when a gate fails.
