---
paths:
  - "agents/**"
  - "helper-mcp/**"
  - "wiki/**"
---

# The wiki quotes agent files.

- `wiki/` is its own git repo (the GitHub wiki). After changing a line of `agents/*.md` that the wiki quotes, run `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes`, and commit inside `wiki/`.
- The researcher's count: `agents/researcher.md` starts `agents/researcher/lookups.py` from `PostToolUse` and `PostToolUseFailure` hooks in its frontmatter (found through `readlink -f "$HOME/.claude/agents/researcher.md"`, as the planner finds its server, so it also works when agents are linked file by file). Seen on Claude Code 2.1.357 (2026-12-23): the hook fired from `--agents` JSON and from a Markdown file in this trusted clone's `.claude/agents/` in a `-p` session (in a folder never trusted it is skipped, with a line in the debug log only); from `~/.claude/agents/` it fired too, for a researcher a `-p` planner started (Claude Code 2.1.357, 2026-12-23, 4:39 PM ET).
- `agents/plan-checker.md` is the worker's check before a hand-off; `agents/checker.md` is the unattended run's and has the Write tool. A worker's `Agent(plan-checker)` call is rewritten to `helper` by an installed guard older than this change, so until the change is on `main` of the installed clone the check runs as `helper` on Sonnet (2026-12-23).
- `wiki/Workflow.md` quotes the evaluator's "A live window opens when …" line: it changed with phone mode as the default (2026-12-23).
- The finder reads `Replaced by: ` and `Corrected by: ` only in a research file's first 10 lines (`MARKS_WITHIN`), under the `Answers: ` line: further down a file about these marks quotes them.
- The worker's wait reminder: a worker file's frontmatter starts `agents/worker/wait.py` from `PostToolUse` and `PostToolUseFailure` hooks for Bash, found through `readlink -f "$HOME/.claude/agents/worker.md"` like the researcher's count (`game/worker.md` uses the same path, so it needs the installed `agents/`). It skips calls that carry `agent_id` and background calls, whose `duration_ms` is a few ms. `test/agents.bats` pipes made-up JSON into it; that Claude Code fires it from an installed worker file was not seen (2026-12-28). `wiki/Workflow.md` no longer says the planner asks how to tell the result is right (2026-12-28).
- Agent files were held against code.claude.com/docs/en/sub-agents and the prompting best-practices page (2026-12-28): a description says when to use the agent and stays short, because every session's agent list carries it; an agent on Fable that the user watches (planner, director) opens with a line of text beside its first tool call.
