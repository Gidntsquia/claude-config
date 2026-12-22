# An algorithm-optimizing loop done right: what working loops do and what this one needs

Answers: how to set up a loop that optimizes a model against a number, what the judge-loop skill gives the worker between rounds, which design rules make it effective, whether to score on accuracy or log-likelihood, how the earlier loop here went.

Researched Dec 15, 5:25 PM ET.

## What the skill gives in number mode

- Between rounds the worker gets only the score: `results.tsv` (score, keep or discard, change) and `history.md` (`judge-loop.py:1067-1101`). `faults.md` is judge mode only.
- Keep rule is strictly better than the kept best with Guard exit 0. No keep margin, no re-run (`judge-loop.py:1036`).
- On differing candidates SKILL.md says only "Make one change per candidate" and "leave a change that a `discard` row already tried" (`SKILL.md:42-43,51`). No rule that the 3 try different ideas.
- No mixed mode: `Mode:` is `judge` or `number` (`judge-loop.py:125-127`). Capture's files are stored in `plans/loop/round-N/cand-K/out/` and read by nothing; the plan must tell the worker to read them.
- Judge mode does not fit: agreement is a fixed number (`claude-config/plans/research/judge-loop-task-fit.md:57-62`).

## What the repo has for telling where the call disagrees

- In code: `SLICES` (top two under 0.5 apart, every card below zero), `marginOf`, `calibration`, `rerollAgreement` in `scripts/train/proof-stats.ts:21-97`, written by `proof-text.ts` into `report/calls-proof.md`.
- Y1 by round, tier, margin bin, hero, Enhanced and the over- and under-called cards exist only in `plans/research/calls-all-data-review.md:43-58`, made by scratch scripts that are gone. A per-slice error table for the loop needs a new read-only script.

## The earlier loop here

- Judge-mode code loop, Dec 13-14: 8 rounds over 34.5 h of wall time, about 4.2 h judging and about 26 h idle (21.5 h unrecorded, then three usage-limit stops). About $245. Ended `stopped: time limit` (`loop-run-0514.md:9-60`).

## How working loops are set up

- Autoresearch keeps a change only when the validation number beats the best, logs to `results.tsv`, has no noise floor. One overnight run kept 15 of 83 (about 18%); a user's 700 runs gave 6 "improvements" with "zero confidence" until a noise band with keep, discard and retest was added.
- AIDE: greedy search on a validation score. AIRA (Meta, UCL) found systematic overfitting to validation; AIRA2 hides validation labels from the agent.
- OpenEvolve, ShinkaEvolve, GEPA: a score plus feedback text each round.
- The skill already has the score, keep-best, the log and one change per candidate. The plan must add: a feedback file, a keep margin in SE, varied candidates, a held-out final check the worker does not tune on, a no-keep stop, an idea log.

Sources: https://www.datacamp.com/tutorial/guide-to-autoresearch, https://dev.to/dean0x/how-i-built-eval-tools-for-karpathys-autoresearch-144b, https://arxiv.org/pdf/2502.13138, https://arxiv.org/html/2507.02554v1, https://arxiv.org/pdf/2603.26499

## Five design rules

1. Score with paired, match-grouped 5-fold cross-validation inside Fit (SE about 0.05); frozen and fresh Test are read once at the end.
2. Keep only on a gain of at least 2 paired SE (about 0.12 to 0.15), with the Metric printing gain minus margin, since the skill keeps on a bare "<".
3. Error analysis by slice before each round: margin under 0.5 (about 50% Y1 on 24% of sets), round 3, all-negative sets, Enhanced miscalibration.
4. One hypothesis per candidate with a predicted gain, 3 different ideas a round, and an idea log of every tried change with its measured gain.
5. Stop after 2 rounds with no keep, or a cap of 4 to 5 rounds. Expect 1 keep in 5 or 6 tries.

A waste if it scores on the 300-set sample, keeps on a raw "<", or lets candidates retune on Test.

## Y1 or log-likelihood

- Y1 is accuracy: not a proper score, moves in steps of 1/N. Held-out log-likelihood of the kept card separates small changes in fewer sets (Harrell, https://www.fharrell.com/post/class-damage/, https://www.fharrell.com/post/addvalue/).
- No script prints held-out log-likelihood today.
- A change to the tie or re-roll rule cannot move Y1 or log-likelihood; those are read on either-card and re-roll agreement.
- Recommended: cross-validated log-likelihood as the Metric, Y1 not lower as the Guard, Y1 as the reported number.
