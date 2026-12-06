---
name: autopilot
description: The script under the unattended workflow (director, orchestrator, builders, checkers, judge). Use when the user asks how an unattended run is doing, wants its report again, or wants its worktrees removed.
---

# autopilot

`claude --agent director` settles a directive and its success criteria, then an orchestrator builds it with several
builders in parallel worktrees, checks each build, keeps one and merges it into main. This skill is the script those
agents call. Each subcommand prints one status line; a run's files are in `plans/auto/<run-id>/`.

For a question about a run, run one of these from the project root and relay the line:

```
~/.claude/skills/autopilot/scripts/autopilot.sh status [--run <id>]    # where the run is and what comes next
~/.claude/skills/autopilot/scripts/autopilot.sh report [--run <id>]    # the result as 780x1688 screens in report/
~/.claude/skills/autopilot/scripts/autopilot.sh cleanup [--run <id>]   # remove the run's worktrees, keep its branches
```

`--run` is needed only when the project has more than one unfinished run.

| Who | Subcommands |
|---|---|
| director | `init`, `validate`, `try`, `start [--builders 1-5] [--stall-min <minutes>]` |
| orchestrator | `worktrees`, `launch <k or all> [--restart]`, `check <k or all> [--restart]`, `drop <k>`, `status`, `wait [--minutes <m>]`, `judge`, `merge`, `round`, `report`, `cleanup`, `assume "<text>" [--not-done]` |
| builder, in its worktree | `self-check`, `finish`, `assume "<text>"` |

Files of a run: `DIRECTIVE.md`, `criteria.json` (only `passes` changes after the start), `state.json`, `ASSUMED.md`
(refused actions and points settled without the user), `NOTDONE.md`, `JUDGE.md`, `REPORT.md`, `checks/` (each
checker's findings), `findings/` (what a builder gets in the next round), `results/` (check output), `logs/`,
`report/`. Worktrees are under `~/.claude/autopilot/wt/`, outside the project.

Headless sessions run as `claude -p --agent <builder|checker|judge> --permission-mode auto --permission-prompts none`.
A builder silent for 15 minutes, or ended without `finish`, shows as `stalled` or `exited` and is restarted. At the
usage limit a job waits for the reset and starts again. A run has no time, round or cost limit.
