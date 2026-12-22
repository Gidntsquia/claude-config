# Score display after 0.5.10: negative plate scores and the weight of the fitted part

Answers: Why are 0.5.10 plate scores negative? What does the plate show, which hover rows sum to it, what reads the score, options for a non-negative score and a balanced breakdown.

Researched 2026-12-11, about 10:31 PM ET, before round 1 (tier repo and external).

## What the plate shows under rules 10

- The plate's `Score:` is the fitted utility alone, rounded to 2 decimals: `Math.round(u[i]*100)/100` in `rankCall` (src/draft/core.ts:876); u from `scoreSet` and `utility` (:833-846).
- u = heroCard[hero|key] + card[key] + pair[e<enemy>|key] + pair[o<owned>|key] + sum over j of w[j]*(x[j]-mean[j])/sd[j]; x from `cardsOf10` (:819-831). The 0.5.8 score is not added.
- main.ts shows it with `scoreText(p.score)` (src/draft/main.ts:856, :827; first hover line :881).

## Hover rows under rules 10

In order (core.ts:877; main.ts:881):

1. `<name>  Score: x.xx`
2. `Kept by high-elo players: N%` (round(p*100) of the softmax)
3. `0.5.8 score: x.xx, from the rows below`
4. 0.5.8's rows, which sum to the 0.5.8 score and not to the plate score: `Win rate` or `Wins above/below <Hero> average`, `<n> matches on <Hero>`, `Pick rate`, `Hero fit`, `Vs enemy team`, `With your items`, `Item tier`, `Active items`, `Upgrade`, `Enhanced`, `Duplicate` (vendor/app/src/brawl/breakdown.ts:12-23), `Popularity not backed by wins or kit`, `Win lift with your items` (core.ts:359,363), `Bonus ...`, `Uses up ...` (core.ts:728-739), `Build fit` (core.ts:1153, the old GRU model row), `Enhanced beats <card>` (core.ts:1203).
5. Notes: `Close call with <card>`, `Better card on a re-roll: N%`, `With <item> x.xx`.

- The `Enhanced +n` plate cell is `enhancedText(p.enhancedBonus)` (core.ts:650; main.ts:828,857): 0.5.8 points, a different scale from the plate.
- Nothing is labelled "fit" except `Build fit`. "The scores from fit" is most likely the plate `Score:` (the utility) beside 0.5.8-scale cells and rows that do not add up to it. To confirm with the user.
- plans/WORKER_NOTES.md:643-645: from 0.5.9 the rows "no longer sum to the plate number"; not seen in game before release.

## Why scores are negative

- Every term of u can be negative and nothing shifts it before display; the only step after the sum is rounding (core.ts:876).
- heroCard: min -0.884, median 0.006, max 1.037. card: min -1.204, median 0.000, max 1.187. Pair terms are signed.
- Each context term is centred on the Fit-set mean, so a card below average on a row gets a negative term. A plain card's enhanced term is (0-0.023)/0.097*0.5394 = -0.13.

## What reads the plate score

- Tier letter: from the tier list (core.ts:1032). Not the score.
- Close call: under rules 10 `rankCall` ties on `p[first]-p[second] <= CLOSE_PROB` (0.1; core.ts:769, :867). A constant added to u leaves p unchanged; a rescale of u before the softmax changes p; a transform of the shown number after p changes nothing.
- Re-roll call: from `c058.reroll` (core.ts:866, :884), on 0.5.8 scores.
- Logs: `SBH draft` logs `scores: p.score` (main.ts:1871) and the row strings (`draftLog`, core.ts:1541). scripts/report.ts:108, :360 (`sameScores`) and :224-255 compare them with recomputed scores; `appEngine` runs the current rules for every version with minor >= 10 (report.ts:97-99). An ungated display change makes existing 0.5.10 logs read not-same: gate it as rules 11 or by version.
- Yardstick: `sameCall` (scripts/train/yardstick.ts:392-393) needs equal take, reroll, tie and every `plate.score`. Both sides go through `rankCall` (:400, :491-494), so a transform inside `rankCall` keeps them equal; one in `callFitted` after `rankCall` counts as mismatches; one only in main.ts is not seen.
- Tests asserting exact plate scores: src/draft/__tests__/v0510.test.ts:24-27, :32-35, :44-47; v059.test.ts:71, 106, 122 and :81-82 (row strings); scripts/__tests__/fit059.test.ts:277.

## The fitted table

- data/fit-0510.json: 87,029 bytes; l2 8; 1,476 matches, 50,252 sets; 343 card entries, 11,089 heroCard entries over 44 heroes, 500 enemy and 504 owned pair entries; 50 context inputs.
- Input order (core.ts:576-592, :775-778): 0-14 ROW_KEYS (winLift, pop, kit, counter, synergy, tier, active, upgrade, enhanced, dup, unbacked, pair, bonus, fit, beats); 15-34 tier by round; 35-46 tier by re-rolls; 47 owned in category; 48 tier above the best other card; 49 0.5.8 score above the best other card.
- Weights as w / mean / sd: winLift .3892 / -.215 / .662; pop .5825 / .108 / .055; kit .0657 / .167 / .090; counter .0781 / -.002 / .019; synergy -.002 / .023 / .066; tier .0586 / 2.297 / .722; active .0319 / -.001 / .022; upgrade .0116 / 0 / .004; enhanced .5394 / .023 / .097; unbacked -.0091; dup, pair, bonus 0; fit .0982 / .086 / .068; beats .0245 / .019 / .175; owned in category .1256 / 2.442 / 1.842; tier above .5972 / -.16 / .647; score above .0492 / -.492 / 1.233.
- In utility: an enhanced card at 0.6 enhanced points is worth about +3.2; one tier step above the best other card about 0.92. The model does weigh enhanced and tier heavily; no hover row shows it.
- vpk 7,526,531 bytes, cap 7,557,186, 30,655 left.

## Unverified

- A real rules-10 set with a negative plate from a log: `npx tsx --tsconfig ./tsconfig.json <scratch>/neg.mts` on logs/console-2026-12-09-1357.log parsed 0 usable sets in 3 calls. `appEngine` in scripts/report.ts:86 with version "0.5.10" is the starting point.

## Options for a non-negative score that keeps the marked card (code view)

Mark, re-roll and tie depend only on u's order and p (core.ts:864-867), so a change applied after p keeps every call.

1. The kept chance p as a percent: already computed, 0-100, sums to 100 in a set, same unit as the tie rule. Whole percents can show equal numbers on unequal cards.
2. Per-set shift (u minus the set's lowest): the lowest card always shows 0, which reads as bad.
3. A global constant, or dropping the `-mean[j]` centring: one constant per model, order and p unchanged; a plain card's enhanced term becomes 0 and an enhanced one about +3.3; intercepts still go negative.
4. A 0-10 or 0-100 min-max rescale: same drawback as 2, and the unit means nothing.
5. Show the 0.5.8 score while ordering by the logit: rows add up, but the marked card often lacks the highest number.
6. Break u into rows, one per linear term (card and hero strength, enemy and owned pairs, each 0.5.8 row times w/sd): sums to the plate exactly and shows what enhanced and tier weigh; up to the hover box's 15 lines (main.ts:704).

Researcher's pick from the code: 1 for the plate, 6 for the rows.

## Standing display practices in this repo

- The plate score is the sum of its rows: `breakdownRows` pushes the rounding gap onto the largest row (vendor/app/src/brawl/breakdown.ts:43-47); core.ts:1138.
- Rows round to cents, rows at 0 are dropped (core.ts:1125); signs via `formatSigned`, 2 decimals (breakdown.ts:54-55).
- The hover box holds 15 lines (main.ts:704; WORKER_NOTES.md:174); close-call and re-roll notes go first.
- User texts: no `!`, em dashes, arrows or middle dots; every SBH log line stays (AGENTS.md).

## Measured: how often plates are negative

Replay of the frozen Test sets (12,038 sets, 35,157 cards) and fresh sets (6,181 sets, 18,025 cards) from build/train/trees-in.json with the logit of build/train/fit-0510.json; reproduces Y1 70.34 and 71.43 exactly. Scripts a.mts, b.mts, c.mts in the session scratchpad; 10:31 PM ET.

- Plate score, frozen: min -5.39, 5th -2.68, 25th -1.49, median -0.43, 75th 0.66, 95th 2.49, max 12.01. Fresh: the same within 0.1 except max 9.29.
- 59.9% of cards are negative (fresh 59.4%). In 21.7% of sets the card to take is negative, which is every set where all three are (fresh 20.7%).

| Shown as | negative, frozen | fresh | 5th / 50th / 95th |
|---|---|---|---|
| as now | 59.9% | 59.4% | -2.68 / -0.43 / 2.49 |
| minus the hero's same-tier median intercept | 59.9% | 59.4% | -2.68 / -0.43 / 2.49 |
| minus the hero's all-tier median intercept | 60.0% | 59.6% | |
| minus the set's mean | 51.9% | 51.8% | -1.95 / -0.06 / 2.14 |
| minus the set's lowest card | 0% | 0% | 0.00 / 0.73 / 4.04 |

A per-hero baseline moves nothing: the negatives come from the context inputs, centred on the mean of all cards, not from the intercepts.

## Measured: size of each part of the score

Utility, frozen cards: sd over all cards, then sd within a set (card minus its set's mean, all the softmax uses).

| Part | sd | within a set |
|---|---|---|
| heroCard + card intercepts | 0.40 | 0.32 |
| pair terms | 0.27 | 0.21 |
| intercepts and pairs together | 0.48 | |
| tier inputs (tier row, tier by round, tier by re-rolls, tier above) | 0.77 | 0.48 |
| enhanced inputs (enhanced row, beats) | 0.55 | 0.44 |
| other rows (popularity, win lift, Build fit, counter, kit, owned in category) | 0.94 | 0.78 |
| whole score | 1.57 | 1.26 |

- Largest single inputs within a set: tier above the best other card 0.55, popularity 0.47, enhanced 0.44, tier by round 0.34, win lift 0.31, tier by re-rolls 0.29, Build fit 0.10.
- The fitted hero-card and pair terms move a card about as much as its tier inputs and its enhanced inputs, and less than the other rows. They do not outweigh tier and enhanced inside the model; the plate shows the utility while the hover lists 0.5.8's rows in 0.5.8 points, which do not add up to it.
- One tier step: 0.08 from the tier row, 0.92 when it puts the card above the best other card, plus a tier-by-round term that can go either way (round 5, tier 4 against tier 3: -1.88). 0.5.8 gives 1.00 per tier (vendor/app/src/brawl/engine.ts:28).
- Tier by round, tiers 1 to 4: round 1 1.59 / -0.34 / -0.01 / 0.27; round 2 1.74 / 0.59 / -0.17 / 0.10; round 3 1.56 / 1.08 / -0.12 / -0.47; round 4 1.02 / 1.43 / -0.57 / -0.75; round 5 1.61 / 1.69 / 1.35 / -0.53. Tier by re-rolls: 0 left 0.94 / 0.73 / -0.64 / -0.83; 1 left 1.71 / 0.84 / -0.08 / -0.43.
- An enhanced copy: about 5.57 x (0.35 - 0.023) = 1.8 utility from the enhanced row plus a mean intercept of +0.44 for `id:1` over `id:0`, about 2.3 in all. 0.5.8 gives it 0.35 points (engine.ts:36-37, 320).
- Utility per 0.5.8 point: popularity 10.6, enhanced 5.57, counter 4.09, upgrade 2.70, active 1.46, Build fit 1.44, kit 0.73, win lift 0.59, unbacked -0.39.

## Measured: cards that are bad on a hero

- Of 15,092 hero-cards in the table, 188 have heroCard + card more than 1 utility below the hero's median card (196 against the same-tier median); none more than 2.
- By 0.5.8's win rows (500-match shrink): of 7,509 hero-items, 2,177 are more than 2 win-rate points below the hero's average item and 674 more than 4.
- The 10 lowest by the fit: Paradox Cultist Sacrifice -1.54, Kelvin Torment Pulse -1.48, then Cultist Sacrifice on Venator, Dynamo, Paige, Billy, Ivy, Lash, Lady Geist, Sinclair (-1.47 to -1.36). Most win above the hero's average: one item high-elo players rarely draft, not items that lose on the hero.

## Measured: what the intercepts carry

Y1 with intercepts and pair terms scaled by s, context weights unchanged, no refit (paired SE by match clusters):

| s | frozen Y1 (gap to 1.0) | fresh Y1 (gap) |
|---|---|---|
| 1.0 | 70.34 | 71.43 |
| 0.75 | 70.33 (-0.01 ± 0.15) | 71.44 (+0.02 ± 0.20) |
| 0.5 | 70.22 (-0.12 ± 0.21) | 70.85 (-0.58 ± 0.29) |
| 0.25 | 69.60 (-0.74 ± 0.25) | 69.75 (-1.68 ± 0.38) |
| 0 | 68.75 (-1.59 ± 0.30) | 69.02 (-2.41 ± 0.44) |

- 0.75 costs nothing; at 0.5 the logit no longer clears 2 paired SE over 0.5.9 on fresh sets; at 0 it is below 0.5.9 (69.59 / 70.60).
- Yardstick: 0.5.8 58.76 ± 0.42 frozen, 59.49 ± 0.73 fresh; 0.5.9 69.59 / 70.60; logit 70.34 / 71.43; logit over 0.5.9 0.75 ± 0.23 and 0.83 ± 0.40.

## Refit cost

- Unverified: time of one logit fit. No 0.5.10 timing is logged (`grep -n -i "logit fit|took|iterations" plans/WORKER_NOTES.md`: no hit); 0.5.9's took 24 s on 25,613 sets, so about 70 to 100 s on 50,252 sets is an estimate.
- `fitX(sets, { l2, inputs: MOD_INPUTS, pairs: true })` is exported (scripts/train/fit0510.ts:114). One penalty covers intercepts, pairs and w alike (:153-157); a separate penalty or an offset needs a change to `fitX`.

## Earlier practices that apply

- Judge a change by Y1 on the frozen Test sets and the fresh sets, ties at 2 decimals as hits; ship when over 2 paired SE above the scorer it replaces on both (plans/research/next-0510.md, yardstick).
- L2 is picked on the newest 20% of Fit only.
- 0.5.8's rows carry real signal: the context alone gives 68.75 (above), and a fitted model on top of the rows beat either alone (plans/research/yardstick-why.md).

## Outside sources: what a shift or rescale changes

- In a logit only differences in utility matter: the same constant added to every option in a set changes neither the choice nor the probabilities, and a common positive multiplier does not change the choice (Train, Discrete Choice Methods with Simulation, 2nd ed., sec. 2.5.1 and 2.5.2, http://eml.berkeley.edu/books/choice2nd/Ch02_p9-33.pdf; read 10:28 PM ET).
- A shift that differs between the cards of one set (per tier, per card) changes the order unless it touches only the shown number.
- Conjoint practice (Sawtooth, https://sawtoothsoftware.com/help/lighthouse-studio/manual/interpreting-conjoint-analysis-data.html): raw part-worths are interval data with an arbitrary additive constant; a negative part-worth "does not mean that this level was unattractive"; shares of preference (logit probabilities) are ratio data. Zero-centred diffs and a 0-100 probability scale are reporting conventions (from search summaries, pages not opened).
- SHAP for a linear model: contribution of input j = w_j*x_j - w_j*E[x_j]; contributions sum exactly to the prediction minus the average prediction, can be negative, and change with the reference chosen (https://christophm.github.io/interpretable-ml-book/shapley.html).

## Outside sources: intercepts against fixed features

- An intercept per card absorbs any feature constant for that card (enhanced flag, base tier, average win rate); the two are not separately identified, and here the single L2 value (scripts/train/fit0510.ts:155-156, one penalty for all parameters) alone decides the split. Ridge spreads weight across collinear columns.
- The two-step fix (regress the intercepts on the constant features; Plümper and Troeger's FEVD) reproduces the same fit; Greene (Political Analysis 2011) says the coefficients on the constant variables "remain unidentified" (https://pages.stern.nyu.edu/~wgreene/Econometrics/FixedEffectsVectorDecomposition-Comment.pdf). So such a split is a display convention.

## Options for a non-negative score (outside view)

- One shift per draft: no pick changes (Train 2.5.1).
- Anchor at a reference option (the Sawtooth convention; 0 = as good as the reference): with the hero's median item at the anchor, negative means worse than this hero's typical item.
- Pick probability over the three cards: always 0-100, but relative to the other two cards only; cannot say "bad item" and moves when the other cards change.
- 0-10 or 0-100 min-max rescale: interval-scaled, "twice as good" is false; unstable when the range comes from each draft.
- Floor at 0: hides the order among bad cards and breaks the rows' sum.

Researcher's pick: score = base + k*(u - u of the hero's reference item), the base a fixed positive number on the old 0.5.8 scale, with the pick percent as a second number.

## Options for rebalancing the fitted part against the readable rows

1. Breakdown only: regress card intercepts on the card's fixed features (tier, enhanced, average win rate), move the fitted part into those rows, keep the residual as a "this hero and card" row. Same utilities, exact sum, no accuracy change. A display convention (Greene), to be labelled as one. Inside the model the principled version is a group-level predictor for the intercepts (Gelman and Hill ch. 12), which pools thin cards toward the feature-based mean.
2. Refit with 0.5.8's score as an offset or prior mean (MAP adaptation, Chelba and Acero 2004, https://aclanthology.org/W04-3237/; glmnet `offset`): intercepts become deviations shrunk toward 0. Accuracy usually close to the free fit at this data size; deviations stay large where 0.5.8's rows are off.
3. A larger penalty on the intercepts than on the weights (glmnet `penalty.factor`): pushes effect into the features; tunable on held-out Y1; loses Y1 where intercepts carried real signal.
4. Sign limits so tier and enhanced never subtract (glmnet `lower.limits`): cheap; does not stop a collinear intercept from taking the effect.
5. Blend of the fitted and 0.5.8 scores: changes the picks; accuracy falls toward 58.8% roughly with the blend weight.

Researcher's pick: 3 with 2, shipped only if Y1 stays within about 1 paired SE of 70.3; else 1 as a labelled display split.

## What research says about breakdowns people trust

- Kulesza et al. (VL/HCC 2013, https://openaccess.city.ac.uk/id/eprint/6344/3/VLHCC2013.pdf): completeness mattered more than soundness; sound but incomplete explanations were liked least. Rows should sum exactly, with no hidden remainder.
- Poursabzi-Sangdeh et al. (CHI 2021, https://arxiv.org/abs/1802.07810): few clear features let people simulate the model; more detail made large mistakes harder to catch.
- Bansal et al. (AAAI 2019, https://ojs.aaai.org/index.php/AAAI/article/view/4087): a more accurate update that conflicts with what users learned can lower performance; keep the scale and row names stable between versions.
- Jacovi and Goldberg (ACL 2020, https://aclanthology.org/2020.acl-main.386): "a plausible but unfaithful interpretation may be the worst-case scenario". Lakkaraju and Bastani (AIES 2020, https://arxiv.org/pdf/1911.06473): chosen-feature explanations raised trust while hiding the real drivers.

Researcher's pick: plate = the model's utility after the anchor and scale; at most 5 to 6 named rows that sum to it exactly; the hero-card remainder shown as its own row however large, named in game terms.
