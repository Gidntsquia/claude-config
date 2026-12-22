# Finishing a judged loop that is one fault from passing

Answers: how to finish a judge loop stuck at one fault, which earlier loop practices apply, how long earlier rounds took, stop rules, what makes a cheaper pass untrustworthy.

Researched 2026-12-14 12:42 PM ET from earlier research files only (no web fetch).

## Round length in the earlier loops

- Capybara round 13 (the version that converged): 25-35 min a round, judging about 11 min of that. A round was 3 candidates, 3 fresh Opus judges per candidate, then a confirm/reject filter pass: 4 headless launches, about $11. Round 12's rounds started 30-45 min apart (about $2.70 each). The usage guard (30 launches a day, 4 a round) and rounds reopened after usage-limit crashes capped the run; per-round time did not.
- Slowpoke finished 1 judged round (3 candidates, $6.10). Its page showed "0.5 h of 2.0 h" judged time against 7.12 h of wall time, so most of the time went outside judging. The files do not say where.
- Sources: `/home/jaxon/files/claude-config/plans/research/capybara-loop-review.md` "Cost", "Stop rule and anti-gaming rules (round 13)"; `/home/jaxon/files/terminal-pet/plans/research/loop-stall.md` "Why the loop stalls"; `/home/jaxon/files/claude-config/plans/research/slowpoke-run-review.md` "A. The loop never passed", "B. What the page said".
- Unverified: why Slowpoke's wall time was far above its judged time. `slowpoke-run-review.md` gives both numbers and no cause; the Slowpoke repo was not read.

## Stop rules and the last fault

No file has a "last fault" procedure, and none says to fix the last fault by hand and judge it once. What they say:

- `converging-loop-outside.md` "B. What makes it converge": cap at 3-5 rounds plus 2 rounds with no improvement, then the user decides. Most gains come in rounds 1-3; scores plateau by about 10.
- `code-judge.md` "Proposed Judged loop section": stop after 4 rounds or 2 rounds with no keep. "How to make the judge strict" adds "do not fix every finding".
- `converging-loop-outside.md` "C. Failure modes": a reviewer always finds something, so cap the findings and fix correctness gaps only.
- `capybara-loop-review.md` "B. What made it converge": judge noise was never fixed. The passing 0 scored 6 and 6 when judged again, so judge again before declaring PASS. R13: a fault named by one judge is worked only after it comes back in a later round.
- `loop-proof.md` "A." and `converging-loop-outside.md` "Anthropic: harness design": the harness author often preferred a middle round over the last one; a person signs off; pivot to a different approach when scores stall.
- No file says to change the judge mid-run. Prompts are frozen and hashed after calibration (capybara R9; the code judge's `check` locks them).

## Practices that apply here

Apply:

- Round cap plus a no-improvement cap, then the user decides (this run is past 7 rounds, beyond every cap the sources name).
- Keep a candidate only if it beats the kept best.
- One change per candidate (Slowpoke "F.5": a bundled fix scored worse).
- Targeted feedback, not "improve it".
- Judge again before trusting a pass.
- Anchors re-checked before a 0 counts as PASS.
- Frozen prompts.
- A one-judge fault is worked only once it recurs.
- Do not fix every finding.
- A launch budget per round.
- A person reads about 10 confirmed and 10 rejected claims after PASS.
- Middle rounds stay visible.

Do not apply (pictures or another task): blind naming of the animal, reference photos, posture checks and the 5% parameter rule (capybara "C. Per-task slots"); Slowpoke's frame size and 85 px phone pictures; the seated-pose evidence and HEAD_DROP reversals; the `/goal` Haiku evaluator note.

Recommended: round cap, best-so-far acceptance and judge-again-before-PASS, because these three bear directly on one fault left and slow rounds.

## Ways to finish the last stretch

1. A targeted fix of the named fault, judged once. Targeted feedback and one change per candidate are supported, but a single judging of a 0 is not trustworthy (capybara's 0 re-judged at 6 and 6; Slowpoke's noise was about ±10).
2. Rounds of 1 candidate. Fewer launches, but the files credit several candidates a round with convergence (OPRO; capybara "B").
3. A round cap with a stop rule. All sources recommend it.
4. Accept the kept best. Supported by "do not fix every finding", "a reviewer always finds something" and the person signing off.

Recommended: a capped finish. Judge round 8 first (the researcher's inference; no file covers a built, unjudged round), at most 2 rounds or stop at the first round with no keep, small one-change candidates aimed at the named fault, keep only a score below 1, judge any 0 a second time and re-check the anchors before PASS. If no round reaches 0 within the cap, the user decides whether to accept the score-1 kept best.

## What makes a cheaper pass untrustworthy

Risks:

- Fewer judges: noise decides the score. Rating Roulette found the most consistent judge gave the same verdict on all 3 identical runs 61% of the time; a majority of 3 raised accuracy (`loop-stall.md` "Published systems: keeping only what improves").
- Judge pass rates can rise while quality does not; a strict 3-judge ensemble still accepted 55% of bad answers (`loop-proof.md` "Judge scores rising").
- Fewer files judged: each file is cut at 60,000 characters, so an untouched or truncated file escapes judging (`code-judge.md` "How the judge loop works").
- The judge cannot see unused exports or cross-module duplicates (`code-judge.md` "What the judge cannot establish").

Checks that keep a pass meaningful:

- Before PASS counts, all files are judged by the full 3 judges plus the filter, and the anchors are judged again, including `wrong-planted` (`judge-loop.py:646-707`, `:744`).
- A second judging of the passing set.
- Frozen, hashed prompts.
- Guards the worker cannot edit: `npm run check`, golden `--diff`, tells at 0.
- A person reads about 10 confirmed and 10 rejected claims.

Recommended: screen with cheaper rounds and grant PASS only after a full judging, a re-judging and the anchors, because single or partial judgings are within the noise seen in both pet loops.
