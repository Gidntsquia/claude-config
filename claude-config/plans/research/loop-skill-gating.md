# Limiting a loop skill to the worker, and to plans that call for it

Answers: How to make a skill usable only by the worker agent and only when the planner's plan asks for it: Claude Code skill and permission fields, hooks, script self-gating, usage-guard launch limits.

Researched 2026-12-12, about 9:46 AM ET, by the researcher (repo tier plus Claude Code docs).

## Claude Code mechanisms

- A subagent's `skills:` field preloads only: "This field controls which skills are preloaded, not which skills the subagent can access… To prevent a subagent from invoking skills entirely, omit `Skill` from the `tools` list or add it to `disallowedTools`." https://code.claude.com/docs/en/sub-agents
- Skill frontmatter (https://code.claude.com/docs/en/skills): `disable-model-invocation: true` takes the skill out of Claude's context and leaves only `/name`; `user-invocable: false` hides it from the `/` menu while Claude can still invoke it; `allowed-tools`, `disallowed-tools`, `paths`, `context: fork` + `agent:`, `model`, `effort`, `hooks`, `when_to_use`. No field names which agent may use a skill.
- `skillOverrides` (settings): one value per skill for every session (`on`, `name-only`, `user-invocable-only`, `off`); no per-agent scope.
- `Skill(name)` permission rules exist for allow and deny; allow rules do not limit Claude to the named skills; a deny at any level blocks every session, the worker included. `tools:` frontmatter has no documented `Skill(name)` list; `Skill` is on or off as a whole.
- Hook input carries `agent_type`, "Present when the session uses `--agent` or the hook fires inside a subagent". The Skill tool's input is `{"skill":"<name>"}`. A PreToolUse hook matching `Skill` or `Bash` could block non-worker sessions. Hook files and `settings.json` are the user's to edit.

## This repo today

- No agent file has a `skills:` field. Worker tools (`agents/worker.md:7`) include `Skill` and `Bash` (sonnet, effort medium). Planner (`agents/planner.md:5`) has `Skill`. Evaluator has no `Skill`.
- worker.md:44-48 reaches `write-report` by naming the skill and its file path.
- Only `skills/restore-sessions/SKILL.md:5` sets `disable-model-invocation: true`. `settings.json:29-69` `skillOverrides` sets test-speedup, review-skill, run-agent, restore-sessions, weekly-roundup, write-readme to `user-invocable-only`.
- Precedent: run-agent is hidden from Claude, yet worker.md:122/137/152 runs `~/.claude/skills/run-agent/scripts/run-agent.sh` by path.
- A script under `skills/<name>/scripts/` runs with the session's cwd, so it can read `./plans/PLAN.md` and refuse (one line on stderr, exit 2, as `run-agent.sh` does) when a marker heading is missing. No existing script gates on PLAN.md. A script cannot see `agent_type`; only a hook can.
- `test/quick/agent-prompts.bats:71,82`: any repo or installed script path worker.md or planner.md names must exist. `:194-195`: planner.md carries no "agent-style" or "agent definition" text. `:250`: it keeps naming the `researcher` subagent.

## Usage guard and headless launches

- `hooks/usage-guard/usage_guard.py:34`: `DAILY = 30`, `MAX_HEADLESS = 2`; acts only when hook `agent_type == "worker"` or in a worker's subagent (L16, L601-611).
- Before a Bash or Monitor command, `shellscan.analyze` reads the scripts the command starts, 3 levels deep, Python included (`shellscan.py:576-602`). A script that starts `claude -p` is blocked if `--max-budget-usd` or `--max-turns` is missing from its text.
- After the command, `post_hook` (L424-446) counts the headless sessions really started. A 4-launch round costs 4 of 30, about 7 rounds a day. A third judge at once is blocked while 2 headless sessions are live.
- The one raise is `guard allow <2h|45m|until 9pm>` (`guard_cli.py:4,75-88`, at most 24 h); it lifts both limits and refuses when run from a Claude session. Only the user can raise it.
- A loop script run from a non-worker session is not counted or capped.

## A. "Only the worker can use it"

1. Agent `skills:` list: preloads only; does not work.
2. `Skill(name)` deny in settings: blocks the worker too.
3. `skillOverrides`: one value for all sessions; the user's file.
4. PreToolUse hook on `agent_type`: a hard block; needs a guard or settings edit by the user.
5. Script checks its caller: it cannot see `agent_type`.
6. `disable-model-invocation: true` in the new SKILL.md, plus a worker.md line naming `~/.claude/skills/<name>/scripts/<script>` and the SKILL.md path (the run-agent precedent).

Researcher's recommendation: (6), with the script refusing unless PLAN.md carries the marker, and an optional user-made hook later. Caveat: the evaluator and planner could still run the script by path; nothing tells them to and the plan gate stops it elsewhere.

## B. "Only when the planner deems it needed"

1. A planner.md rule only: soft, no tool check.
2. A separate file under `plans/`: one more hand-off file the evaluator and USAGE.txt do not know.
3. A marked heading in PLAN.md holding the rubric and the caps; the worker acts on it; the script refuses without it and reads its caps from it. planner.md needs one bullet in its `## PLAN.md` section (L194-243) saying when to write the heading, when not to (a test decides), and what it carries.

Researcher's recommendation: (3), because the plan is already the one hand-off file and the script's check makes the planner's choice binding. The planner's rule for when: `judge-loop-task-fit.md`, heading B.
