# Online practice: skills versus agent definitions, how many researchers at once, further research rounds, hard limits in prompts

Answers: when a procedure belongs in a skill and how an agent reaches it; how many research subagents to start at once; when to run another research round; hard limits versus defaults with reasons; Claude Code subagent limits.

Researcher run of 2026-12-16, 9:35–9:37 AM ET. Installed Claude Code: 2.1.348.

## Skill mechanics in Claude Code

- `skills:` in a subagent's frontmatter injects "The full skill content … not only the description", up to 32 names. Without it "the subagent can still discover and invoke project, user, and plugin skills through the Skill tool". "You can't preload skills that set `disable-model-invocation: true`". Source: https://code.claude.com/docs/en/sub-agents
- Default skill: description in context, body loads when invoked. `disable-model-invocation: true`: Claude invokes it "Not on its own", "Description [is] not in context", and it cannot be preloaded. `user-invocable: false`: only Claude invokes it. Source: https://code.claude.com/docs/en/skills
- "Create a skill when … a section of CLAUDE.md has grown into a procedure rather than a fact. Unlike CLAUDE.md content, a skill's body loads only when it's used". "Keep `SKILL.md` under 500 lines". Once loaded the body "stays in context across turns". After compaction only the start may be kept, "so put the most important instructions near the top".
- Description budget: 1,536 characters per skill (`skillListingMaxDescChars`); the whole listing is capped at 1% of the context window; least-used descriptions are dropped first. "Put the key use case first."
- Unverified: whether `skills:` preload works when the agent is the main session (`claude --agent`). The sub-agents page names `--agent` only for `mcpServers`, `hooks`, `initialPrompt`, `autoCompactWindow`.
- Today: `agents/planner.md` L6 lists `Skill` in its tools. `skills/judge-loop/SKILL.md` has `disable-model-invocation: true` and says "The worker reads this file when its plan has that section; nothing else loads it"; the worker reaches it by path (`agents/worker.md` L50-53). No agent can call it through the Skill tool or preload it.

## Subagent limits

- "By default, at least 20 subagents can run at once in a session." At the limit the spawn fails with `Concurrent subagent limit reached`. `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` changes it. "There's no limit on the total number of subagents Claude can spawn over a session." Nesting: three layers (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`). Source: https://code.claude.com/docs/en/sub-agents
- The planner's reason "a fourth researcher at once is refused" (`agents/planner.md` L50) does not hold for the planner. The usage guard's 4th-subagent rule "acts only in a session started as `claude --agent worker`" (`hooks/usage-guard/README.md` L12-21, L70); `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3` is set only in the worker's environment (`skills/run-agent/scripts/run-agent.sh` L73, `runner.sh` L100); `~/.claude/settings.json` sets none. The planner has the default of at least 20.
- The planner runs as `model: fable`, `effort: low` (`agents/planner.md` L4-5).

## What others do

- Anthropic, "How we built our multi-agent research system" (2025-06-13, https://www.anthropic.com/engineering/multi-agent-research-system): "Simple fact-finding requires just 1 agent with 3-10 tool calls", "direct comparisons might need 2-4 subagents with 10-15 calls each", "complex research might use more than 10 subagents". The lead "decides whether more research is needed—if so, it can create additional subagents or refine its strategy". Multi-agent runs use about 15× the tokens of chat. Named failures: "spawning 50 subagents for simple queries", "scouring the web endlessly for nonexistent sources", duplicated work. Approach: "good heuristics rather than rigid rules".
- Anthropic's lead-agent prompt (2025-07-29, https://raw.githubusercontent.com/anthropics/claude-cookbooks/main/patterns/agents/prompts/research_lead_agent.md): simple 1, standard 2-3, medium 3-5, high 5-10 "(maximum 20)"; "default to using 3 subagents for most queries"; "Prefer fewer, more capable subagents"; stop "when you have reached the point where further research has diminishing returns".
- LangChain open_deep_research (2025-08-06): `max_concurrent_research_units` default 5 (to 20), `max_researcher_iterations` default 6, enforced in code; reflect after each round ("What's missing? … Should I delegate more research or call ResearchComplete?"); researcher stops when "Your last 2 searches returned similar information".
- GPT Researcher: breadth 4, depth 2, concurrency 4; a run takes 7–12 minutes and costs about $1.30.
- OpenAI deep research: `max_tool_calls`; Gemini Deep Research: optional plan review before research. Neither documents round counts.
- Studies (snippets only): arXiv 2602.03304 (Feb 2026), "search gains diminish as rounds increase, especially after about three rounds"; arXiv 2601.05503, over-searching is worst in reasoning models; arXiv 2505.17281, 20–28% of search steps unneeded.

## Anthropic on limits in prompts

- Fable 5.2 prompting page (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2): "delete cautions whose reason no longer holds, and rewrite absolute rules with their scope and reason"; "The model treats an instruction that contains 'never' as absolute"; a hard style limit "can make its prose choppy"; on a token budget shown to the model, "removing a large budget lowered cost, with equivalent performance"; "remove or narrow the stopping conditions that you don't need"; "For agentic work at `low` or `medium`, add the text in Finish the whole task."
- Opus 5.5 prompting page: a time budget shown as `elapsed 340s / 1200s` "mostly keeps more agents working in parallel"; "The budget is advisory … if you need a hard stop, keep your own timeout".
- Best practices page: "Remove over-prompting"; "soften any aggressive language"; "Claude's latest models orchestrate subagents natively".
- "Effective context engineering" (2025-09-29): against "hardcoding complex, brittle logic"; subagents return "a condensed, distilled summary … (often 1,000-2,000 tokens)".
- Skill best practices (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices): high freedom when "Decisions depend on context"; low freedom when "Operations are fragile … Consistency is critical"; "Here is a sensible default format, but use your best judgment"; "No 'voodoo constants'".
- Not re-read this pass: "Building effective agents", "Writing tools for agents" (quotes in the earlier files).

## Finding 1: skill or definition, and how the planner reaches it

A procedure needed only for some plans belongs in a skill, because its body loads only when used while a definition is paid for on every turn. Three ways to reach it: (a) `skills:` preload, which costs the same as leaving it in the definition and is undocumented for `--agent` sessions; (b) the Skill tool by description, which needs `disable-model-invocation` off and then puts the description in every session's listing; (c) reading the file by path, which works with the flag on and is what the worker does. The judged-loop block (`agents/planner.md` L222-241) applies only when the user will judge the result and sets a time limit.

Recommended: the planner keeps one trigger line with a path, and the block lives in a skill file with `disable-model-invocation: true`, read by path.

## Finding 2: how many researchers at once

Approaches: a fixed cap (open_deep_research 5 in code, GPT Researcher 4, the worker's guard 3); guidance that scales with complexity (Anthropic 1 / 2-4 / 10+); a soft default with a reasoned ceiling (Anthropic's lead prompt); a time or cost budget. The user is waiting, so parallel researchers save wall-clock time; the cost is tokens and each researcher's budget.

Recommended: one researcher per independent topic, usually 2–4, with the reason that each adds its own budget; Claude Code's limit of at least 20 stated as the real ceiling; no fixed 3.

## Finding 3: further research rounds

Approaches: fixed passes; reflect on gaps after each round with a cap as backstop (Anthropic, open_deep_research); stop when findings repeat; a time or cost budget; ask the user. Failure modes: runaway searching, over-searching with gains flat after about 3 rounds, duplicated work, context bloat in the lead, the user's wait.

Recommended: after each round the planner names the gaps that would change a requirement or an option and starts a further round only for those; it stops when a round settles nothing new; past about 3 rounds it asks the user in its next menu.

## Finding 4: hard limits versus defaults with reasons

For replacing: the quotes above. For keeping: low freedom where "Operations are fragile"; Claude Code best practices, "If something has to happen every time, make it a hook"; open_deep_research enforces its cap in code. Measured effect of reasons is small: arXiv 2611.04367, 78.0% compliance with no reason against 77.2% with one.

Recommended: prompt numbers become defaults with a one-clause reason and an escape ("more when the topic splits further or the user asks"); real ceilings (Claude Code's subagent limit, the usage guard's daily cap, dollar caps on headless runs) stay hard and are enforced by settings, environment or hooks.

## Finding 5: earlier practices that apply

- `reasons-in-prompts-online-evidence.md`: a clause stays only if a reader without it would act differently; reasons are one clause.
- `rag-investigation/plans/research/agent-definition-practices.md`: (d) enforce limits with `tools` or settings; (f) every remaining number carries its reason; the agent file names the skill and SKILL.md holds the path; (j) SKILL.md under 500 lines; (k) third-person description that says when to use it; (r) most important text first.
- `rag-investigation/plans/research/prompt-refinement.md`: "never"/"at most" read as absolute on Fable; `test/quick/agent-prompts.bats` and `trial/write_agent_practices_results.py` pin some planner strings, so edits check them.
- `converging-loop-outside.md`: the loop's stop rules carry over unchanged into the skill.
- `autopilot-audit-outside.md`: parallel agents buy "thoroughness, not speed" at "3-10x more tokens".
