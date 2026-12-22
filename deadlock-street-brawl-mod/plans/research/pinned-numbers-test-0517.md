# The call's pinned numbers tested: round weights, close margin, deal count, other constants (0.5.17)

Answers: is there evidence the round weights, the close-card margin or the 600 redeals give better advice, what measured or derived form replaces each, which other hand-set constants sit in the call's path.

Researcher pass of 2026-12-16, finished 11:28 AM ET. Script `/tmp/claude-1000/s/975846445388/scratchpad/group-s/s.mts`, output `/tmp/claude-1000/s/975846445388/scratchpad/group-s/out-s.txt`. The re-roll threshold is in a separate file.

## Round weights: where they come from

0.707 and 0.414 are the shares of all matches that reach round 4 and round 5 (Fit window, 375,634 matches: 0.704 and 0.412). They are the chance a round is played given only the current round: 1 / 1 / 1 / 0.704 / 0.412 for a draft in rounds 1 to 3, and 0.586 for round 5 from a round-4 draft.

By score (Fit, both sides):

| Draft before round, score | n | Chance r4 is played | Chance r5 is played |
|---|---|---|---|
| r1 0-0 | 751,268 | 0.704 | 0.412 |
| r2 1-0 | 751,268 | 0.704 | 0.412 |
| r3 2-0 | 464,692 | 0.522 | 0.323 |
| r3 1-1 | 286,576 | 1.000 | 0.558 |
| r4 2-1 | 529,214 | 1 | 0.586 |
| r5 2-2 | 309,866 | – | 1 |

The score changes the weights only for the round-3 draft. The mod does not read the score: `Reads` (`src/draft/core/types.ts:16`) has no score field and `src/draft/panorama/hud.ts` reads only the round label.

## Round weights: effect

W0 all 1, W1 the 0.707/0.414 form, W2 by round and score. No difference reaches 2 SE.

- 1,000-set sample: W0 against W1 the top card differs in 34 sets; W2 against W1 in 2.
- 453 logged choices: W0 against W1 9 top cards differ; W2 equals W1 (the logs have no score).
- Tune take agreement (15,163 sets): W0 60.85%, W1 60.65%, W2 60.66%; W0 minus W1 +0.20 (SE 0.12).
- Kinds iii / iv: sample W0 15/122, W1 15/115; logs W0 10/35, W1 10/33.
- Win side: W0 against W1 +1.4 points on Tune (SE 4.0).

## Close margin: what `tie` is

- `tie` (0.0386) is the median bootstrap SE of the summed score over every hero x item x round cell (`cardScores`, `scripts/train/rounds/fit.ts:112-118`), so it already contains the rounds left; `tie` times rounds left counts them twice.
- The per-run bootstrap tables are not on disk (`build/train/rounds/` holds logs, `fit-state.json`, `full.bin`, `hero-only.bin`, `ranked.bin`); `spreadOf` and `median` (`fit.ts:146,268`) keep only the median.
- An analytic pair SE (diagonal, 1/sqrt(0.2 x owned Fit rounds + 16) per term; the 0.2 set to match one known cell; no covariances) gives a median card-score SE of 0.077, twice `tie`. Possible cause, not verified: bootstrap runs of only 60 iterations (BOOT_ITER, `fit.ts:24`) understate the spread.

Share of sets marked close, 1,000-set sample:

| Rounds left | Pair SE median | tie x k | Close: tie flat | Close: tie x k | Close: pair SE |
|---|---|---|---|---|---|
| 1 | 0.035 | 0.039 | 28.1% | 28.1% | 27.2% |
| 2 | 0.048 | 0.077 | 17.1% | 30.3% | 17.5% |
| 3 | 0.063 | 0.116 | 17.9% | 38.4% | 26.2% |
| 4 | 0.077 | 0.154 | 8.4% | 30.5% | 16.2% |
| 5 | 0.102 | 0.193 | 12.3% | 30.8% | 23.1% |

Totals: tie flat 15.6%, tie x k 32.6%, pair SE 21.2%.

## Close margin: what it means on Tune

- Inside the pair SE: players split first to second about 54:46; round-win gap between takers -0.2 points (SE 1.7). Just outside: +4.0 (SE 1.8). Beyond: +2.4 (SE 1.0).
- Inside tie x k (4,807 sets): 45.9% keep the first, 36.3% the second; gap +1.1 (SE 1.2). Beyond 2 margins: +3.4 (SE 1.3).
- These compare players who chose differently, so they are confounded.

## 600 redealt sets

Monte Carlo SE of the expected best at 600 deals: median 0.0074, 90th percentile 0.0132 (round 1 0.0114, round 5 0.0036). Across 3 seeds the re-roll call flips in about 20 of 1,000 sets.

## Other hand-set constants in the call's path

- `call.ts:9-10` REROLL_TIES [2,1] x tie (the re-roll margin); `call.ts:13` REROLL_DEALS 600; `call.ts:14-15` seed mixers 131 and 17; `call.ts:53` the close test on flat `t.tie`.
- `win-table.ts:3,125` GRADE_TENTHS [1,3,7,9]: the hero letters cut the hero's item list, ranked by the model, at 10/30/70/90%.
- `win-table.ts:105` plate sign against `cuts`, the 0.1/0.3/0.7/0.9 quantiles (SIGN_QUANTILES, `fit.ts:29`) of the per-round score of every plain cell: read from data at hand-picked levels.
- Display only: `plate-text.ts:7` rounding, `bonus-value.ts:6` BONUS_NAMED_MAX 6. Neutral defaults: `card-deal.ts:36-37`. Game rule: WIN_ROUNDS 5.
- Fit side: KEEP_SE 2, BOOTSTRAPS 24, BOOT_ITER 60, RANK 8, BYTES_CAP 40000; L2 is tuned on Tune.

## Answer A: round weights

No measure favours any weighting. The weights are not a tuned number: an item adds value only in rounds that are played, so weighting each round by its chance of being played is the expected value. Recommended: the chance each round is played given the current round, counted from the Fit matches at fit time and stored in the table's facts (about 30 bytes); the by-score version only if the HUD ever reads the score.

## Answer B: close mark

The derived mark is the pair's own SE of the score difference. Inside it players split near even with no win gap; it marks 21% of sets against 33% for tie x k. Bytes: per-cell hero-item SE is 22,982 bytes as JSON thousandths (7,612 at one digit a cell); `data/win-table.json` has about 2,826 bytes free, so it needs a separate file (vpk room allows). The SEs should come from the fit's Hessian or from bootstrap runs kept per cell, not from the 0.2 x n stand-in.

## Answer C: practices and remaining constants

Keep a change only at 2 paired SE: nothing here passes, so no pinned number is supported "because it helps". Treat next: round weights at fit time; close margin as pair SE; deal count sized to a Monte Carlo SE or the expected best worked out exactly over the pool (cost not measured); letter and sign quantile levels are hand-set with no evidence either way.

## Not verified

Bootstrap pair SE (runs not stored; `rounds:fit -- --bootstrap-only` changed to write per-cell runs, about 90 min); why the analytic SE is twice `tie`; a Hessian-based pair SE; the cost of an exact expected best; the score read in the game.
