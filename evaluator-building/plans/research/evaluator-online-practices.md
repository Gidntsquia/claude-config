# Online 2026 guidance for an interactive evaluator agent (2026-12-17)

Answers: what 2026 Anthropic and community sources say about agent definitions, evaluator agents, questions to a human reviewer, serving a new user and an expert, and letting an evaluator ship safely.

Researcher run 2026-12-17, about 12:13 AM ET. Every line carries its URL.

## Claude Code agent files today

- 19 frontmatter fields, only `name` and `description` required: name, description, tools, disallowedTools, model, permissionMode, maxTurns, autoCompactWindow, skills, mcpServers, hooks, memory, background, omitClaudeMd, effort, isolation (`worktree`), color, initialPrompt, experimental. Same set as the earlier `A-anthropic-docs.md` holds. (https://code.claude.com/docs/en/sub-agents; first 100,000 of 113,698 characters read)
- `claude --agent <name>`: the main session takes the agent's tool restrictions and model; the agent's body replaces the default Claude Code system prompt entirely; CLAUDE.md still loads; `initialPrompt` is sent as the first user turn before the user's prompt; frontmatter `hooks` and `mcpServers` apply to the main session; it can start subagents only if `Agent` is in its tools. (same page)
- Unverified: whether `permissionMode` and AskUserQuestion limits apply differently under `--agent`. Probe: read the page from offset 100000 and https://code.claude.com/docs/en/permission-modes.

## Anthropic's 2026 guidance on agent prompts (beyond the earlier files)

- Rules that must always hold become hooks or deny rules: "If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook." "keep the enforced set small … at forty of them, most are probably preferences". (https://code.claude.com/docs/en/best-practices)
- "Every component in a harness encodes an assumption about what the model can't do on its own": retest those assumptions as models improve. One added phrase ("museum quality") steered every design toward one look. (https://www.anthropic.com/engineering/harness-design-long-running-apps, 2026-03-24)
- A structured tool beat parsing a markdown format, because Claude "would append extra sentences, drop options, or abandon the structure". "Experiment often, read your outputs". (https://claude.dev/blog/seeing-like-an-agent/, 2026-04-10)
- Long procedures belong in a skill, which "Claude loads … only when you invoke it or the task matches". (https://code.claude.com/docs/en/output-styles)

## What a separate evaluator should do

- Separating the agent doing the work from the one judging it "proves to be a strong lever"; "tuning a standalone evaluator to be skeptical turns out to be far more tractable". "Out of the box, Claude is a poor QA agent": it would "identify legitimate issues, then talk itself into deciding they weren't a big deal". It should click through the running app "the way a user would", be tuned by reading logs for places its judgement differed from the author's, and give findings "specific enough to act on without extra investigation". (https://www.anthropic.com/engineering/harness-design-long-running-apps)
- "grade what the agent produced, not the path it took"; "give the LLM a way out"; graders "closely calibrated with human experts"; human graders kept for "evaluating subjective outputs". (https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents, 2026-01-09)
- A reviewer "that's asked to find problems will always find *something*": say "report gaps that affect correctness and skip style". (https://code.claude.com/docs/en/best-practices)
- "The best form of feedback is providing clearly defined rules … explaining which rules failed and why"; screenshots for visual work. (https://claude.com/blog/building-agents-with-the-claude-agent-sdk, 2025-09-29)

## AskUserQuestion and when to ask

- 1–4 questions per call, 2–4 options each, `header` at most 12 characters. "Other" passes typed text through. The answer has a `response` field for when the user dismisses the card and types a general reply ("The user responded: …", no per-question answer). Typing past the menu is a built-in path, not an error. Not available in subagents started with the Agent tool. (https://code.claude.com/docs/en/agent-sdk/user-input)
- The tool was built because plain-text questions took "an unnecessary amount of time"; its card has "Type something" and "Chat about this" escapes. (https://claude.dev/blog/seeing-like-an-agent/)
- A sentence such as "don't push until I've reviewed" can be lost at compaction; a real "never" belongs in a deny rule or hook. (https://code.claude.com/docs/en/best-practices)
- Each request to a human carries a question, its context, a format (yes/no, free text, multiple choice) and an urgency. (https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-07-contact-humans-with-tools.md)

## Review interfaces for human judgement

- "Render generated emails as emails"; "Keep the context reviewers need on the same screen"; progress as "45 of 100"; "Keep your annotation interface minimal". "Binary evaluations force clearer thinking"; open-ended notes come first, before categories. Do not write a rubric too early, because reviewers then attend to the rubric and miss other problems. (https://hamel.dev/blog/posts/evals-faq/, modified 2026-11-28)
- Criteria drift: "users need criteria to grade outputs, but grading outputs helps users define criteria". (https://arxiv.org/abs/2404.12272)

## Published agent sets that ship

- Anthropic commit-commands `/commit-push-pr`: allow-list of `git add/commit/push`, `gh pr create`, branch-creating checkout; on main it creates a branch first. (https://github.com/anthropics/claude-plugins-official/blob/main/plugins/commit-commands/commands/commit-push-pr.md)
- Anthropic's reviewer agents are read-only (feature-dev `code-reviewer`: no Bash or Edit). (https://github.com/anthropics/claude-plugins-official/blob/main/plugins/feature-dev/agents/code-reviewer.md)
- GSD `/gsd:ship`: `requires: [review, verify-work]`; preflight blocks with `PHASE_VERIFICATION_INCOMPLETE` unless VERIFICATION.md says passed; clean tree; then push and PR. (https://github.com/gsd-build/get-shit-done/blob/main/get-shit-done/workflows/ship.md)
- superpowers `finishing-a-development-branch`: full tests pass first, then a fixed 3-option menu (merge locally / push and open a PR / keep as is). (https://github.com/obra/superpowers/blob/main/skills/finishing-a-development-branch/SKILL.md)
- Anthropic's sample settings: `"ask": ["Bash(git push *)"]` as the harness-level gate. (https://code.claude.com/docs/en/best-practices)

## New-user material in this config

- A new user is told: the evaluator opens the app beside its question; it asks "Ready for me to move windows and start?"; answers are Works / Doesn't work / Not what I meant or their own words; small changes become `## Amendments`, big ones lead to replan; verdicts ship / rerun worker / replan (a table); `phone` mode exists. (`wiki/Getting-Started.md:66-96`, `wiki/Workflow.md:110-170`, `wiki/Glossary-and-FAQ.md:9-10,54-80`, `agents/helper.md:54-58,83`, `README.md:41-57`, `INSTALL.md:81`)
- Terms in evaluator.md that the new-user material never explains: "(user) criterion" (lines 22, 194); "the Ask" as a named thing (194, 202–203); "item", "window", "one spot" as the unit of a question (23, 194–197); "Not what I meant" against "Doesn't work" (listed, never told apart); the conflicts round (45); `EVAL_NOTES.md` (20, 214); "Merge the kept build into <branch>?" (175; only README:57); line references in sample questions ("Does line 67 show that?", 199).

## What the 2026 sources add for this file (ranked)

1. Move rules that must never bend (no source edits, the push gate) out of prose into deny/ask rules or hooks; keep that set small.
2. Recheck each rule's assumption about what the model cannot do alone; delete stale scaffolding.
3. Move procedures only some runs need (phone path, unattended run, desktop helper reference) into skills loaded on demand.
4. Calibrate the evaluator with real examples from session logs of where its judgement differed from the user's.
5. Tell it to stay sceptical.
6. Say "skip style".
7. Agree the definition of done before the build.

Recommended first: 1, 3 and 4.

## Approaches for questions to a human reviewer

- (a) GSD verify-work: "Show expected, ask if reality matches … No Pass/Fail buttons. No severity questions". A plain reply of "yes" or empty counts as a pass; anything else is logged as an issue with severity inferred. (https://github.com/gsd-build/get-shit-done/blob/main/get-shit-done/workflows/verify-work.md)
- (b) An open note first, then a rubric.
- (c) Binary pass/fail on a screen holding everything the reviewer needs.
- (d) AskUserQuestion menus, whose design expects free text.
- (e) One decision per question; no questions about what a command can settle.

Recommended: (a) + (e), with menus kept for real decisions (scope of a change, ship or not): observation is free text, decisions are menus.

## Approaches for serving an expert and a first-time user

- (a) A beginner/expert setting in a config file. (b) An output style. (c) Detecting a first run from missing state files. (d) A separate guide agent (this config's helper). (e) Progressive disclosure through skills.
- `~/.claude/claude-config.json` has no experience field.

Recommended: plain, self-explaining questions for everyone (what was run, what is expected, the answer in plain words, no internal terms), plus one orientation screen when `plans/EVAL_NOTES.md` is missing (a first run); a mode flag splits the prompt, while plain wording costs the expert nothing.

## Approaches for shipping safely

- (a) Reviewer read-only; something else ships. (b) A ship step gated on a passed verification file and a clean tree. (c) Tests green, then a fixed menu. (d) An allow-list of exact git/gh commands. (e) `ask: Bash(git push *)` or a hook. (f) This config's `S merge` behind a yes/no question.

Recommended: (b) + (c) + (e): after a `ship` verdict, one confirm question, then a ship script or allow-listed commands, with the push held by an ask rule.
