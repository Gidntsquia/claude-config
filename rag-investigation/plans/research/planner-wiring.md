# Wiring the research catalog into the planner: past sessions, wiring, refresh, patch form
Answers: how often the user asked the planner for research in round 1; wiring a script into planner.md; usage guard limits; claude-config patch form

Researched 2026-12-10, 8:29 to 8:32 PM ET, by two researcher subagents, read-only. No `claude` process was launched, no build or pick was run.

## Past planner sessions

- 68 planner sessions, 2026-11-15 to 2026-12-10, found by the transcript line `{"type":"agent-setting","agentSetting":"planner"}` in `~/.claude/projects/*/*.jsonl` (python glob; folder names start with `-`). 60 reached at least one AskUserQuestion.
- In 12 of those 60 (20%) the user's round-1 answer typed over the options to ask for research, an explanation or a look-up; 13 (22%) counting "not sure" with no option picked. Found by a phrase regex, so other phrasings may be missed.
- Quotes, word for word: run-agent-skill-improver 2026-12-10 "Do research and get back to me"; evaluator-building 2026-11-15 "We have research folder in one of my other projects, I forget which one; find it with the research agent"; slay-the-spire-advisor 2026-12-10 "… Read the jorbs slay the spire research we've done already"; worker-building 2026-11-17 "Option 3; but I want the planner to do the diagnosis research instead of the worker"; deadlock-street-brawl-helper 2026-12-07 "Investigate why this is. This doesn't make much sense to me-- there must be a place where all the owned items are stored."; deadlock-street-brawl-mod 2026-12-10 "I want the planner to explain why, and then we can decide where to go from there"; claude-config-plans 2026-12-07 "Option 2 sounds like what Im looking for. Expand to search-- I've heard of someone who has done that."; claude-config-plans 2026-12-09 picked "Research the options first", plus "I dont like any of these; give me more ideas".
- First subagent call: after round 1 in 46 sessions, after round 2 in 3, after round 3 in 3, after round 4 in 1, before any question in 3, never in 12.
- 236 round-1 questions (rough keyword classes): proof 56 asked, 14 typed over; where it runs or looks 40, 12; purpose 27, 10; content 27, 8; other (mostly "the eval says X, what should the plan do") 86, 36. 80 of 236 (34%) typed over, most on questions resting on a fact the planner had not checked.
- Session start to first AskUserQuestion: median 35 s, range 6 to 365 s (n=60). Researcher return time: not measured (the tool result is the background-launch acknowledgement).

## What the user wanted before the first menu

- Repo or log diagnosis, 6 sessions (why a thing failed, where data is stored, what an eval failure means).
- Earlier research from other projects, 3 sessions.
- Approaches from the web, 3 sessions.
- All three would have changed round-1 options, diagnosis most. A pre-round pass of repo and log facts plus one catalog pick covers 9 of the 12 without the web.

## Step-order options

1. Always a short pre-round research pass (step 4 moves between steps 2 and 3).
2. A pre-round pass only when the repo is not empty or `plans/EVAL.md` exists.
3. Round 1 becomes findings-first: each option names the finding behind it, as round 2 does now.

The researcher recommends 2 with 3: every quoted research request came in a non-empty repo or a replan, and research after round 1 is already the norm (46 of 53).

## planner.md and researcher.md today

- `/home/jaxon/files/claude-config/agents/planner.md` frontmatter: `model: fable`, `effort: low`, `permissionMode: acceptEdits`, tools `Read, Glob, Grep, Bash, WebSearch, WebFetch, AskUserQuestion, Skill, Agent, Write, Edit, mcp__run-agent__*`.
- Lines that fix "ask, then research": L21 (step 1, skim only `README`, `AGENTS.md`, `plans/`), L23 (step 2), L29 (step 3), L47 ("A question the repo's files or the fact list can answer is not asked…"), L49–52 (step 4: "Research, once, through the `researcher` subagent…"; "When: after round 1 if … Otherwise after round 2 and before writing."), L62–64 (a fact that contradicts an answer), L70 (Facts' first line: "when research ran, after round 1 or 2, and why").
- `agents/researcher.md`: `model: opus`, `effort: low`, `permissionMode: default`, tools `Bash, WebFetch, WebSearch, Read, Glob, Grep`; tiers `none` 3 calls / 2 min, `external` 8 / 5, `repo` 12 / 8, each open question +6 calls / 5 min; reply lines `settled:` / `unverified:` / `finding:`. Nothing in it reads other projects' `plans/research/` files.

## Tests on the agent files

- `/home/jaxon/files/claude-config/test/quick/agent-prompts.bats`: frontmatter starts with `---` and `name:` matches the file (L43–54); every path, script, window command, run-agent option and MCP tool an agent names exists (L59–174); planner.md contains "`researcher` subagent" (L200, L209); planner's `tools` includes `Agent` (L210); researcher's `name` is researcher (L202).
- `test/faults/agent-prompts/planner-cannot-delegate.patch` removes `Agent` from the planner's tools; the test must catch it.

## Usage guard

- `/home/jaxon/files/claude-config/hooks/usage-guard/usage_guard.py`: 30 launches per project per ET day (`DAILY = 30`); a launch is `claude` with `-p`, `--print`, `--agent` or `--bg`, directly or through a script followed 3 levels down; an Agent-tool subagent counts; a headless launch must carry `--max-budget-usd` and `--max-turns`; at most 2 headless runs and 3 subagents at once.
- It acts only in `claude --agent worker` sessions and their subagents. A planner pick costs nothing against it; the same script run by the worker counts.

## catalog.py today

- Subcommands `build`, `grep`, `trial`, `summary`, `pick`. `ROOT=/home/jaxon/files` and the skip list (`PRUNE` = node_modules, .git, .cache, vendor, dist, build, dot folders, dot files, empty files) are imported from `trial/run_trial.py`, so the file cannot be copied alone. Output paths are hard-coded under `trial/catalog` and `trial/raw/catalog`.
- De-duplicates by sha256, shortest path kept (ties alphabetical). Standard library only.
- `pick` takes `--corpus`, `--kind`, `--model` (default haiku), no catalog path, no JSON output: 5 paths on stdout, time on stderr; new temp folder per pick, 120 s limit, whole process group stopped.
- Research-only build recorded at 0.79 s (sections) and 0.77 s (headings), 11:10 AM ET.

## How claude-config ships files

- `~/.claude/agents` is a symlink to the repo's `agents/` folder; each tool is its own symlink (`~/.claude/local-tools/md2screens.py` -> `local-tools/common/md2screens.py`); each skill is its own symlink (`~/.claude/skills/<name>` -> `skills/<name>`, scripts in `skills/<name>/scripts/`, for example `skills/run-agent/scripts/run-agent.sh`); the one MCP server, `run-agent`, is registered at user scope in `~/.claude.json` by `install.sh`.
- `~/.claude/settings.json` is a generated copy, so a settings change needs `./install.sh` rerun; so does a new skill folder, to get its symlink.

## Claude Code facts

- Hooks (https://code.claude.com/docs/en/hooks): SessionStart and UserPromptSubmit add stdout to the model's context; SubagentStart only its `additionalContext`. A SessionStart hook runs before the first prompt, so it cannot know the request.
- Subagents (https://code.claude.com/docs/en/sub-agents): `model: sonnet` is allowed; leaving out `tools` gives every tool; an empty list is not documented and one that resolves to nothing "usually fails to launch"; a subagent with no tools cannot read a file; frontmatter supports `skills`, `hooks`, `mcpServers`, `experimental.cacheTtl`.
- Skills (https://code.claude.com/docs/en/skills): a skill can bundle scripts, `${CLAUDE_SKILL_DIR}` is its folder, and `allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/x.sh" *)` runs it without a prompt.
- `` !`command` `` runs at load in SKILL.md and command files; `@path` imports work in CLAUDE.md and AGENTS.md; neither is documented for `agents/*.md` (https://code.claude.com/docs/en/memory).
- Prompt caching for `claude -p`: nothing found.

## Wiring options

1. Script through Bash from the planner: 0 guard launches, about 3.4 s, about 100 tokens in the planner's context, a few lines of planner.md.
2. Sonnet subagent: cannot have zero tools; needs `tools: Read` or 69 kB pasted into the Agent prompt; a new agent file; slower start.
3. MCP tool: a new server registered through install.sh; heavy for one call.
4. Skill with a bundled script: the same call as 1, installed like the other skills.
5. Hook: SessionStart cannot see the request; UserPromptSubmit fires on every prompt of every session.
6. The planner reads the catalog itself: about 38,700 tokens every session on Fable (about $0.31 list weight, then about $0.03 a turn) against about $0.08 and 5 paths for one Sonnet pick.

The researcher recommends 1 packaged as 4: `skills/research-catalog/scripts/pick.py`, standalone (no `run_trial` import), the root taken from `projects` in `~/.claude/claude-config.json`, `--max-turns` and `--max-budget-usd` kept so a worker can run it too.

## Refresh options

- 55 `plans/research/*.md` files were modified in the last 14 days, on 7 days (11-30: 1, 12-05: 6, 12-06: 4, 12-07: 11, 12-08: 7, 12-09: 20, 12-10: 6); 360 such files now. Creation dates are not available.
- Rebuild on every pick: about 0.8 s on top of 3.4 s. An mtime check costs about the same, since walking the tree is most of the build. A SessionStart hook runs in sessions that never pick. A timer can be stale by its period.
- The researcher recommends rebuilding on every pick; a picked path that no longer exists is left out and named; the catalog lives at `~/.cache/research-catalog/research-sections.tsv` (or under `$XDG_CACHE_HOME`), written to a temp file and renamed.

## Patch form

- claude-config is on `main` at `c8507d8c65d343d69bffac91f4027651a7b2d45b`; its working tree has 4 modified files under `skills/weekly-roundup/`.
- The researcher recommends a `git format-patch` file against c8507d8 (new `skills/research-catalog/`, the planner.md edit), kept under `patches/` in rag-investigation, applied with `git am` and followed by `./install.sh`, with copies of the changed files beside it.

## Not checked

- Whether SessionStart fires for `--agent` sessions; the hooks, sub-agents and skills pages past their first 100,000 characters; whether an empty `tools:` fails; whether `` !`cmd` `` or `@` imports work in agent files.
- The real return time of researcher reports; answers in rounds 2 and later; the 8 sessions without AskUserQuestion.
- Whether claude-config has a CHANGELOG or version rule for a patch; its wiki and CHANGELOG mentions of planner.md.
