# Review of the terminal-pet capybara worker/judge loop

Answers: How the terminal-pet capybara worker/judge loop ran, why round 13 converged after earlier versions stalled, what it cost, which parts are general and reusable, which are capybara-specific.

Researched 2026-12-12, about 9:25 AM ET, by the researcher (repo tier, files in `/home/jaxon/files/terminal-pet` only).

## Three versions; only the last converged

- (a) Rounds 8-10: `scripts/capy_judge.sh <pose>`, one headless judge (`claude -p --model opus --effort medium --allowedTools Read`, line 47) reading one sheet PNG. Round 8 first used a fresh-context subagent (`plans/JUDGE_LOG.md:2`). Reply: `CAPY=YES|NO`, `A<n>=MET|NOT` per checklist item, one `FIX:` sentence.
- (b) Rounds 11-12: `scripts/capy_panel.sh` → `capy_panel.py`, three headless judges; round 12 demanded at least 3 faults per animation.
- (c) Round 13, converged: `scripts/capy_panel.py` (docstring lines 1-43). Judge command at lines 124-127: `claude -p --input-format stream-json --output-format stream-json --verbose --model opus --effort medium --max-budget-usd 6 --max-turns 40 --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence`, fresh per judged set, run in the neutral folder `~/.cache/judge-panel/j<k>`, at most two at once. Prompts: `scripts/capy_panel_prompt.txt`, `scripts/capy_panel_filter.txt`. Subcommands: `--calibrate`, `--baseline`, `--cand K "<fault>" "<change>"`, `--judge-round`, `--history`, `--status`, `--rejudge`.
- Between rounds the worker reads the judge reply files, `plans/r13/results.tsv`, `faults.tsv`, `state.json`; `--history` gives the 20 best rows plus every row for the target animation.

## What the round-13 judge sees and returns

- Sees: PNG strips of real 96x22 terminal captures, each with a 4-letter code, sent as image turns.
- Step 1, blind: one walk frame alone → `CODES=` / `ANIMAL=<one word>`.
- Step 2, once per animation (10): the strip beside uncaptioned reference photos → `OVERALL=<one sentence>` and zero or more `FAULT=<photos show> | <drawing shows instead> | <part> | <major|minor> | <confidence 1-5>`.
- Step 3: strips again, shuffled → `RANK=<codes, worst first>`.
- Second pass (filter prompt): each claimed major, shuffled → `CLAIM n=<what I see> | CONFIRM|REJECT`.
- Score = confirmed majors over 3 judges and all animations. A judge's verdict is PASS when it named the animal and none of its majors is confirmed (`capy_panel.py:573-576`).

## The logs

- `plans/JUDGE_LOG.md` is rounds 8-10 only. Standing r1-r47: FAIL until r44 and r46 PASS, r47 FAIL. Lying r1-r13: PASS at r13. Soaking r1-r17: never passed. The user rejected those PASSes as "an eldritch horror" (`archive/EVAL-2026-12-09-capybara-r9-script-driven-judge-loop.md:27`).
- `plans/r13/JUDGE_LOG.md` (50 lines): calibration, all judges FAIL the round-11 set (score 45) and the round-9 set (54); one line per judged set; ends `PASS | round 12.1 | ad8895e | 2026-12-12 01:38 ET`.
- Kept score by round (`plans/r13/REPORT.md` table 1): baseline 15, r1 12, r5 11, r9 8, r10 5, r12 0. Rounds 2-4, 6-8, 11 discarded. 36 candidates judged, 5 kept.

## CAPY_ANATOMY.md

A reference and rubric written by the worker (round 7, saved at the user's "Save it"; rewritten in round 11 from `plans/research/capybara-appearance.md` and `capybara-motion.md`). In rounds 8-10 its A-items were the judge's checklist. In round 13 no judge sees it; only the worker uses it for proportions, and the judges compare against photos.

## Stop rule and anti-gaming rules (round 13)

- PASS = all three judges name the animal blind and no confirmed major remains in any animation; no round cap (PLAN.md R14). The 8-hour stop (R15) was replaced by the user at 10:22 PM ET Dec 11: "I've lifted the guard until 8am. Continue working until then".
- In practice the usage guard limited rounds: 30 headless launches a day, a round costs 4 (3 `--cand` + 1 `--judge-round`).
- Judges are fresh per set: "no judge sees another candidate, an earlier round, a score, or any word that a set is new or revised"; neither prompt names the animal.
- Both prompts frozen after calibration, hashes logged on every line (R9).
- `--cand` refuses a parameter within 5% of a value already tried and discarded (`capy_panel.py:817-834, 998-999`).
- Keep or reset in code: fast-forward only if the score is below the kept best's, all three judges named the animal, and posture failures do not exceed the kept best's (`capy_panel.py:1056, 1070-1081`).
- No line forbids the worker from editing `capy_panel.py`; the prompt-hash check guards only the prompts.

## Rule lines quoted from terminal-pet plans/PLAN.md

- R1: "A judged set's score is its count of confirmed majors (R8) summed over three judges and all animations."
- R3: "The lowest-scoring candidate is kept only if its score is below the kept best's, all three judges name the animal blind, and its posture-check failures (R12) do not exceed the kept best's; otherwise git returns to the kept best."
- R5: "no candidate sets a parameter within 5% of a value a `discard` or `old-prompt` row already tried for the same fault."
- R9: "If any judge passes either: the prompts are tightened and calibration repeats; else both prompts are frozen and their hashes logged every round."
- R13: "faults named by two or more judges are worked first; faults from one judge are recorded in the table and worked once they recur in a later round."
- R14: "PASS = all three judges name the animal blind and no confirmed major remains in any animation. No round cap."
- Archived: r8 R6 "Loop draw -> sheet -> judge -> fix per pose"; r9 "Make the loop a program, not a resolution."; r9 R5 "12-round cap, keep best."; r12 R10 "Must fail what I rejected".

## Why round 12 stalled (loop-stall.md)

Majors stayed at 169-216 over 20 rounds, swinging 10-25 a round. The prompt forced faults ("three at least", "When unsure ... rate it major"; the parser needed 3+ FAULT lines). Nothing kept the best round or reverted. Parameters reversed back and forth (HEAD_DROP 4.5, 3, 1, 3, 4, -5, 2). No passing set was ever calibrated. Under the unanimous rule a good drawing passes half the time only if a false major comes up under 2.3% of the time. Sourced fixes that became round 13: autoresearch keep-or-reset with `results.tsv`, OPRO scored history and several candidates, per-finding reasoning and confidence, a second-pass filter, calibration against the owner's labels, majority of 3.

## Making the judge stricter (critical-judge.md)

Ranked: (1) calibration, the judge must fail the known rejected frames; (2) yes/no per part against an attached photo; (3) pairwise against the photo; (4) a line-up against other animals; (5) a judge per part. "Find faults" wording alone is weakest.

## What the user said

- Before round 13: "the worker has made excellent progress on the capybara. However, it seems now to be in a loop and not actually be improving the capybara with each step"; "My main focus is getting the worker/judge loop to figure this out themselves".
- Earlier rejections: r9 "This looks like an eldritch horror"; r11 "None of the frames look right".
- On the converged result (`plans/EVAL.md:20-25`): seated pose under the sitting photo, "Works"; verdict "rerun worker" only because cargo could not resolve crossterm on that machine.

## Cost

- Round 13: 36 judged sets cost $132.63, about $3.68 a set and $11 a round (summed from `plans/r13/round-*/cand-*/result.json`; excludes calibration, baseline, re-judges). Each `--rejudge` (2 sets, 8 runs): $7.68 and $7.37. Rounds 25-35 min each; judging about 11 min.
- Round 12: $2.60-2.80 a round, about $54 for 20 rounds. Round 11: $0.80 a round. Rounds 8-10: not recorded.

## A. The loop as it ran (round 13)

1. Calibrate: all 3 judges plus the second pass must FAIL both sets the owner rejected; then the prompts are frozen.
2. Baseline: score the kept best (15).
3. Each round the worker reads faults and history and builds 3 candidates on the target animation.
4. `--cand` checks the 5% rule, runs `measure`, commits to a branch, captures frames.
5. `--judge-round`: 3 fresh blind judges per set, then the CONFIRM/REJECT filter.
6. Keep the lowest score below the kept best, or reset to it.
7. The next target is the animation ranked worst.

12 rounds, 36 sets. All of that is in the plan and code. Improvised by the worker: one change per candidate so effects can be told apart, candidates in scratch worktrees, reopening rounds that hit the usage limit, `--rejudge`.

## B. What made it converge, and the problems with their fixes

- Keep-or-reset with a scored history; before it, 20 rounds stayed flat near 180 majors.
- Several candidates per round.
- Neutral prompts with no forced-fault rules, zero faults allowed.
- Each fault stated against the photo, with severity and confidence.
- A second-pass filter: about 45 of 101 claimed majors confirmed at calibration.
- Calibration on the rejected frames, which fixed the lenient judges of rounds 9 and 11.
- Blind naming and uncaptioned photos for every pose.
- Memoryless judges that never see earlier rounds.
- Mechanical posture checks gating keep.
- Rank-worst to pick the target.

Problems → fixes: agent stopping early in round 8 → script-driven loop; usage-limit crashes → rounds reopened; judges disagree (71% of confirmed majors came from one judge) → one-judge majors worked only once they recur.

Unfixed: judge noise. The same frames move about 5 between draws; the PASS (0) re-judged at 6 and 6. Researcher's recommendation: lift keep-or-reset, calibration, the second-pass filter and several draws per verdict, because noise, not leniency, was the last failure.

## C. General versus capybara-specific

General: a frozen, hashed judge prompt; calibration against outputs the owner rejected (and ideally one the owner accepted, never done); fresh, memoryless, tool-less judges in a neutral folder; faults as reference-vs-output with severity and confidence, zero allowed; a second-pass confirm filter; score = confirmed majors; N candidates per round from the kept best; keep-or-reset in git; scored history with "don't retry near a discarded value"; rank-worst to pick the target; deterministic checks gating keep; re-judge before declaring PASS; a launch budget per round.

Per-task slots (the only parts that named the capybara): the reference set, the parts taxonomy, the medium caveat (terminal blocks are not faults), the blind-identification step, the mechanical checks, the capture step, the parameter-based 5% rule.
