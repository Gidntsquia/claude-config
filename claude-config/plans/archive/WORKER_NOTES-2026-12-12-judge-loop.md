# Worker notes: judged loop (hidden `judge-loop` skill), PLAN 2026-12-12

Previous notes: `plans/archive/WORKER_NOTES-2026-12-07-app-shown.md`. Commits: `96c83c2`, `ac914d0`, `1af79de`; wiki `6083c4b`.

## Criteria (checked 2026-12-12, this session)

- Done 1 / R1–R3: met. `test/quick/judge-loop-number.bats` ("each subcommand prints one line", "results.tsv gains a row per candidate ..."). Also by hand in a scratch project.
- Done 1 / R4–R5: met. `test/quick/judge-loop.bats` (score = confirmed majors; flags `--model opus --effort medium --max-budget-usd 6 --max-turns 40 --tools ""`, neutral folder, 2 at once at most).
- Done 1 / R6: met. Number mode starts no `claude`; a higher-is-better metric is negated.
- Done 1 / R7: met. Kept commit moves on lower score + passing guard; failing guard or higher scores leave git at the kept best.
- Done 1 / R8–R9: met. `stopped: time limit, kept best <commit> score <n>`; a 0 whose second judging finds a major is not a pass (`judge-loop-pass.bats`, `test/machine/judge-loop.bats`).
- Done 2 / R10–R12: met. `~/.claude/skills/judge-loop/SKILL.md` is installed (`./install.sh` run, `--check`: all checks passed) with `disable-model-invocation: true`; exit 2 + `refused:` line; worker.md names the path. The skill list of this session does not show `judge-loop`.
- Done 3 / R13–R15: met. planner.md holds the rule, the menu question and the line names (`judge-loop-docs.bats`; `test/run --only agent-prompts`: PASS 16). `test/run`: see below.
- Done 1 / R16–R17: met. `check` names the missed anchor and exits 1; rows carry both prompt hashes.
- Done 4 / R18: met. `page` on the recorded fixture `test/fixtures/judge-loop/two-rounds/`; I looked at phone pictures of a two-round page and of a real one: both rounds, kept result beside the reference, confirmed faults, kept/discarded table, cost, time, second judging at the pass. On a phone the candidates table is wider than the screen and scrolls sideways.
- Done 4 (Slowpoke run in terminal-pet): the evaluator's with the user, per the plan; nothing built there.

Tests: `test/run --only judge-loop` PASS 30. Plain `test/run` in a clean worktree of HEAD: `PASS 31 tests`. Plain `test/run` in this folder: `FAILED time: run took 18 s (limit 10 s)`, nothing else: the user's uncommitted `agents/evals/report-writer/ledger.jsonl` pulls in `test/quick/report-writer.bats` (13–16 s alone). Shown by copying only that file into the clean worktree: same failure.

Real `claude` smoke test (scratch project, PNG pieces): `check` — all 3 judges failed a red-square "wrong" anchor for "a solid blue circle" ($0.18, 14 s); `baseline` — the blue circle scored 0 twice, `PASS` ($0.13 total on the page).

## Launch

In a project whose `plans/PLAN.md` has `## Judged loop`: `~/.claude/skills/judge-loop/scripts/judge-loop.py check | baseline | cand K "<fault>" "<change>" | round | history | status | page`. Order and section lines: `skills/judge-loop/SKILL.md`. Page: `plans/loop/page.html`.

## Denied

- A scratch command holding a bare `claude -p` beside the script: `blocked by usage-guard:` (a headless launch without `--max-budget-usd` and `--max-turns`). Route that worked: dropped that part; the script's own launches carry both flags and ran.

## For the evaluator

- Usage guard: each Bash command naming `judge-loop.py` counts as one of the project's 30 launches a day (19 left today here); a round is 4 commands (3 `cand`, 1 `round`), so about 7 rounds a day in a project. A long Slowpoke run may need the user to raise the cap; the guard is theirs.
- Cost per round in planner.md: "12 judge sessions, about $11, at most $72" — $11 comes from the earlier loop ($132.63 over 12 rounds); $72 is 12 × the $6 budget flag. The smoke test's small pictures cost far less.
- Choices where the plan was silent: only the lowest-scoring candidate is guard-checked; `cand` also refuses after the time limit; a pass at `baseline` is possible (re-judged like any pass); each subfolder of `$LOOP_OUT` is one piece, top-level files together one piece; after an anchor miss at the second judging the worker reruns `check`, then `round` with no candidates.
- Whole judge-mode rounds are slow for the quick tier, so three tests are in `test/machine/judge-loop.bats` (run by `--only judge-loop`).
- Outside the plan, needed for `test/run`: three lint failures in `test/quick/agent-prompts.bats` and a missing `planner-mcp/` row in `ARCHITECTURE.md`, both from commit `8d0271c`.
- `helper-mcp/check-wiki-quotes`: 30/38; the same 8 lines are missing at `8d0271c`, before this work.
