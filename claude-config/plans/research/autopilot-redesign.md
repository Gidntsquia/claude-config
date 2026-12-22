# Research: the autopilot redesign (2026-12-07, about 4:27 PM ET)

Written by the planner from three researcher replies. `autopilot.py` is `skills/autopilot/scripts/autopilot.py` in the
claude-config clone; line numbers as read at 4:27 PM ET. The key areas these serve: `autopilot-key-areas.md`.

## Code as it stands

- Subcommands (registered `autopilot.py:1883-1914`): init 1128, validate 1145, try 1161, start 1195, worktrees 1222,
  launch 1250, check 1269, drop 1282, status 1295, wait 1300, judge 1313, merge 1331, round 1350, stop-others 1420,
  self-check 1446, finish 1459, assume 1486, cleanup 1493, gallery 1513, evaluator 1523, report 1830, `_job` 980.
  The orchestrator's order comes from `survey()` (`:1040-1100`; `agents/orchestrator.md:26-38`).
- Builder prompt: `job_builder` (`:640-655`). Per builder only k, the branch and `findings/b<k>.r<rnd-1>.md` differ.
  No per-builder field exists in `criteria.json`, `DIRECTIVE.md` or `state.json`.
- Self-check: `:1446-1456` writes `results/b<k>.self.json` (id, pass, exit, screen_error per check; no count, no time;
  overwritten each call) and `results/b<k>.self.<id>.txt`. No progress file. `job_state` (`:472-490`) reads
  `jobs/<job>.r<n>.done|.pid|.wait|.exit` and the newest log's mtime; silent for 15 min is stalled.
- Stop-others: `cmd_stop_others` (`:1420-1443`); `kill_job` (`:493`) and `kill_group` (`:296-308`) send SIGTERM then
  SIGKILL to the process group; writes `jobs/b<k>.r<n>.stopped`, read by `out_of_round` (`:693-698`). Worktree and
  branch are kept.
- Reseed: `cmd_round` (`:1350-1394`), `best_build` (`:1397-1417`). Runs only when no build passed or the merge was
  undone. Best is the most passes in `results/b<k>.r<n>.json`, a tie to the lowest k. Every worktree gets
  `reset --hard <sha>` and `clean -fd`. Every builder gets the full findings list, starting at finding (k-1) mod len + 1.
- Checker: prompt in `job_checker` (`:661-690`): the directive, the commands' results summary, the builder's what and
  start, the base sha. `checker_lines` (`:715-724`) parses `finding:` and `note:` from `checks/b<k>.r<n>.md`. Findings
  feed reseed (`:1413`); notes go to the report's Open notes (`:1760`); the whole check file is pasted into the next
  round's findings file (`:1377`, `:1385`). The verdict is the last `verdict:` line; a note never fails a build.
- Headless command: `run_claude` (`:600-601`): `claude -p <text> --agent <agent>`, then `--permission-mode auto
  --permission-prompts none --output-format stream-json --verbose` (`:50`), then `AUTOPILOT_CLAUDE_FLAGS`. The model
  comes from the agent's frontmatter. No round or cost cap variable (`:11`).
- Merge: `cmd_merge` (`:1331-1347`), `job_merge` (`:757-790`): `git merge --no-ff`, all checks on main, `reset --hard`
  on failure. Nothing ends a run before the merge (`:1089-1100`). `cmd_evaluator` (`:1523`) hands over `auto <run-id>`;
  `agents/evaluator.md:153` ("## Unattended run") handles it.
- Frozen criteria: `crit_hash` (`:230-247`) over each criterion's fields and the gallery items; `frozen()` (`:250-256`).
  Nothing protects the files the check commands call.
- Tests: `test/machine/autopilot-run.bats` 19, `autopilot-report.bats` 13, `autopilot-recover.bats` 4,
  `test/machine/autopilot.bats` 1, `test/quick/autopilot.bats` 2. Feature id `autopilot` (`test/features.txt:30`).
  `test/faults/` has no autopilot folder; `test/faults/agent-prompts/` holds `*.patch` files, each a one-line
  description then a unified diff.
- Report: "The run" lines at `:1797-1821` from `figures()` (`:953-977`); stopped builds counted from
  `jobs/b*.r*.stopped`; `log_cost` (`:865`) prices a session killed before its result line from each message's usage.
  Not confirmed: that `figures()` adds the killed checkers' logs.
- This machine: `claude --help` lists `--max-budget-usd`, `--bare`, `--model`, not `--max-turns`. `codex` and
  `opencode` are installed; `gemini` and `aider` are not. Models: builder, checker, judge opus; orchestrator sonnet;
  director fable.

## Partway scores

- Run 1207-aa23: each builder ran the 18-command self-check once, at 16.4 (b1), 18.1 (b2) and 18.5 (b3) minutes after
  launch, each 18 of 18. At 5.5, 11 and 16.5 minutes only pace differed (files written 1/0/0, 12/8/5, 14/12/8), and all
  three ended at 18 of 18.
- Run 1206-ebd5 (`/home/jaxon/files/mcps-assignment-creator/plans/auto/1206-ebd5/`, 13 checks): first self-checks at
  15.0 (b1), 15.6 (b2), 12.5 (b3) minutes, every one 13 of 13.
- Final builds of 1207-aa23: b1 39 files and 33 test cases, b2 37 and 32, b3 34 and 23; no figure separates them on quality.
- One pass of the 18 checks: 176 to 279 s; the live model checks c13, c16, c17 take 150 to 210 s of it, the other 15
  together 25 to 70 s.
- Conclusion the user took up: a clock-time checkpoint has nothing to score; the checkpoint is the end of a phase.

## Prior art

- Mid-run pruning: no practitioner or Claude Code harness found. CER (https://arxiv.org/abs/2609.31995, 2026-09-25):
  scores trajectory prefixes against rubrics, beam search extends the best parents; matched the best baseline on 15.3%
  of the tokens. PATR (https://arxiv.org/abs/2607.15610, 2026-07-17): an LLM judge scores each branch 0 to 1 at
  checkpoints and "selectively branches from promising states"; up to +5.0 points on SWE-Bench.
- Search over attempts: Meta/CMU (https://arxiv.org/abs/2604.16529, 2026-04-16): new rollouts are "conditioned on
  summaries distilled from prior attempts"; Opus 4.5 went 70.9 to 77.6% on SWE-bench Verified. AIDE
  (https://arxiv.org/html/2502.13138v1) improves "the best (non-buggy) solution". SWE-Search
  (https://arxiv.org/abs/2410.20285): MCTS with a value agent. CodeMonkeys (https://arxiv.org/abs/2501.14723): picks by
  vote on model-written tests. Anthropic (https://alignment.anthropic.com/2026/automated-em-search/, October 2026):
  "The highest-scoring datasets in a run are almost always refinements of an earlier attempt."
- Anthropic pages: none found that says to stop or prune parallel agents mid-run.
- Joche Ojeda fan-out: https://jocheojeda.com/2026/06/18/fanning-out-coding-agents-across-git-worktrees/.
  "Run5CodingAgentsInParallel": no page found by three searches.
