# Ways to shorten a judge round, from published practice and the tool's code

Answers: how to cut LLM judge loop round time, can verdicts be carried for unchanged modules, what to patch in the judge.py wrapper, is the Batch API or a lighter judge model faster, how to shorten build and guard time.

Researched 2026-12-14 12:57-12:59 PM ET. Minutes-per-round figures are the researcher's estimates from measured times, not runs.

## How the tool judges today

- One conversation per judge session, one turn per piece; each reply is one OVERALL line plus FAULT lines for that piece; turns are named `piece-i` (`judge-loop.py:418-489`, `:527-536`).
- Verdicts cannot be carried piece by piece. `judge_sets` reuses only a whole set's `result.json` with no error and the same prompt hashes (`:581-584`). `reused=True` (`:599`, `:916`) only stops `log_faults` from logging a reused set twice. `cmd_round` judges `items_of(<cand>/out)` in full (`:908-910`). Nothing blocks a judge from getting a subset of pieces.
- `result.json`: `{error, hashes, judges:[{judge, turns:[{name:"piece-i", overall, faults:[{wanted, shown, part, sev, conf, confirmed?, filter?}]}], cost, launches}], filter, pieces:[names], cost, launches, time, marks, score, claimed}`. The score is recomputed from `confirmed()` (`:566-569`, `:604-611`).
- Judge sessions already use prompt caching; a turn's time follows its output tokens (1,338 output tokens 13.4 s, 156 tokens 2.3 s; 28 turns 299.8 s, about 10.7 s a turn; `plans/loop/round-7/cand-2/judge-1/events-1.jsonl`).

## What a wrapper patch in plans/loop/judge.py needs

The wrapper is 26 lines today and patches only `jl.seconds`.

(a) Carried verdicts for unchanged modules:

1. Replace `jl.judge_sets`. `cmd_round`, `confirm_pass` (`:751`) and `cmd_baseline` (`:814`) look it up as a module global, so the replacement acts only on sets whose out folder matches `round-N/cand-K` and hands everything else to the original. That keeps the confirmation a full 28-piece, 3-judge judging with anchors.
2. For each candidate, compare each piece folder byte for byte with `st["kept"]["out"]` (now `round-7/cand-2/out`).
3. Send only the changed pieces to the original `judge_sets`, written to a sub-folder.
4. Rebuild a full 28-piece record per judge: carried turns come from the kept best's `result.json` with their `confirmed` flags, matched by piece name and renamed `piece-i` in the new order; recompute `score`, `marks`, `claimed`; write `pieces` in full.
5. Side effect to handle: `log_faults` would log the carried faults again unless they are marked or filtered.

(b) `jl.CANDS = 1` (or 2) before `jl.main()`: one line; read at `:903` and `:1185`. `JUDGES` (`:40`) patches the same way. `AT_ONCE` (`:42`) stays 2 (usage guard).

(c) More pieces per turn: a Capture that writes several modules into one folder (plan line), or a patch of `jl.judge`. Either changes piece names, so scores stop being comparable with the kept best's 28-piece score.

## What is on disk to carry

- `plans/loop/round-7/cand-2/result.json`: error None, score 1, marks PASS/FAIL/PASS, 28 pieces, the locked hashes, 28 turns for each of 3 judges; judge 2 claimed majors on pieces 10, 16, 21, 28; the filter has 4 turns with `confirmed` flags. `state.json` names it as the kept best's result.
- Round 8's candidates change 1, 2 and 3 of 28 pieces (cand-1 items; cand-2 items, main; cand-3 imbue, items, main). All three `result.json` files end in "usage limit" errors, so all would be judged again in full by the stock tool.

## Anthropic's guidance on grader speed

- Prompt caching: reads 0.05x base input on Opus 5.5, writes 1.25x (5 min) or 2x (1 h); Claude Code caches on its own, so `claude -p` already has it (https://platform.claude.com/docs/en/build-with-claude/prompt-caching ; https://code.claude.com/docs/en/costs).
- Message Batches API: 50% cheaper, "most batches finishing in less than 1 hour"; a direct API, not callable from `claude -p`; slower than today's 29-minute judging (https://platform.claude.com/docs/en/build-with-claude/batch-processing).
- Graders: code-based grading is "Fastest and most reliable"; "Generally best practice to evaluate with a different model" (https://platform.claude.com/docs/en/test-and-evaluate/develop-tests). The judge's model is `--model opus` in the tool's `CLAUDE` list (`:49`), patchable by a wrapper.
- Parallel graders: capped here at 2 headless sessions by the usage guard.
- Unverified: an API key for Batch or direct calls (`env | grep -c ANTHROPIC_API_KEY` gave 0; no research file names one). Batch and direct API calls are not set up here.

## Approaches in published practice

1. Diff-scoped review carrying earlier verdicts: CodeRabbit reviews only changes since the last review, with `full review` for a full pass (https://docs.coderabbit.ai/reference/review-commands); Bito likewise; Meta's predictive test selection runs about a third of tests and catches over 99.9% of faulty changes (https://engineering.fb.com/2018/11/21/developer-tools/predictive-test-selection/). Gives up: an unchanged file is never drawn again, so judge noise on it is frozen; cross-file context is lost.
2. Cascade, a cheap screen then the full panel: "Trust or Escalate" (https://arxiv.org/abs/2407.18370). Gives up: a lighter model is more lenient.
3. Fewer, larger turns: Cloudflare cut $1.12 to $0.72 a run (https://blog.cloudflare.com/obsessive-inference-optimization/). Small saving here.
4. Early exit on the first confirmed major. Gives up the candidate's full fault list.
5. One candidate per round. Fewer changes tested per round.
6. Guard before judging: skips judging a candidate the Guard would reject.

Recommended: diff-scoped judging with carried per-piece verdicts, with the full fresh 3-judge judging kept for the confirmation of a 0.

## Ranked for this loop

Against a 40-minute round (judging 29, building about 10, Guard 2.5-6.5):

1. Carried verdicts for unchanged pieces: 1-3 turns a session in place of 28; judging about 4-5 min; saves about 24 min. Wrapper patch.
2. Worker's pre-candidate checks cut to the cheap ones, the tool's full Guard left on the winner: saves several minutes of building (the worker's Guard runs were never timed). Plan line.
3. `CANDS=1` with full judging: saves about 20 min; after 1 only about 3 more. Wrapper line.
4. Early exit: after 1, about 1-2 min. Wrapper patch.
5. Bigger turns: 1-3 min; breaks comparability.
6. Sonnet or Haiku screen: little left to save after 1, and more lenient. Not recommended.

The PASS rule is untouched: `confirm_pass` uses the original `judge_sets` on all 28 pieces plus the anchors (13-20 min, only when a 0 appears). Expect more confirmation runs: a 0 on 1-3 re-judged pieces is likelier than on 28.

Best combination, 1 plus 2 plus a reordered Guard: about 11-14 min a round against 40, plus 13-20 min for each confirmation of a 0.

## Build and guard time

- CI practice: fastest, highest-signal checks first; stop at the first failure; independent checks side by side (https://www.software.ac.uk/blog/continuous-integration-fail-fast-and-fail-first).
- Before each `cand` the worker runs only `tells.ts` (1.15 s; round 2's failure was a tells failure), `tsc` and oxlint. The full Guard stays in the tool, once per round, on the winner before any keep, so the golden replay gates every kept commit.
- Guard cheapest first: `npx tsx scripts/tells.ts && npm run check && npm run yardstick && npx tsx scripts/golden.ts --diff`.
- Keep Deadlock closed during the loop: golden 238 s with the game running against 100.6 s; yardstick 60 s against 14-35 s.
- Do not use `golden.ts --logs <n>`: the replay is the only behaviour check.
