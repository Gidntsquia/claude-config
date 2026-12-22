# Which call fixes the high-elo replay data backs

Answers: Do the replay sets support shrinking pair terms, changing Enhanced or tier terms, a re-roll call on the model's scale, or a wider tie? Y1 by pair scale, kept rates for Enhanced and higher-tier cards, the coin-flip margin, re-roll agreement, effect on the Dec 15 drafts.

Researched 2026-12-15, about 2:45 PM ET, at 828fb96. Scripts and logs were in `/tmp/claude-1000/s/856034938810/scratchpad/call-evidence/` (may be cleared).

## Method

- 68,438 sets with a known kept card: 50,252 Fit, 12,019 frozen Test, 6,167 fresh.
- The shipped table (`build/train/fit-0510.json`) was fitted on all Fit matches, so Fit is in-sample for it. For choosing a setting, a refit on the older 80% of Fit (`fitX(old, {l2: 8, inputs: MOD_INPUTS, pairs: true})`, 571 pair terms, 14 s) was scored on the newest 20% (9,281 sets, 295 matches). Test and fresh numbers use the shipped table and are a check only.

## Pair terms

- The model's top card differs from the rule's in about 32% of sets; there players kept the model's card 61% and the rule's 27%.
- Removing the pair terms changes the top card in 4.9% of holdout sets (6.7% of Test). There players kept the with-pairs card 46.1% and the without-pairs card 43.2% (SE 2.3). In-sample the split is 54.3% against 35.5%: the pairs fit their own data much better than new data.

| Pair scale | Fit holdout (refit) | Frozen Test | Fresh |
| --- | --- | --- | --- |
| x0 | 69.4 | 70.2 | 71.2 |
| x0.25 | 69.5 | 70.5 | 71.4 |
| x0.5 | 69.7 | 70.5 | 71.5 |
| x0.75 | 69.8 | 70.4 | 71.7 |
| x1 | 69.6 | 70.3 | 71.4 |

SE 0.5, 0.4, 0.6. Every difference is within noise.

## Enhanced cards

- Players kept the Enhanced card in 83.6% of sets that had one; the model calls it 87.7%.
- Where the Enhanced card has the lowest non-Enhanced part of the three (450 holdout sets): kept 64.7%, called 65.1%. The model's Y1 there is 70.0%; picking by the non-Enhanced part instead hits 32.2%.

## Tier

In mixed-tier sets where all three utilities are negative (465 holdout sets): players kept the highest-tier card 53.5%; the model already picks it 59.8%. Y1 there is 58.1% against 69.6% overall.

## Close calls

On the holdout the top card's share among the top two is within 2 SE of 50% for every utility margin below 0.30 (49.0, 55.9, 53.1, 53.6 by bin) and 59.2% from 0.3 to 0.5. 15.2% of sets fall below 0.30. The shipped tie rule (`CLOSE_PROB` 0.1 on the probability gap) marks 9.0%.

## Re-rolls

- Sets carry `rer` (`scripts/train/drafts.ts:83`). Players re-rolled 21.4% of sets with a re-roll left.
- Sample of 400 sets (seed 14): agreement with what players did is 68.2% for the rule's re-roll call and 71.0% for the model-scale call (`expected` above `best` from `rerollOnModel`), SE about 2.5. Never re-rolling agrees 78.6%.

## Dec 15 drafts under each change

- D1: rule says take; model scale says re-roll (3.08 against 3.21). The user kept the card.
- D3: Tankbuster stays on top at pair scale x1 and x0.75 (by 0.03 at 0.75); Greater Expansion, the user's pick, is on top at x0.5 and below. Margin at x1 is 0.26, so a 0.30 tie marks it a tie.
- D5: Knockdown is 1.64 only through enemy pairs of +1.94; the model scale says take, the rule said re-roll and the user re-rolled.
- D7: Counterspell is on top at every pair scale. Margin 1.30.
- D11: Vortex Web (Enhanced) is on top at every pair scale. Margin 0.73.

## Ranking

1. Shrink the pair terms: weakly backed, cheap. Expected Y1 gain 0 to 0.3 points.
2. Re-roll call on the model's scale: favourable, not significant; changes D1 and D5 against what the user did.
3. Refit on newer replays with new inputs: cannot be measured from disk; no sets after Dec 10.
4. Enhanced and tier terms: not supported; the data points the other way. D7 and D11 match what players do in aggregate.

Better supported than any of the four: a wider tie.

## The fixes as rules

- Pair terms: multiply every enemy and owned pair value by 0.75, the scale with the highest Fit-holdout Y1 among 0, 0.25, 0.5, 0.75, 1. x0.5 cannot be told apart from it (69.7 against 69.8) and makes D3 the user's pick.
- Re-roll: call re-roll when a re-roll is left and `expected` is above the best model score of the current three.
- Tie: mark a tie when the top two utilities differ by less than 0.30, the largest margin where the top card's share among the top two is within 2 SE of 50% on the Fit holdout. It raises the either-card rate, not Y1.
- vpk room: 37,188 bytes under the cap; none of the three adds a table.

## Published sources on pair shrinkage

- Ragain, Peysakhovich, Ugander (arXiv 1807.09236): empirical-Bayes shrinkage beats maximum likelihood for conditional multinomial logit on comparison data.
- Gramacy, Jensen, Taddy (arXiv 1209.5026): regularised logistic regression for sparse, unbalanced designs treats shrinkage as essential.
- Rendle 2010, factorization machines: low-rank factors let rare pairs borrow strength.
- Conley and Perry (CS229, Dota 2): synergy and counter terms gained about 5 points only on very large match sets.
