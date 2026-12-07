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
| orchestrator | `worktrees`, `launch <k or all> [--restart]`, `check <k or all> [--restart]`, `drop <k>`, `status`, `wait [--minutes <m>]`, `stop-others`, `judge`, `merge`, `round`, `gallery`, `report`, `cleanup`, `evaluator`, `assume "<text>" [--not-done]` |
| builder, in its worktree | `self-check`, `finish --what "<25 words at most>" --start "<command>"`, `assume "<text>"` |

When one build has passed while others still build, `status` says `next: stop-others` and the rest end at once. When
no build passes, `round` starts every branch from the build with the most criteria passed. A criterion marked
`"model": true` runs up to 3 times and passes on 2. After the merge `gallery` captures the director's 1 to 4 gallery
items on main into `gallery/index.html`, `report` writes at most 10 phone screens about the app with no written sentence
(the start command, each gallery item's title and output, pass or fail per check, and the run's dollars, tokens and
times beside `plans/auto/baseline.json` when present), and `evaluator` hands the pane to `evaluator "auto <run-id>"`.

Files of a run: `DIRECTIVE.md`, `criteria.json` (only `passes` changes after the start), `state.json`, `ASSUMED.md`
(refused actions and points settled without the user), `NOTDONE.md`, `JUDGE.md`, `REPORT.md`, `gallery/`, `checks/` (each
checker's findings), `findings/` (what a builder gets in the next round), `results/` (check output), `logs/`,
`report/`. Worktrees are under `~/.claude/autopilot/wt/`, outside the project.

Headless sessions run as `claude -p --agent <builder|checker|judge> --permission-mode auto --permission-prompts none`.
A builder silent for 15 minutes, or ended without `finish`, shows as `stalled` or `exited` and is restarted. At the
usage limit a job waits for the reset and starts again. A run has no time, round or cost limit.
