# Research: why the replan line starts the planner on opus

Researcher runs 2026-11-17, 1:53 PM ET and 1:58 PM ET. Repo: `/home/jaxon/files/claude-config` (production `skills/run-agent/`, dev copy `skills/run-agent-dev/`).

## Where the rule is
- `skills/run-agent/scripts/launch.py`, `next_line()`, lines 760–795. `run-agent.sh:334` only execs launch.py.
- The calling session's model and effort come from its process args: `claude_argv()` (about 720–744) walks `/proc/<ppid>/cmdline` up to the `claude` process (`ps` on macOS) and reads `--model`/`-m`, `--model=`, `--effort`, `--effort=` (765–776). With no `--model` it takes the `(model)` suffix of `--name` (777–779). An evaluator started by run-agent is named `evaluator: <folder> (opus)`, which is where opus comes from.
- The rule, 785–786: `if agent in ("worker", "evaluator"): model = effort = ""`. Planner, helper and built-in agents are not on the list, so they keep the flags.
- 787–789 add the values to both the `/run-agent` line and the `Without run-agent:` line (as `--model opus --effort high`).
- The MCP tool has no copy of the rule: `mcp/server.py:139–148` `next()` builds `["--next", agent]` and calls this copy's run-agent.sh.

## Why it was there
Never a stated choice. Commit 161561a (2026-10-29, 3:31 AM ET), "run-agent: shorter --next, no model/effort for worker/evaluator", took the flags off those two agents only; its body gives no reason. 53a457e (2026-11-15, 8:44 PM ET) copied the rule into the dev copy. No archived plan, WORKER_NOTES or CHANGELOG entry defends it.

## Places that state or test it
- `scripts/test.sh:674–676` "next worker: no model/effort even from an opus high session".
- `scripts/test.sh:677–679` "next evaluator: no model/effort even from an opus high session".
- `scripts/test.sh:680–681` "next planner: keeps the session's model/effort", expects `/run-agent planner "Replan based on plans/EVAL.md" opus high`.
- `scripts/test.sh:668–672`: the three-line shape test for `--next planner` (passes either way).
- `launch.py:786` comment: "workers and evaluators run on the default model and effort".
- `SKILL.md:45`: "no model/effort for worker and evaluator".
- No mention in agents/*.md, README, wiki, docs or CHANGELOG.md.

## Planner default
`agents/planner.md:4–5`: `model: fable`, `effort: low`. Evaluator opus/medium, worker sonnet/medium. run-agent has no hard-coded map: `parse.py:872–880` `default_model()` reads the agent file's frontmatter, then settings.json `model`, then sonnet.

## Copies and symlinks
`~/.claude/skills/run-agent` is a symlink to the clone's `skills/run-agent`; `~/.claude/agents` is a symlink to the clone's `agents/`. An edit to the clone is live at once.

## Dev vs production
- Last commits: run-agent.sh and launch.py, production 49c58af (11-15, 5:22 PM ET), dev fbbbcd7 (11-16, 12:22 AM ET); test.sh, both 7e66a39 (11-17, 12:20 AM ET).
- Dev still sets `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` in run-agent.sh and launch.py and expects it in test.sh (`subenv=sonnet/1/3/1`). Production removed it on purpose in 49c58af (with it set, the model the guard hook sets on each Agent call is ignored) and tests for its absence (`sonnet//3/1`, "and no MODEL_FORCE").
- The one real dev-only change: run-agent.sh and launch.py also accept a bare `run-agent-dev-test` socket name (launch.py: `basename(sock) == "run-agent-dev-test"`).
- Everything else that differs in those three files is names: `~/.claude/run-agent-dev` STATE path, `~/.claude/skills/run-agent-dev/...` S_HOME path, `SOCK="run-agent-dev-test-$$"`, `bin/run-agent-dev`.
- Other differing files: SKILL.md, mcp/mcp.json, run-agent-revive.service, scripts/jobs.py, scripts/parse.py, scripts/runner.sh. Only in dev: apply_agents.py, promote.sh, proof/.
- Nothing under either folder is uncommitted.

## Reading a session's model
Assistant entries in `~/.claude/projects/<dir-slug>/<session>.jsonl` carry `"model":"claude-…"`: `grep -m1 -o '"model":"[^"]*"' <file>.jsonl`. The `--name "<agent>: <folder> (<model>)"` suffix is only what run-agent meant to launch.

## Repo state
Branch `main`; last commits d9da75b, 7e66a39 "run-agent v1.5.2…", 998a455 (all 11-17 ET). Version v1.5.2, kept only in CHANGELOG.md bullets under "Unreleased" and in commit subjects. Uncommitted, not the worker's: agents/{evaluator,worker,planner,planner-fix10,planner-fix32}.md, agents/evals/report-writer/ledger.jsonl, settings.json.
