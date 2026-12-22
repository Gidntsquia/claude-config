# Running a patched planner on scripted trial asks

Answers: how to run a patched agents/planner.md headless with scripted AskUserQuestion answers and read its PLAN.md; which harnesses exist; what the usage guard allows; what one ask costs.

Researcher's report, 2026-12-14, 12:28–12:29 PM ET. Nothing was started; two points are unverified (heading "E.").

## A. What exists in the repo

- No harness runs an agent definition on scripted asks with scripted menu answers.
- Nearest pieces: `agents/evals/report-writer/run.sh` (hands off to a script outside the repo; no menus); `skills/weekly-roundup/tests/cc.sh` (drives an interactive `claude` in tmux in a container); `skills/restore-sessions/evals/e2e.sh:30` (`claude -p --model haiku --agent … --output-format json`); `bin/release/rehearsal.sh:99` (`claude -p … --output-format stream-json`).
- `archive/run-loop-2026-10-09-retired.sh:12` says "AskUserQuestion can't run headless"; the current docs (heading "B.") replace that.
- No earlier planner change was trialled on the real model with supplied answers (rag-investigation `planner-wiring.md`:4; `plans/research/unattended-trial.md`:28,36,48: builders at about $0.35 each, no menus).

## B. AskUserQuestion in headless mode

- Docs: "In non-interactive mode with the `-p` flag, Claude Code offers them only when the run has a permission host to receive the prompt, such as an Agent SDK `canUseTool` callback."
- A `PreToolUse` hook counts as a host when it "Returns `permissionDecision: "allow"` together with `updatedInput` that holds the answer … Returning `"allow"` alone is not sufficient." For AskUserQuestion it must "echo back the original `questions` array and add an `answers` object mapping each question's text to the chosen answer". Free text is allowed as an answer.
- Agent SDK: `canUseTool` returning `{behavior:"allow", updatedInput:{questions, answers}}`.
- "With `--permission-prompts none`, Claude Code removes the tools that need an answer from a person, such as AskUserQuestion": the trial must not pass that flag (autopilot does).
- "AskUserQuestion is not currently available in subagents spawned via the Agent tool."
- Sources: https://code.claude.com/docs/en/hooks (#tools-that-require-user-interaction), https://code.claude.com/docs/en/headless, https://code.claude.com/docs/en/agent-sdk/user-input.

## C. Loading a patched planner without touching ~/.claude

- Priority (docs, sub-agents, "choose the subagent scope"): `--agents` CLI flag 2, project `.claude/agents/` 3, `~/.claude/agents/` 4. A scratch folder's `.claude/agents/planner.md` and `--agents` both outrank the live file.
- `claude --help` (2.1.346): "--agents <json-or-file> JSON object defining custom agents, or with --print the path to a file that holds one" (file form needs v2.1.281 or later; JSON, so the frontmatter has to be converted). Also `--settings <file-or-json>`, `--setting-sources`.
- A scratch `HOME` was not checked; it would lose the login and the usage guard.
- Planner frontmatter (`agents/planner.md`:1–14): `model: fable`, `effort: low`, `permissionMode: acceptEdits`, tools incl. AskUserQuestion, Agent, `mcp__research-catalog__*`; the inline `research-catalog` server is found through the live `~/.claude/agents/planner.md`, so it works from a scratch folder.

## D. Usage guard limits (from AGENTS.md and earlier research; the guard's files were not opened)

- 30 launches per project per ET day; a launch is any `claude` with `-p`, `--print`, `--agent` or `--bg`, and each Agent-tool subagent (each `researcher`) counts as one more.
- A headless launch must carry `--max-budget-usd` and `--max-turns`; the agreed trial flags are `--max-budget-usd 1.50 --max-turns 40`.
- At most 2 headless runs and 3 subagents at once; the guard acts in `claude --agent worker` sessions and their subagents. `guard allow 2h` (the user's command) lifts the parallel limit and the daily cap for one project.

## E. Approaches, and the one recommended

1. Headless `claude -p --agent planner` with a `PreToolUse` hook (matcher `AskUserQuestion`) passed through `--settings`; the hook matches each question by header or text against a per-ask answer file and returns allow with `updatedInput{questions, answers}`; afterwards read `plans/PLAN.md`. Recommended: the only documented headless way to feed scripted menu answers; leaves `~/.claude` and the clone untouched; fits the guard's rules. Run from a scratch folder with the patched copy at `.claude/agents/planner.md` (or `--agents <file>.json`), `--permission-mode acceptEdits`, no `--permission-prompts none`, `--output-format stream-json --verbose` so the log shows each AskUserQuestion call and its answer.
2. Agent SDK `canUseTool`: same control, adds a Python or TS dependency (whether `claude_agent_sdk` is installed was not checked).
3. An interactive session driven in tmux: most faithful, fragile (keys into a menu).
4. Answers in the first message, or reading only the first AskUserQuestion call: cheap, does not test that a menu answer's words reach `Rejected:`/`Accepted:`.

Cost: no planner trial is on record. Estimate $0.5–1.5 a session where the cap is $1.50; a planner that starts researchers may hit that cap before it writes the plan. Each ask is 1 launch plus 1 per researcher, so about 5–10 asks a day fit in the 30.

Unverified (to be seen on the first ask): whether 2.1.346 offers AskUserQuestion when a hook is the only host; whether `-p` loads a project-level agent from a scratch folder that has not been trusted (hooks in an untrusted project agent's frontmatter do not run under `-p`, which is why the hook goes in `--settings`). Fallbacks: approach 2 for the first, `--agents <file>.json` for the second.
