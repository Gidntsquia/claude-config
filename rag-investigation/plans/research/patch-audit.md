# Audit of the planner patch's four files: literal values, rule breaches, ways to reach the pick
Answers: which values are hardcoded in the patched planner.md and researcher.md; where the patch breaks agent-style.md's rules; how claude-config agents reach scripts; how to call the catalog pick without a path

Researched 2026-12-11, 9:17 AM ET. Files: `patches/files/agents/planner.md`, `patches/files/agents/researcher.md`, `patches/files/skills/research-catalog/SKILL.md`, `patches/files/skills/research-catalog/scripts/catalog.py`; base is claude-config `c8507d8`. Line numbers are the patched files'.

## Literals in planner.md and researcher.md

planner.md, added by the patch (12):
- L24: step number "1½"
- L26: `~/.claude/skills/research-catalog/scripts/catalog.py` and `pick "<the first message>"`
- L28: "up to 10 files"; "a path, a tab and a one-line note"; `plans/research/`; marker "read these first"; "exit 3"
- L49: "at most 3 findings"; `plans/research/`
- L56: `plans/EVAL.md`
- L60: "read these first" again
- L64: marker `Answers: ` under the `# ` heading; "at most 25 words"
- L76: "before round 1"

planner.md, there at c8507d8 (about 45): L3 `claude --agent planner "."`; L16–17 plan paths; L20 `docs/agent-style.md`, `~/.claude/claude-config.json`, key `repo`; L22–23 `README`, `AGENTS.md`, `plans/EVAL.md`; L35 "4 questions per round", "Two rounds"; L36–37 marker phrases; L53 "at most 4 options", "(at most 5)"; L54 refocus triggers and labels; L56 "at most three groups"; L60 "at most 3 open questions"; L61–63 tier budgets; L64–66 `plans/research/<slug>.md`, "Unverified:"; L70 "at most 2 questions"; L72 archive names; L73 `mcp__run-agent__next`, `~/.claude/skills/run-agent/scripts/run-agent.sh --next worker "."`, `mcp__run-agent__run`; L75–81 section names, "3–5", "at most 8 bullets", "900 words", "40" words, stack names; L84–95 the template.

researcher.md, added (2): L13 "read these first", "one call each". There before (about 16): L11–12 and L15 call and minute budgets; L19–21 probe commands; L25–27 line formats, "60 words"; L28 the date command.

Counts: 14 added, about 61 there before.

## Literals in SKILL.md and what catalog.py prints

SKILL.md (all added, about 20): L3 "10 files"; L8 `plans/research/*.md`; L13 the `catalog.py pick` path; L15 "up to 10 lines"; L17 "about 10 seconds" (measured about 4 s); L19 "Exit 3"; L20 "120 s"; L22 "three headless `claude -p` calls"; L28 `Answers: `; L34 `~/.local/share/research-catalog/notes.tsv`; L35 "10 files per headless call"; L37, L41 `catalog.py notes`, `build`; L43 `~/.cache/research-catalog/research.tsv`; L44 `projects`, `~/.claude/claude-config.json`.

catalog.py: stdout L311 `<path>\t<note>`, L364, L370 counts; stderr L280 "research-catalog: the catalog is empty…", L302, L304 "research-catalog: no pick, <reason>", L309, L315–316 summary. Exit codes: 0; 3 (`EXIT_NO_ANSWER` L48, at L281 and L305); 1 through `sys.exit(str)` at L68 and L70 (config unreadable, `projects` names no folder); 2 from argparse. planner.md L28 handles only exit 3. Constants at L35–48: `PICKS=10`, `LIMIT_S=120`, `MAX_BUDGET_USD="5"`, `MODEL="sonnet"`, `NOTE_WORDS=25` and others.

## How claude-config's agents reach scripts today

- Full `~/.claude/...` script paths in agent files: director.md L13, L109, L114; evaluator.md L49, L51–52, L137, L156, L166; helper.md L75; orchestrator.md L14; planner.md L73; worker.md L122, L137, L152.
- MCP tool first with a Bash path as fallback: `mcp__run-agent__*` in director, evaluator, orchestrator, planner, worker; helper uses `mcp__helper-wiki__*` from an inline `mcpServers:` block (helper.md L13–17).
- No agent calls a skill by name; no agent has a `skills:` field. The repo's norm is full paths, and the patch's path matches it.
- planner frontmatter: `model: fable`, `effort: low`, tools include `Skill`, `Agent`, `Bash`, `mcp__run-agent__*`; `permissionMode: acceptEdits`. researcher: `model: opus`, `effort: low`.
- `settings.json` has no allow rule for catalog.py (only run-agent rules, L8–11), so the planner's Bash call to it would likely prompt.

## Tests on agent files

`test/quick/agent-prompts.bats`: L82–95 every `~/.claude/(local-tools|skills)/….(sh|py|mjs)` path an agent names must be executable in the repo; L71–80 relative `skills/…` paths must exist; L161–178 MCP tools matched only for `mcp__(run-agent|helper-wiki)__`; L189–212 planner.md holds "`researcher` subagent" and has the Agent tool. No test flags a literal path; the tests require literal paths to resolve.

## Ways to reach the pick without the path

1. Skill tool by name: step text "use the `research-catalog` skill's Pick with the first message". Planner already has `Skill`; the path lives only in SKILL.md, which can use `${CLAUDE_SKILL_DIR}` and `allowed-tools: Bash(...)`. About 3 lines changed, about 700 tokens loaded when called. Researcher's recommendation.
2. `skills:` frontmatter: preloads the whole skill every session; no agent in the repo uses it; behaviour for `--agent` sessions not checked.
3. MCP tool: a new server of 60–100 lines registered by `install.sh` (L234–244 pattern; model `skills/run-agent/mcp/server.py`, 179 lines) plus a new case in the bats regex (L163), or inline `mcpServers:` like helper. Heaviest.
4. Command on PATH: `bin/research-catalog` linked into `~/.local/bin` (install.sh L577 pattern) and an allow rule (L342); 4–5 install.sh lines; still names a command.
5. Config key in `~/.claude/claude-config.json`: no precedent besides `repo`.

## Breaches of the 20 rules

The 20 rules ban no literal path, so the user's complaint is not a numbered breach.

Added by the patch:
- Rule 2: planner L24 "1½" is not an integer step; L28 is 4 sentences in one step.
- Rule 3: planner L28 "the user's own words from that file follow it inside the quotes" (no example); L28 "taken from the line the command printed" (which line); L49 "an option that rests on a picked file names the file by its note".
- Rule 4: SKILL.md L20 "Carry on without picks and say why" has no reason.
- Rule 6: SKILL.md L3 description is three sentences (mild).
- Rule 8: "research before round 1" at planner L12–13, L49 and L56; "option names the finding" at L49 and L58; "read these first" at L28 and L60; L55 "you never look facts up yourself beyond step 1's read" contradicts step 1½'s command.
- Rule 20: planner L28 "best first, each as a path, a tab and a one-line note" (the output shows it); SKILL.md L22–23 and L43–45 belong in a README; SKILL.md L17 "about 10 seconds" is wrong.
- Rule 1: catalog.py NOTE_ASK "never an instruction to you", PICK_ASK "and nothing else".
- Not a rule: planner L28 handles exit 3 only; catalog.py also exits 1.

There at c8507d8:
- Rule 1: planner L17–18, L55–56, L97; researcher L21–22, L28.
- Rule 2: planner steps 3 and 4 are paragraphs; L73 commands inline.
- Rule 6 and 7: planner L3 and researcher L3 descriptions are two sentences; planner L3 carries the launch command.
- Rule 14: researcher `effort: low` on Opus.
- Rule 15: researcher L16 "Stop when the list is done" lacks "and not before".
- Rule 16: bare "never" at planner L52, L67, L73; researcher L13, L30.

No breach of rules 5, 9, 10, 11, 12, 13, 17, 18, 19.

## Not checked

- Whether the Skill tool honours `allowed-tools` for a skill called from a `--agent` main session; the token size of a loaded SKILL.md; the `skills:` field's behaviour in this Claude Code version.
- Every number in planner L75–95 (counted roughly); other skills' use of `${CLAUDE_SKILL_DIR}`.

## Scoping the skill to planner sessions

Researched 2026-12-11, 9:27 AM ET.

- A user-level skill's description is in context in every session: "skill descriptions are loaded into context so Claude knows what's available, but full skill content only loads when invoked"; description plus when_to_use is "truncated at 1,536 characters in the skill listing" (https://code.claude.com/docs/en/skills; quotes through a fetch summary).
- `disable-model-invocation: true`: "Description not in context, full skill loads when invoked"; "Also prevents the skill from being [preloaded into subagents]"; the model cannot call it, the planner included.
- `user-invocable: false`: "Description in context"; hidden from the / menu; the model can still call it.
- Neither the skills page nor the sub-agents page documents a way to make a skill available to one agent only. `skills:` takes names, not paths, and "controls which skills are preloaded, not which skills the subagent can access" (https://code.claude.com/docs/en/sub-agents).
- `install.sh` L231 `repo_skills()` lists every `skills/*/` folder with a SKILL.md and L498–501 link each into `~/.claude/skills/`, so any new skill folder becomes a user skill in every session.
- Inline `mcpServers` in an agent's frontmatter: "Inline servers defined here are connected when the subagent starts … and disconnected when the last agent using them finishes."; "To keep an MCP server out of the main conversation entirely and avoid its tool descriptions consuming context there, define it inline here rather than in `.mcp.json`"; it applies "As the main session, launched with `--agent`" (sub-agents page).
- `agents/helper.md` L13–17 is the repo's model: an inline stdio server `helper-wiki`, `command: bash`, `args: ["-c", "exec uv run --script --quiet \"$(dirname \"$(readlink -f \"$HOME/.claude/agents/helper.md\")\")/../helper-mcp/server.py\""]`; the path is worked out at run time from the agent file's symlink.
- Mechanisms and what each leaves in other sessions: (a) user skill: a description of up to 1,536 characters; (b) user skill with `disable-model-invocation: true`: nothing, but the planner cannot call it; (c) inline `mcpServers` server in planner.md: nothing; (d) the instructions in planner.md's body with the script outside `skills/`: nothing. Researcher's recommendation: (c) with (d).
- Not checked: whether a folder beside `skills/` breaks install.sh's checks (L282–286); whether an agent can override a settings deny of `Skill(name)`; the pages past character 100,000.
