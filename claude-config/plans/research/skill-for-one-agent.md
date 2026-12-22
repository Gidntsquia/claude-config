# Making a skill reachable from one agent only, at no context cost in other sessions

Answers: can a Claude Code skill be listed or invocable for one agent only; does `skills:` preload work under `claude --agent`; what reading SKILL.md by path loses against the Skill tool.

Researcher run of 2026-12-16, 9:41–9:44 AM ET. Claude Code 2.1.348.

## Facts

- No documented mechanism lists a skill for one agent only (also `loop-skill-gating.md` L10-12, L39).
  - `skills:`: "This field controls which skills are preloaded, not which skills the subagent can access"; hidden skills cannot be preloaded (https://code.claude.com/docs/en/sub-agents).
  - `Skill(name)` rules: "When you add allow rules, Claude isn't limited to the skills they name."; a deny is global (https://code.claude.com/docs/en/skills).
  - `disallowedTools` with a specifier "still removes the whole tool from the subagent".
  - `skillOverrides`: `on`, `name-only`, `user-invocable-only`, `off`; one value per skill for every session; "Plugin skills are not affected" (https://code.claude.com/docs/en/settings-reference#skilloverrides).
  - `--add-dir` loads that directory's `.claude/skills/`, `.claude/commands/` and `.claude/agents/`; `--plugin-dir` loads a plugin's skills as `/plugin-name:skill-name`; `--settings` applies above user and project settings for one session.
- Probe: `skills:` preload does not work for the main session under `claude --agent <name>`. Agent `probe-agent` with `skills: [probe-skill]` in `/tmp/claude-1000/s/361968568983/scratchpad/probe` answered `NONE` twice; a control run (`ZEBRA NONE`) showed the agent body applied.
- Unverified: whether `--settings '{"skillOverrides":{…}}'` merges key by key or replaces the user's whole object (docs silent; not probed).
- run-agent starts the planner as plain `claude --agent planner` (`skills/run-agent/scripts/run-agent.sh` L477-480); only the worker gets extra environment (L73-75; `runner.sh` L100). A planner-only flag would need both files changed and would not reach a hand-typed `claude --agent planner`.
- `skillOverrides` in `~/.claude/settings.json` hides bundled skills too (memory note, verified 2026-10-08).

## Finding: ways to a planner-only setup skill

- (a) Hidden skill (`disable-model-invocation: true`) plus a one-line trigger in planner.md naming its SKILL.md path: other sessions pay nothing; the planner pays the line always and the body when read; works however the planner is started. The user can still type `/name` anywhere unless `skillOverrides` sets it `off`.
- (b) `skills:` preload: does not load under `--agent`.
- (c) Planner-only `--add-dir` or `--plugin-dir` from run-agent: the planner pays name and description every session; only run-agent launches get it; the folder must live outside `~/.claude/skills`.
- (d) Permission deny or `disallowedTools`: global, or removes the whole Skill tool.

Recommended: (a).

## Finding: what a path read loses

A file read by path is an ordinary Read result. Lost: re-attachment after compaction ("re-attaches the most recent invocation of each skill after the summary, keeping the first 5,000 tokens of each"), `${CLAUDE_SKILL_DIR}` and `$ARGUMENTS` substitution, `allowed-tools`, command injection, `hooks`, `model`, `effort`, `context: fork`. For a setup checklist only compaction matters: the trigger line tells the planner to read the file again after a compaction, and the file uses absolute `~/.claude/skills/...` paths.
