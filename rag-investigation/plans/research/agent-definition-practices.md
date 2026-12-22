# Agent definition practices: what Anthropic and others publish, and what agent-style.md's 20 rules miss
Answers: best practices for writing agent definitions and skills; hardcoded script paths in an agent file; how an agent reaches a skill's script; rules missing from agent-style.md

Researched 2026-12-11, 9:12–9:17 AM ET, by two researchers (Anthropic's pages; other publishers). The 20 rules are in `/home/jaxon/files/claude-config/docs/agent-style.md`.

## How an agent reaches a skill's script without its path

- Sub-agents page (https://code.claude.com/docs/en/sub-agents, 9:16 AM ET): frontmatter field `skills`: "The full skill content is injected, not only the description. Subagents can still invoke unlisted project, user, and plugin skills through the Skill tool". Preloads "up to the first 32 distinct names". The page does not say whether `skills` preloads for a `claude --agent` main session.
- Documented frontmatter fields: name, description, tools, disallowedTools, model, permissionMode, maxTurns, autoCompactWindow, skills, mcpServers, hooks, memory, background, omitClaudeMd, effort, isolation, color, initialPrompt, experimental.
- Skills page (https://code.claude.com/docs/en/skills, 9:16 AM ET): `${CLAUDE_SKILL_DIR}` is "The directory containing the skill's `SKILL.md` file", substituted "in the skill's markdown content and in Bash rules in the `allowed-tools` frontmatter"; agent files are not mentioned. Documented pattern: `allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)` and a body line ``Run `"${CLAUDE_SKILL_DIR}/scripts/render.sh" <csv-file>` ``.
- Ways found: (1) `skills: [research-catalog]` in frontmatter; (2) the prompt names the skill and the agent calls it through the Skill tool; (3) an MCP tool; (4) a command on PATH; (5) `${CLAUDE_SKILL_DIR}`, which works only inside SKILL.md and `allowed-tools`.
- Researcher's recommendation: the agent file names only the skill; the path appears only in SKILL.md as `"${CLAUDE_SKILL_DIR}/scripts/catalog.py"`.
- Agent Skills open spec agrees (https://agentskills.io/skill-creation/using-scripts, 9:12 AM ET): "Use relative paths from the skill directory root … The agent resolves these paths automatically — no absolute paths needed"; "`--help` output is the primary way an agent learns your script's interface"; exit codes are documented in `--help`.

## What Anthropic says about literal paths, commands and numbers

- No Anthropic page read warns against literal paths, commands or numbers in a system prompt or agent file; several recommend them. Memory page (https://code.claude.com/docs/en/memory): instructions "concrete enough to verify: … 'Run `npm test` before committing'". Claude Code best practices (https://code.claude.com/docs/en/best-practices): list "the exact test, typecheck, and lint commands".
- Skill best practices (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): "justify and document configuration parameters to avoid 'voodoo constants' (Ousterhout's law). If you don't know the right value, how will Claude determine it?"; checklist "No 'voodoo constants' (all values justified)". Examples use paths relative to the skill folder (`python scripts/analyze_form.py`).
- Memory page: `/doctor prompt-audit` looks for "references to files or commands that don't exist".

## Where other publishers put such values

- Sources disagree. agents.md, Codex's AGENTS.md docs and GitHub's analysis of 2,500 agents.md files write exact commands and flags in the file ("Include flags and options, not just tool names", https://blog.github.com/ai-and-ml/github-copilot/how-to-write-a-great-agents-md-lessons-from-over-2500-repositories/).
- HumanLayer (https://www.humanlayer.dev/blog/writing-a-good-claude-md; quotes through a fetch summary): "Don't try to stuff every command Claude could possibly need to run in your `CLAUDE.md` file"; "Prefer pointers to copies".
- Agent Skills keeps the script in its skill behind a relative path; Google ADK fills values in with `{var}` from session state (https://adk.dev/agents/llm-agents/); Codex keeps a limit in config (`project_doc_max_bytes`).

## Practices the 20 rules miss: Anthropic's pages

Each: rule, quote, page. Pages: memory = https://code.claude.com/docs/en/memory; cc-bp = https://code.claude.com/docs/en/best-practices; sub = https://code.claude.com/docs/en/sub-agents; skill-bp = https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices; skills = https://code.claude.com/docs/en/skills; bea = https://www.anthropic.com/engineering/building-effective-agents; fable = https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2; prompt-bp = https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.

- (a) Instructions concrete enough to verify — "Write instructions that are concrete enough to verify" — memory
- (b) Remove contradictions; no references to missing files — "if two instructions contradict each other, Claude may pick one arbitrarily" — memory
- (c) A must-always rule goes in a hook — "If something has to happen every time, make it a hook, a deny rule, or a managed setting." — cc-bp
- (d) Enforce limits with `tools`, not prompt text — "that limit is enforced by Claude Code rather than requested in a prompt" — cc-bp
- (e) One focused job per subagent, least tool access — "each subagent should excel at one specific task … grant only necessary permissions" — sub
- (f) Fixed values get a stated reason — "No 'voodoo constants' (all values justified)" — skill-bp
- (g) Scripts handle their own errors — "handle error conditions rather than deferring to Claude" — skill-bp
- (h) Say whether a script is run or read — "Make clear in your instructions whether Claude should: Run the script … Read it as reference" — skill-bp
- (i) References one level deep; table of contents over 100 lines — "Keep references one level deep from `SKILL.md`" — skill-bp
- (j) SKILL.md under 500 lines — "Keep the `SKILL.md` body under 500 lines for optimal performance." — skill-bp
- (k) Skill descriptions in third person, with when to use — "Always write in third person." — skill-bp
- (l) One term per concept — "Choose one term and use it throughout the Skill" — skill-bp
- (m) No time-sensitive text — "Don't include information that will become outdated" — skill-bp
- (n) MCP tools by fully qualified name — "always use fully qualified tool names to avoid 'tool not found' errors" — skill-bp
- (o) Don't assume packages are installed — "Don't assume packages are available" — skill-bp
- (p) Evaluations first, tested on every model used — "Create evaluations BEFORE writing extensive documentation." — skill-bp
- (q) Validator loops — "Run validator → fix errors → repeat" — skill-bp
- (r) Most important instructions first — "put the most important instructions near the top of `SKILL.md`" — skills
- (s) Tool definitions get prompt-level care — "Tool definitions and specifications should be given just as much prompt engineering attention as your overall prompts." — bea
- (t) Name the routine steps that need no approval — "list the routine steps that it can take on its own" — fable
- (u) Avoid hard style limits — "a hard limit such as 'one instruction per sentence, in 20 words or fewer' can make its prose choppy" — fable
- (v) Examples in tags; a role sentence — "Wrap examples in `<example>` tags"; "Even a single sentence makes a difference" — prompt-bp

## Practices the 20 rules miss: other publishers

Quotes marked (summary) came through the fetch tool's summary, not the page text.

1. Bundled files by a path relative to the skill root — "no absolute paths needed" — https://agentskills.io/skill-creation/using-scripts
2. A script's flags, usage and exit codes live in its `--help` — "`--help` output is the primary way an agent learns your script's interface" — same page
3. Point to the source, don't copy it — "Prefer pointers to copies" (summary) — HumanLayer
4. Leave checks to deterministic tools — "Never send an LLM to do a linter's job" (summary) — HumanLayer
5. Say when to load each reference file — "'Read `references/api-errors.md` if the API returns a non-200 status code' is more useful" — https://agentskills.io/skill-creation/best-practices
6. Keep a Gotchas section — "When an agent makes a mistake you have to correct, add the correction to the gotchas section" — same page
7. Teach a method, not one answer — "teach the agent *how to approach* a class of problems, not *what to produce*" — same page
8. Remove contradictions — "contradictory or vague instructions can be more damaging" (summary) — https://developers.openai.com/cookbook/examples/gpt-5/gpt-5_prompting_guide
9. Say when and why to use each tool — "explain _when_ and _why_ the agent should use them" — https://adk.dev/agents/llm-agents/
10. State stop conditions — "clearly state the stop conditions of the agentic tasks" (summary) — OpenAI GPT-5 guide; overlaps rule 15
11. Show a real example — "One real code snippet showing your style beats three paragraphs describing it" — GitHub blog
12. Commands with full flags early in the file — "Include flags and options, not just tool names" — GitHub blog; pulls against keeping the path out of the agent file

## Not checked

- Whether `skills:` preload works for a `claude --agent` main session, and whether `${CLAUDE_SKILL_DIR}` is filled in for a preloaded (not invoked) skill.
- The Sonnet 5 prompting page; the whole prompting-best-practices page (grep only); the middle of the skills page; the two engineering posts beyond extracted quotes.
- OpenAI's "A practical guide to building agents" (the PDF would not extract); other GPT-5-family guides; the ADK tools page; Simon Willison; Hamel Husain; agentskills.io's evaluating-skills and optimizing-descriptions pages.
