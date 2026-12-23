---
name: autopilot
description: The script under the unattended workflow (director, orchestrator, builders, checkers, judge). Use when the user asks how an unattended run is doing, wants its report again, or wants its worktrees removed.
disable-model-invocation: true
---

# autopilot

`claude --agent director` settles a directive in phases, its success criteria and the run's caps. An orchestrator then builds it phase by phase with several builders in parallel worktrees, checks each build and
keeps one as branch `auto/<run-id>/kept`; the evaluator asks the user before that branch is merged. This skill is the
script those agents call. Each subcommand prints one status line; a run's files are in `plans/auto/<run-id>/`.

For a question about a run, run one of these from the project root and relay the line:

```
~/.claude/skills/autopilot/scripts/autopilot.sh status [--run <id>]    # where the run is and what comes next
~/.claude/skills/autopilot/scripts/autopilot.sh report [--run <id>]    # the result as phone screens in report/
~/.claude/skills/autopilot/scripts/autopilot.sh cleanup [--run <id>]   # remove the run's worktrees, keep its branches
```

`--run` is needed only when the project has more than one unfinished run.

| Who | Subcommands |
|---|---|
| director | `init [--from <run folder>]`, `validate`, `try`, `start [--builders 1-5] [--session-usd <dollars>] [--rounds <n>] [--stall-min <minutes>]` |
| orchestrator | `worktrees`, `directions [--restart]`, `launch <k or all> [--restart]`, `check <k or all> [--restart]`, `drop <k>`, `status`, `wait [--minutes <m>]`, `judge`, `round`, `phase`, `gallery`, `report [--against <run folder>]`, `cleanup`, `evaluator`, `assume "<text>" [--not-done]` |
| evaluator, after the user's yes | `merge [--restart]` |
| builder, in its worktree | `self-check`, `finish --what "<25 words at most>" --start "<command>"`, `assume "<text>"` |

A builder session builds one phase. When every builder of a round has finished or dropped out, each build runs the
checks of phases 1 to p in a clean checkout (with `protected/` copied over it) and the tests earlier checkers wrote,
and each passer gets a checker. A build is clean when every check passes and no finding is open. With a clean build
`phase` starts every builder of the next phase as a new session on the kept build; with none `round` starts another
round of the same phase from the round's best build (most checks passed, then fewest open findings, then the lowest
number), every builder with the findings. A criterion marked `"model": true` runs up to 3 times and passes on 2.

Caps: every headless session runs with `--max-budget-usd` ($6 unless `start --session-usd` says otherwise), and a
phase has at most 3 rounds (`start --rounds`); at the round cap the run ends `capped`, unmerged.

After the last phase `gallery` captures the director's 1 to 4 gallery items from the kept branch into
`gallery/index.html`, `report` writes at most 16 phone screens about the app, each opening with its Answer (the start
command, each gallery item's output, the directions tried, what was checked, the open notes, and the run's times,
beside the cost and times of the run named by `--against` or `init --from`, else `plans/auto/baseline.json`), and `evaluator` hands the pane to
`evaluator "auto <run-id>"`. `merge` is refused until that report exists.

Files of a run: `DIRECTIVE.md`, `criteria.json` (only `passes` changes after the start), `directions/p<phase>/b<k>.md`
(a builder's `Name:` and `Direction:` for the phase, written by one `direction-setter` session before `launch`),
`protected/`, `state.json`, `ASSUMED.md` (refused actions and points settled without the user), `NOTDONE.md`,
`JUDGE.md`, `REPORT.md`, `gallery/`, `checks/` (each checker's words), `findings/` (what is open on a build, and what
a builder gets in the next round), `checker-tests/p<phase>/`, `results/` (check output), `logs/`, `report/`.
Worktrees are under `~/.claude/autopilot/wt/`, outside the project.

Headless sessions run as `claude -p --agent <direction-setter|builder|checker|judge> --permission-mode auto --permission-prompts none
--max-budget-usd <cap>`. A builder silent for 15 minutes, or ended without `finish`, shows as `stalled` or `exited`
and is restarted. At the usage limit a job waits for the reset and starts again.

## Gotchas

- `REPORT.md` of an unattended run shows only the screen pictures; each screen's title, `**Answer:**` line and `- ` sentences are in an HTML comment over its picture (grep them there). `md2html.py` drops comments, turns a `<!-- part -->` line into `data-part` on the next block and makes a lone picture `<p class="pic">` (full width); `phone-cuts.js` starts a part at every `data-part` block.
