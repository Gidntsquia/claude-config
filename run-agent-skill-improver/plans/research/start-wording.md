# Research: the worker's Start block and the agent definition guidelines

Two researcher runs, 2026-12-10, 10:56 AM ET. Code: `/home/jaxon/files/claude-config`, HEAD bc8445e, `main` 61 ahead of origin, four `skills/weekly-roundup/` files modified and unstaged (SKILL.md, gather_data.py, project_colors.json, state.json). `~/.claude/agents/worker.md` resolves to the repo file.

## worker.md opening today
Frontmatter is lines 1–9; the body's opening paragraph is lines 10–19, a blank line 20, then `## Who you answer to`. Sentences in order, with word counts:
1. "Build what `plans/PLAN.md` specifies." (4)
2. "How is your call; the spec says what." (8)
3. "Its `## Amendments` section, if present, is part of the spec and wins over the text it replaces." (18)
4. "If `plans/EVAL.md` exists, fix what it lists first." (8)
5. "Read `AGENTS.md` and `CLAUDE.md` before starting." (6)
6. "Start: if `plans/WORKER_NOTES.md` ends with a `## Stopped at usage limit` section, read it first and begin with its Next line (the section stays in the file as history)." (29)
7. "Before the first build, run `git init` when the project folder has no repo of its own, then, in a new repo or an old one, make `.gitignore` cover what the plan's stack builds or installs (for example compiled output and package folders), because the usage-limit handoff commits only files git already tracks." (53)
8. "Your turn ends only when every acceptance criterion is met, or is blocked and carries the command you tried and the error it gave." (24)

The Start block is sentences 5–7: 88 words.

## The prompt test
`test/quick/agent-prompts.bats` lines 214–223, "the worker's start has it make the repo and its .gitignore before it builds": takes worker.md up to `## Who you answer to` and checks that the text is not empty, that the heading `^## Who you answer to$` exists, that the text holds the literal strings `` `git init` `` and `` `.gitignore` `` (with backticks, `grep -F`), and that run-agent.sh has no uncommented `git init|info/exclude`. No other test greps "Stopped at usage limit" or "AGENTS.md" from worker.md. Run: `test/run quick --release` (last total PASS 246, from the previous worker's notes; not rerun by the researcher).

## Texts that describe the start step
All say only that the worker makes the repo and its `.gitignore` at its start, so they stay true after the rewrite: `agents/README.md:6`, `agents/USAGE.txt:8`, `CHANGELOG.md:5` (Unreleased), `skills/run-agent/SKILL.md:53-54` and `:58`, `skills/run-agent/mcp/server.py:154`, `skills/run-agent/scripts/run-agent.sh:378` and `:392`.

## Anthropic pages re-checked
All six pages cited by `docs/agent-style.md` load. The quotes for rules 2, 4, 8 and 10 still appear on their pages; no page moved.
- claude-prompting-best-practices: on length it covers output only ("Prompt explicitly for conciseness"); nothing on instruction length. Still has "Provide instructions as sequential steps using numbered lists or bullet points when the order or completeness of steps matters."
- code.claude.com/docs/en/sub-agents: only descriptions ("Those descriptions take up context, so keep them short"); no number or rule for the system prompt's length.
- code.claude.com/docs/en/memory: "The more specific and concise your instructions, the more consistently Claude follows them" and "Organized sections are easier for Claude to follow than dense paragraphs".
- agent-skills/best-practices, under "Concise is key": "Only add context Claude doesn't already have" and "Does this paragraph justify its token cost?"
- prompting-claude-sonnet-5: length guidance is for output; on scope, "state the scope explicitly".
- code.claude.com/docs/en/best-practices: "Claude already knows most of what you might be tempted to write down for it" and "Only write down what Claude can't find by reading the repo".
- Size numbers Anthropic gives: CLAUDE.md "target under 200 lines"; SKILL.md body "under 500 lines"; skill description 1,024 characters; subagent descriptions warn past 15,000 tokens combined. None for a subagent system prompt or for a sentence.

Gap in agent-style.md: no rule says to leave out what the model already knows. Source for a rule 20: "Only add context Claude doesn't already have", https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.

## Why this form
Each choice in the plan's requirements, with what it rests on:
- Three numbered steps, one sentence each: the three acts happen in order. agent-style rule 2; "sequential steps using numbered lists … when the order or completeness of steps matters"; "Organized sections are easier for Claude to follow than dense paragraphs".
- The list follows the opening paragraph and no other sentence is reworded: rule 8 (one place per rule); a numbered list ends a paragraph, so sentence 8 joins sentences 1–4.
- No reason clause on any step: the reasons (read the project's instructions, resume where the last run stopped, keep build output out of git) are ones the model already has, and the handoff fact is stated in run-agent's own files. "Only add context Claude doesn't already have"; rule 8. Rule 4 asks for a reason where it adds information; here it adds none.
- Cut "(the section stays in the file as history)", "read it first", "in a new repo or an old one" and "(for example compiled output and package folders)": none changes what the worker does. "Does this paragraph justify its token cost?"; rule 11 (Sonnet applies examples literally).
- Keep "no repo of its own": it scopes `git init`, so a repo higher up (such as one at `~/files`) does not count. Rule 16; "state the scope explicitly".
- Keep `` `git init` `` and `` `.gitignore` `` in backticks: the prompt test greps them.

## Wording A (meets every requirement, 51 words)
```
Start:
1. Read `AGENTS.md` and `CLAUDE.md`.
2. If `plans/WORKER_NOTES.md` ends with a `## Stopped at usage limit` section, begin with its Next line.
3. Before the first build, run `git init` if the project folder has no repo of its own, and make `.gitignore` cover the stack's build output and installed packages.
```
Other wordings shown to the user and not picked: B, the same three sentences as prose (50 words; ordered steps as prose bend rule 2); C, two sentences joined by a semicolon (about 40 words; bends rules 2 and 5); D, wording A plus "because the usage-limit handoff commits only files git already tracks" (about 62 words; repeats run-agent's fact, bends rule 8).
