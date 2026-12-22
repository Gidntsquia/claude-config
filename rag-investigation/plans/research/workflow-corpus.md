# The planner workflow's files and the past-plans corpus
Answers: which files the planner, worker and evaluator read; how many plans files exist across projects; research repeated across projects

Researched 2026-12-09 14:03 ET by the researcher subagent, read-only.

## Agent files

- /home/jaxon/files/claude-config/agents/planner.md, worker.md, evaluator.md, researcher.md, helper.md; style doc /home/jaxon/files/claude-config/docs/agent-style.md; wiki /home/jaxon/files/claude-config/wiki/ (9 pages).

## What the planner reads today

- Step 1 (planner.md:21-22): skims README, AGENTS.md and plans/ of the current project and carries over plans/EVAL.md.
- Step 4 (planner.md:49): sends a fact list to the researcher.
- Step 5 (planner.md:65): archives the old PLAN and EVAL.
- The researcher reads only the files a fact names (researcher.md:13, 22).
- Neither reads another project's folder.

## Corpus

- 36 folders under /home/jaxon/files have a plans/ directory; 1,677 .md files, 11,098,080 bytes in all.
- PLAN*.md: 32 files, 338,698 B. EVAL*.md at top level: 46, 103,363 B. WORKER_NOTES*.md: 30, 873,852 B. research/*.md: 283, 904,006 B (237 of them in assistant-agent). archive/*.md: 896, 5,372,972 B.

## Retrieval already in place

- Only the helper's MCP server `helper-wiki` (agents/helper.md:12-13, /home/jaxon/files/claude-config/helper-mcp/server.py); its wiki_search (server.py:122-130) is a case-insensitive substring match over wiki lines, no embeddings, capped at 200 hits.
- The planner uses no lessons-learned or memory file.

## Rules that bear on a proposal

- /home/jaxon/files/claude-config/AGENTS.md:15: "No file that installs into `~/.claude` names the author's own repos or projects". The projects root is the `projects` key of ~/.claude/claude-config.json (/home/jaxon/files).
- No rule in AGENTS.md or README.md limits new dependencies or MCP servers; settings.json:70 has a `deniedMcpServers` list.

## A. Walk-through case (the user's choice): agent-design rules re-derived

- Earlier file: /home/jaxon/files/evaluator-building/plans/research/agent-design.md:1, dated 2026-11-15.
- Later file: /home/jaxon/files/worker-building/plans/research/agent-definition-practices.md:1, dated 2026-11-16; it re-derived agent-design rules a day later, and its title says it was taken from assistant-agent's research.

## B. Repeats found across projects

- Research repeat 1, Deadlock API, three times: deadlock-street-brawl-mod/plans/research/build-prediction.md:5 and drafts-yardstick.md:7,27 first; then deadlock-street-brawl-helper/plans/research/patch-and-api.md:15 and deadlock-optimal-build-finder/plans/research/patch-11-30-refresh.md:9, both 2026-12-05.
- Research repeat 2, agent-design practices: the two files under heading A.
- Repeated `## Ask` questions: none found in the 36 current PLAN.md files; archived PLANs were not searched.
