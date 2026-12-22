# Where the round-win model misjudges cards: Held-out residuals (0.5.17)

Answers: how wrong is a single card's win value, why Toxic Bullets on Kelvin is rated positive, does the model overrate gun items or underrate cooldown items, is the score before the round in the model, what an honest tie and re-roll margin would be, which fit changes the residuals support.

Researcher pass of 2026-12-16, 9:18 to 9:29 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-h/` (`cells.mts`, `tau.mts`, `reg.mts`, `calls.mts`, `out-*.txt`). Uses the stored fit vector `build/train/rounds/ranked.bin` (L2 16, player L2 16, rank 8) through the repo's `readWindows`; "players zeroed" is that vector with player terms set to 0, not the quantized shipped table.

Held-out was read many times in this pass. Any factor taken from these numbers has to be chosen again on Tune.

## Kelvin with Toxic Bullets

| Window | Owners | Owned rounds | Wins | Kelvin without it | Predicted (players / zeroed) |
| --- | --- | --- | --- | --- | --- |
| Fit | 1,023 | 2,666 | 46.77% | 46.73% | 46.72% / 47.19% |
| Tune | 784 | 2,033 | 46.53% | 46.78% | 47.78% / 47.36% |
| Held-out | 840 | 2,119 | 45.78% | 46.48% | 47.21% / 47.23% |

Held-out residual -1.44 points (SE 1.09), -0.074 logit a round, about 1.3 SE.

In the round data Kelvin with Toxic Bullets wins at Kelvin's own rate, which is about 46.7%. The public 44.0% against 51.0% gap (`infernus-kelvin-items-online-0517.md`) compares with a baseline that is not Kelvin's round rate. Not reconciled: `user-calls-evidence-0517.md` reports -2.59 points (SE 0.67) for the same pair on about 5,600 owned rounds, weighted by round; the two passes used different weightings and windows.

## Other cells of the three examples (Held-out, players / zeroed)

Kelvin Rapid Recharge +0.20 / +0.17 points (SE 0.22, 49,460 rounds); Kelvin Superior Cooldown +0.04 / 0.00 (0.26, 35,848); Kelvin Healing Nova -0.76 / -0.79 (0.67, 5,205); Infernus Rapid Recharge -0.33 / -0.24 (0.16, 99,361), overrated by about 2 SE; Infernus Superior Cooldown +0.38 / +0.51 (0.38).

## All hero-item cells

7,509 cells with 30 or more Held-out rounds, players zeroed: 1,719 (22.9%) are off by more than 2 SE against 4.6% by chance; 617 by more than 3 SE.

- Most overrated, 2,000 or more rounds (points): Infernus Divine Barrier -4.90, Solomon Burst Fire -4.51, Rat King Infuser -4.42, Calico Spirit Sap -3.84, Baba Mystic Burst -3.79, Solomon Majestic Leap -3.45, Paige Omnicharge Signet -3.45, Apollo Rapid Rounds -3.26, Paige Capacitor -3.15, Rat King Spirit Sap -3.13, Graves Healing Booster -3.11, Seven Eternal Gift -3.10, Victor Grit -3.10, Graves Frostbite Charm -3.09, Paige Metal Skin -2.90.
- Most underrated: Shiv Majestic Leap +4.72, Wraith Unstoppable +4.71, Holliday Spirit Snatch +4.45, Mo & Krill Rusted Barrel +4.36, Drifter Monster Rounds +4.32, Grey Talon Debuff Reducer +4.31, Violet Vortex Web +4.06, Billy Majestic Leap +4.02, Lady Geist Lucky Shot +3.92, Mirage Diviner's Kevlar +3.91, The Doorman Close Quarters +3.77, Sinclair Kinetic Dash +3.62, Ivy Infuser +3.56, Calico Healing Booster +3.43, Wraith Plated Armor +3.39.
- These are about 0.15 to 0.25 logit a round.

## No class bias

Held-out residual by class, players zeroed: Weapon +0.09 points (+0.005 logit), Vitality -0.03, Spirit -0.04; duel value zero -0.03, non-zero +0.03. The largest is 0.005 logit against the 0.0386 tie. The model does not overrate gun items or underrate ability items as a class.

## Sampling SE of the example cells (Fit, diagonal only)

| Card | Hero-item SE a round | Card score SE over rounds left |
| --- | --- | --- |
| Infernus Rapid Recharge Enhanced, round 3 | 0.0067 | 0.024 |
| Kelvin Rapid Recharge, round 2 | 0.0091 | 0.037 |
| Kelvin Superior Cooldown, round 2 | 0.0106 | 0.043 |
| Kelvin Toxic Bullets, round 4 | 0.0427 | 0.086 |
| Kelvin Healing Nova, round 4 | 0.0281 | 0.057 |

All cells: median 0.028 (10th percentile 0.012, 90th 0.055). Sampling error only.

## Score before the round is already in the model

`x[score + round-1] * lead`, no L2 (`scripts/train/rounds/model.ts`, `roundLogit`). Coefficients: round 2 +0.137, round 3 -0.412, round 4 -0.787. Raw on Fit: the round-1 winner wins round 2 61.9%; at 2-0 the leader wins round 3 only 47.8%; at 2-1 the leader wins round 4 41.5%. Owning an item while ahead does not inflate it here.

## An item counts in every round it is owned

`build.ts` lines 88-93 set from = the round window of the buy and until = the round of the sale; `model.ts` `seatTerms` adds the hero-item, item-round and Enhanced terms for each owned round, with the item-round term indexed by the current round. Scoring a card as the sum over this round and later matches that.

## Reading the slope of 0.026

First to 3 of 5, each round at 50%, a card adding d logits to every round from r to 5: match win chance per logit of summed gain is 0.094 in rounds 1 to 3, 0.125 in round 4, 0.250 in round 5; weighted by offered sets, 0.1215. The report's slope compares players offered a card with those not, so a faithful model shows q times 0.1215, q being the share of offered players who keep it. At q = 1: 0.12 (0.026 is 0.21 of it). At q = 0.35 (`win-yardsticks-0516.md`): 0.043 (0.026 is 0.61 of it). The 0.026 has SE 0.009. Unverified: q for the card the model rates best; not computed.

## Bootstrap cost

24 runs per fit, warm-started, at most 60 iterations each, on 3 workers; they took 89.6 minutes (4:44:05 to 6:13:41 AM ET), about 11.2 minutes per run per worker. No run is stored; only the median spread goes into `tie` (`fit.ts`, `spreadOf`). Unverified: the time of one cold rank-8 fit or one L2 grid value (`fit.log` has no timestamps).

## Answer A: why Toxic Bullets on Kelvin is positive

The +0.086 is Kelvin against the average hero with Toxic Bullets (the item-round term averages +0.246 on these rows). L2 16 pulls the cell by only 1.4 of 2,666 rounds (about 3%). Player effects add about +0.03; the score term takes about 0.04 off; the enemy term averages +0.001. On Held-out the cell is overrated by 0.074 logit (1.3 SE). It is noise on a thin cell plus the general overstatement of free hero-item parts.

## Answer B: model error against the margins

- Hero-item misfit beyond sampling on Held-out, players zeroed: about 0.040 logit a round (cells with 2,000+ rounds; 0.048 with 300+). Tune: 0.037 zeroed, 0.032 with players. Tune and Held-out residuals per cell correlate 0.50 to 0.56, so it is lasting misfit, not noise.
- A card score's honest SE is about k times 0.04 for k rounds left: 0.16 in round 2, 0.08 in round 4 (assuming the same misfit in each round left). For the difference of two cards: k times 0.04 to that times 1.41.
- On 537 logged drafts (396 take, 141 re-roll calls): the gap between the top two cards is under 1 honest difference SE in 35.9% and under 2 in 61.6%. The re-roll decision (325 sets with a re-roll left) is under 1 SE in 45.8% and under 2 in 71.1%.
- Example 7's 0.208 is about 1 honest SE, example 3's 0.129 about 1, example 9's 0.0027 about 0.02.

Researcher's recommendation: margins from k times tau (rounds left times the per-round error) in place of the bootstrap median.

## Answer C: which fit changes the residuals support

- Score state as an input: already in; a score-by-item term has no residual support.
- One L2 per term group: supported. Held-out residuals fall with the free hero-item part (slope -0.21 at 300+ cells, -0.20 at 2,000+): the free part is about 20% too large. The duel part is faithful (slope +0.004 to +0.007) and carries most of the spread across cells (SD 0.13 against 0.07 to 0.08). No-refit version: scale the free part by a factor chosen on Tune and repack the table (minutes; `--bootstrap-only` not checked for this). Proper version: an L2 grid for the hero-item group, about 3 h plus about 90 minutes of bootstrap.
- Dropping the duel value: not supported.
- Counting an item only from the round it is bought: not measured; a model change and a 3 h refit.
- Refitting on Fit plus Tune: would absorb about half the misfit, but leaves no clean tuning window unless cross-fitted.

Researcher's recommendation: shrink the free hero-item part by a factor chosen on Tune, plus margins from k times tau.

## Answer D: practices that apply

Fit on Fit, choose on Tune, read Held-out once; keep a change only at 2 paired SE or more; replay the logged drafts and keep the user's rejected calls as a regression set; posterior means with one penalty per term group; the value of keeping the token and rounds weighted by the chance they are played; report the win metric beside high-elo agreement; the 40,000-byte table cap. No longer applies: "add score-before-round" from `win-bias-and-advisors-online-0517.md`, because the score is already in the model.
