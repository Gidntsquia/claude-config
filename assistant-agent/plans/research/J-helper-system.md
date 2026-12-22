# J: the helper agent and the planner/worker/evaluator system

Written 2026-11-17 by the planner from the researcher's reply (checked 1:35 PM ET).

## Where the description lives
- `~/files/claude-config/wiki/Workflow.md`, 158 lines (The planner, The worker, The evaluator, The files in plans/).
  Its "Last synced" stamp says 2026-10-29 and its fingerprints do not match the current `planner.md`, `worker.md`,
  `evaluator.md`, so the agent files win where they differ.
- Short forms: `~/files/claude-config/agents/USAGE.txt` (45 lines); `agents/helper.md` lines 48–60.
- `~/files/helper-agent-building` has no `plans/research/` folder, README or AGENTS.md; only `plans/PLAN.md`,
  `EVAL.md`, `WORKER_NOTES.md`, archived evals and `plans/ev/`.

## The system, for an operator
Every agent's closing step is three lines from `mcp__run-agent__next`: a sentence, a `/run-agent` line, a labelled
`claude --agent` line.
- Planner: `claude --agent planner "<idea>"`; replan is `claude --agent planner "Replan based on plans/EVAL.md"`.
  Asks menus, 4 questions a round, no cap. Archives the old plan and eval, writes `plans/PLAN.md` (and
  `plans/research/`). Last reply: one line naming the file, then the worker's next step.
- Worker: `claude --agent worker "."`. Reads PLAN.md (Amendments win), EVAL.md, AGENTS.md, CLAUDE.md. Commits and
  keeps `plans/WORKER_NOTES.md`. Sections that mean it is not finished: `## Waiting — <time> ET` (it scheduled its
  own relaunch, last line "scheduled #N: …") and `## Stopped at usage limit` (written by `--handoff`, which also
  schedules a relaunch after the window and makes a WIP commit). `## Denied` lists what it was refused. It does not
  end on a question. Next step: the evaluator.
- Evaluator: `claude --agent evaluator "."`, or `"phone"` for pictures in chat. Asks "Ready for me to move windows
  and start?" (Yes / Not yet), then one question per item (Works / Doesn't work / Not what I meant). Writes
  `plans/EVAL.md` with `Verdict: ship | rerun worker | replan`. ship: done. rerun worker: a failed criterion or a
  small amendment written into PLAN.md. replan: a big change.
- Researcher: started by the planner through the Agent tool. Helper: `claude --agent helper`. Report-writer: a
  headless side agent run from its data folder.

## run-agent and the usage guard
- `/run-agent <agent> ["prompt"] [in <dir>] [at|in|after window] [split|window]` replaces the calling pane unless
  split or window is given. A schedule writes `~/.claude/run-agent/jobs/<id>.json` and a runner that respawns the
  pane at the time; with the pane gone the job shows `waiting: no pane`. Job states: sleeping, dead, errored,
  waiting: no pane.
- Usage guard (worker sessions only): 2 headless runs at once, 30 headless launches a day per project, 3 subagents.
  `guard allow <dur>` lifts the caps and only the user can run it.

## How the helper holds knowledge
Body 74 lines; a stdio server (`~/files/claude-config/helper-mcp/server.py`, 155 lines) serves 9 wiki pages and
`agent_read` for planner, worker, evaluator and USAGE.txt. Its rules: answer only from what it read this session,
name the source, a fixed line when nothing is found, the agent file wins over the wiki. `workflow_status` checks
only whether the wiki is stale; no helper tool works out a project's stage.

## What the assistant's file lacks or gets wrong (most consequential first)
1. A worker stopped at the usage limit, or waiting on its own relaunch, reads as "finished, evaluator next".
2. It says "a pass" where the verdict word is `ship`.
3. Missing: the worker's not-finished exits, the evaluator's Ready question and phone form.
4. A small amendment by the evaluator means rerun worker.
5. The replan prompt.
6. A launch replaces the pane; scheduled jobs and `waiting: no pane`; the 30-a-day guard.
