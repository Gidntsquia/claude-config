# The re-roll rule tested against real re-rolls (0.5.17)

Answers: does a real re-roll deliver the gain the model predicts, what is keeping the re-roll worth by round and set, what each re-roll rule variant does to the re-roll rate and to the user's four named sets, how the call treats Enhanced cards, why a strong player re-rolls example 9.

Researcher pass of 2026-12-16, 9:25 to 9:27 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-i/` (`p1.mts`, `p2.mts`, `out1.txt`). Sets with a tier spread over one (the phantom low card) or an unknown id were left out throughout.

## Predicted against realised gain

16,517 re-rolled replay sets with the redealt set on record, 2,405 matches (5,610 pairs left out for a phantom card or unknown id, 874 with no token on record).

| Slice | n | Predicted | Realised | Difference (SE) |
| --- | --- | --- | --- | --- |
| All | 16,517 | 0.103 | 0.110 | +0.007 (0.002) |
| Round 1 | 687 | 0.153 | 0.159 | +0.006 (0.017) |
| Round 2 | 5,674 | 0.133 | 0.145 | +0.012 (0.005) |
| Round 3 | 4,847 | 0.099 | 0.100 | +0.001 (0.004) |
| Round 4 | 3,387 | 0.084 | 0.090 | +0.007 (0.005) |
| Round 5 | 1,922 | 0.041 | 0.048 | +0.006 (0.004) |
| High-elo only | 11,457 | 0.107 | 0.115 | +0.008 (0.003) |

By predicted-gain band: below 0 (n 5,427) -0.206/-0.199; 0 to 0.05 (1,338) 0.025/0.037; 0.05 to 0.1 (1,459) 0.075/0.073; 0.1 to 0.2 (2,506) 0.149/0.158; above 0.2 (5,787) 0.398/0.405. No band shows a shortfall.

The deal model (`redealt`, `card-deal.ts`) is right on average, in model units. This test scores both sides with the same table, so it cannot see error in the card scores.

## What a re-roll keeps

Of 17,391 re-roll pairs: the rare flag of every slot in 100%; the Enhanced state slot by slot in 16,970 (97.6%); each slot's tier in 16,704 (96.0%). A replaced card came back in 3 redealt sets; an owned card was offered in 0. Not checked: whether the 687 tier and 421 Enhanced mismatches are misreads.

## Tokens and sets

- One token a round, refilled every round (`rerollsPerRound` = [1,1,1,1,1]; `scoring-0-5-8.md`), never carried.
- High-elo player-rounds (42,084): 0 re-rolls 60.5%, 1 re-roll 37.9%, 2 re-rolls 1.6% (676; only 161 followed a round with an unused token; the random-hero extra token was not split out).
- The replay holds 3 distinct sets for only 11.7% of player-rounds, 2 for 83.3%, 1 for 5.0%; the first set is mostly missing from the record, so set-1 figures are thin.
- Players' re-roll rate with a token: set 1 1.7% (86 of 4,972), set 2 16.9% (6,762 of 40,027), set 3 27.8% (9,770 of 35,118).

## The value of keeping the token

In shipped win-value units, on the 1,000-set sample; mean (p10 / median / p90):

| Round, set | n | Value |
| --- | --- | --- |
| r1 set 2 | 28 | 0.172 (0.124 / 0.171 / 0.206) |
| r2 set 1 | 18 | 0.208 (0.173 / 0.192 / 0.270) |
| r2 set 2 | 171 | 0.133 (0.100 / 0.130 / 0.170) |
| r3 set 1 | 29 | 0.168 (0.144 / 0.164 / 0.202) |
| r3 set 2 | 160 | 0.112 (0.084 / 0.108 / 0.147) |
| r4 set 1 | 17 | 0.131 (0.095 / 0.131 / 0.169) |
| r4 set 2 | 111 | 0.102 (0.077 / 0.102 / 0.128) |
| r5 set 1 | 11 | 0.079 |
| r5 set 2 | 44 | 0.051 (0.042 / 0.051 / 0.059) |

With rounds weighted the values are 20 to 30% lower (r2 set 2 0.105, r4 set 2 0.081).

How computed: each later set of the round is dealt from `data/draw-rules.json` (that set's normal and rare tier, `rarePerCard`, `enhancedPerCard`), 150 draws scored with `winScore`; each draw's own re-roll expected best uses 150 deals per rare and Enhanced pattern. Value going into set 3: V3 = E[max(0, expected best - best)]. Value going into set 2: V2 = E[max(gain, V3)]. Set 2 uses V3 and set 1 uses V2; future decisions use no margin. Approximations: owned cards are those of the current set; the card taken now is neither added to them nor removed from later pools. About 30 ms a set in node; in-game time not measured.

## Re-roll rate under each variant

1,000 high-elo sets with a token and a known action (seed 14, from 62,138). Players re-roll 21.1%.

| Variant | Call's re-roll rate | Re-roll agreement | Whole-action agreement |
| --- | --- | --- | --- |
| Shipped | 36.4% | 65.7% | 45.4% |
| Token value | 25.5% | 72.4% | 47.7% |
| Rounds weighted (r4 0.707, r5 0.414) | 32.5% | 67.0% | 45.4% |
| Both | 23.5% | 72.8% | 47.6% |
| Both, margin 0 | 38.3% | 66.0% | 45.8% |
| Both, margin 0.1 | 21.3% | 73.6% | 48.2% |
| Both, margin 0.15 | 15.2% | 75.5% | 48.4% |
| Both, margin 0.2 | 10.5% | 76.2% | 47.4% |

Round 4, call against players: shipped 31.8/28.4, both 14.2/28.4, both + 0.1 11.8/28.4. Set 3: shipped 37.3/31.7, both 34.9/31.7.

## The user's four named sets under each variant

- Example 3 (Infernus round 3): shipped and rounds-weighted call re-roll (best 1.507, expected 1.636, token value 0.145). Every variant with the token value takes Rapid Recharge Enhanced (gain after token value -0.016, or -0.023 weighted). Matches the user.
- Example 7 (Kelvin round 2): shipped, token value, weighted and both call re-roll; "both" by only 0.0008 (0.078 against 0.0772), inside the Monte Carlo noise of 0.006 to 0.014. Both with margin 0.1 or more takes Rapid Recharge, which the user accepts. Token value alone needs a margin of 0.15 or more.
- Example 9 (Kelvin round 4): no variant calls re-roll (-0.054 shipped, -0.043 weighted). Shipped and token-value variants take Toxic Bullets; every weighted variant takes Healing Nova, the card the replay player kept. None matches the user's re-roll.
- Solomon round 2, set 3, no token: every variant takes Spirit Burn. Matches the user.

## Enhanced sweep

Sets with exactly one Enhanced card, high-elo replay. Enhanced / re-roll / plain:

- With a token (n 10,381): call 50.2 / 41.2 / 8.6; players 59.3 / 28.5 / 12.2. When the call re-rolls, players took the Enhanced card in 46.3% (1,980 of 4,276).
- By round, call then players: r1 46.0/47.3/6.7 and 66.5/23.1/10.4; r2 48.0/44.9/7.1 and 60.8/29.8/9.4; r3 50.4/43.1/6.5 and 59.9/28.4/11.7; r4 50.4/39.2/10.4 and 57.7/27.7/14.6; r5 55.6/30.7/13.7 and 54.7/29.2/16.1.
- No token (n 3,675): call Enhanced 78.0%, plain 22.0%; players Enhanced 79.6%, plain 16.7%.
- The user's logged drafts, 60 such sets with a token: call 30 Enhanced, 25 re-roll, 5 plain; the user took Enhanced 46, re-rolled 13, plain 1. 15 times the call re-rolled where he took the Enhanced card.

## Re-rolling past the model's own best card

In the 1,000-set sample the shipped call re-rolls and the player kept a card in 248 sets. The kept card is the model's best in 58.5%. So in about 145 of 1,000 sets the call re-rolls past the card the model itself ranks first and the player kept.

## Answer A: does a re-roll deliver the predicted gain

Yes, in model units: realised gain is 1.07 times predicted, in every round and band. The deal model has no shortfall, so no margin can be sized from the deal. Any gap between predicted and real round wins is in the card scores (the slope of 0.026 and logits about 12% too steep, `calls-rejected-anatomy-0517.md`).

## Answer B: which re-roll rule the facts support

- The token value is the gap the data and the published decision rule support: 36.4% falls to 25.5% and example 3 is fixed; code only in `src/draft/core/` (`call.ts`, per-set tiers already in `DrawRules`).
- Rounds weighted needs two numbers from 377,431 matches, in `win-table.ts` or the table facts; with the token value: 23.5%, Healing Nova on example 9, example 7 a re-roll by 0.0008.
- A margin of 0.1 on top gives 21.3% and fixes example 7, but nothing measured gives that size; margin 0 gives 38.3%, so some margin is needed until the scores are shrunk. Round 4 is under-called under both (14.2% against 28.4%).

Researcher's recommendation: token value plus rounds weighted with the shipped margin now, and a margin from per-cell SE or shrunk scores in place of a tuned 0.1.

## Answer C: why a strong player re-rolls example 9

Players re-roll more when the model's best card is one players on that hero rarely keep. On round-4 set-2 sets with a best of 0.4 to 0.6, players re-roll 36.5% (n 501) when that card's kept rate is under 15%, 24.4% (864) at 15 to 35%, and 12.3% (697) at 35% or more; the pattern holds at every value band and on set 3. In example 9, Kelvin keeps Toxic Bullets 1 of 29 times, Healing Nova 5 of 17, Spirit Snatch 2 of 20. Kept rates are in-sample; the call's own rate in these cells was not computed.

Researcher's recommendation: test a kept-rate prior, or shrinkage of thin hero-item cells toward players' choices, before any re-roll constant.

## Answer D: practices that apply

A value for keeping the token (0.5.13's `hold`, now measured); decide on posterior means, with a margin only for costs outside the model; judge re-roll on value, not agreement; keep a change only at 2 or more paired SE; replay the user's logged drafts and list flips; `golden --diff` and `yardstick -- --update` after a change under `src/draft/`; keep `gain`, `expected`, `best` in `SBH draft`, add a `hold` field, and make the hover rows add up in one unit; drop replay sets with a tier spread over one. No longer applies: a fixed multiple of the median SE as the margin.

## Not verified

- Per-cell bootstrap SE behind a data-sized margin: no call made; needs `fit.ts` to keep per-cell runs.
- Whether the double re-rolls come from the random-hero extra token: not split by round.
- In-game time of the token value calculation: would need a game run.
