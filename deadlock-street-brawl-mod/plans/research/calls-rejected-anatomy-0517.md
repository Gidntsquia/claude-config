# Why 0.5.17 made the three calls the user rejected (examples 3, 7, 9)

Answers: why did the win model re-roll past Enhanced Rapid Recharge on Infernus and past Rapid Recharge on Kelvin and take Toxic Bullets on Kelvin, which terms decided, what 0.5.16 called, why the re-roll rate is 37%, which changes to the call fix which example.

Researcher pass of 2026-12-16, 9:11 to 9:16 AM ET. Scratch scripts and outputs: `/tmp/claude-1000/s/975846445388/scratchpad/group-b/` (`a.mts`, `b.mts`, `c.mts`, `out1.txt`, `out2.txt`, `out3.txt`).

## The three sets

Tie margin 0.0386; `rerollMargin` 0.0772 with one re-roll left (`src/draft/core/call.ts:9-10,50`). Win value = On this hero + Rounds left.

| Example | Hero, round, set | Cards (Win value = hero + rounds) | Best now | Expected best after re-roll | Call |
| --- | --- | --- | --- | --- | --- |
| 3 | Infernus, round 3, set 2, 1 re-roll | Rapid Recharge Enhanced 1.507 (0.402 + 1.105); Stamina Mastery 0.623 (0.030 + 0.593); Toxic Bullets Enhanced 1.134 (0.180 + 0.954) | 1.507 | 1.636 (52.7% of deals beat it) | re-roll; the user took Rapid Recharge |
| 7 | Kelvin, round 2, set 2, 1 re-roll, match 154184716 | Express Shot 0.851 (0.320 + 0.531); Superior Cooldown 1.310 (0.304 + 1.006); Rapid Recharge 1.397 (0.504 + 0.893) | 1.397 | 1.605 (77.3%) | re-roll; the replay player kept Superior Cooldown |
| 9 | Kelvin, round 4, set 2, 1 re-roll, match 153752259 | Spirit Snatch 0.217 (0.144 + 0.073); Healing Nova 0.546 (0.248 + 0.298); Toxic Bullets 0.549 (0.172 + 0.377) | 0.549 | 0.582 (64.7%) | take Toxic Bullets, close with Healing Nova; the player kept Healing Nova |

## The deciding gaps

- Example 3: expected best 0.129 above the best card (3.33 tie margins); threshold 0.077.
- Example 7: 0.208 above (5.39 tie margins).
- Example 9: Toxic Bullets 0.0027 above Healing Nova (0.07 tie margins); re-roll gain 0.033 (0.85 tie margins), under the threshold.

## The terms behind them (`data/win-table.json`)

- Hero-item terms per round, duel part included: Infernus Rapid Recharge 0.134; Kelvin Rapid Recharge 0.126, Superior Cooldown 0.076, Toxic Bullets 0.086, Healing Nova 0.124.
- The duel part (1.2429 times the duel value) is 0.000 for all five; non-zero only on Express Shot (0.096 of 0.080) and Spirit Snatch (0.108 of 0.072).
- Item round terms, rounds 1 to 5: Rapid Recharge .410/.332/.296/.198/.080; Superior Cooldown .408/.332/.318/.222/.134; Toxic Bullets .278/.270/.316/.238/.114; Healing Nova .720/.496/.356/.216/.076; Stamina Mastery .318/.286/.294/.198/.104.
- Enhanced terms per round: Rapid Recharge .170, Toxic Bullets .096, Stamina Mastery .112, Superior Cooldown .120, Healing Nova .256.
- Rank-8 enemy terms, summed over rounds left: example 3 Rapid Recharge +0.021, Toxic -0.002; example 7 Rapid Recharge -0.013, Superior Cooldown 0.000; example 9 Toxic Bullets +0.025, Healing Nova +0.006. In example 9 this term alone puts Toxic on top: without it Healing Nova leads, 0.540 against 0.524. The hover box folds the enemy term into `Rounds left` (`win-table.ts:81-99`).

## How many matches stand behind each cell

Partial scan of 145,758 of 374,360 Fit matches (39%): Infernus Rapid Recharge 15,625, Infernus Toxic Bullets 20,128, Infernus Stamina Mastery 2,032; Kelvin Rapid Recharge 8,209, Kelvin Superior Cooldown 7,109, Kelvin Healing Nova 912, Kelvin Toxic Bullets 397. Scaled to all of Fit, Kelvin Toxic Bullets is about 1,000 owners, the thinnest cell behind these calls.

Unverified: per-cell bootstrap SE. The fit keeps only the median over all cells (`scripts/train/rounds/fit.ts:268`, `median(spreadOf(runs))`) and stores no per-cell runs. Each bootstrap is warm-started from the fitted vector and capped at 60 iterations (`fit.ts:24, 138-141`), so 0.0386 is probably an under-estimate; by how much was not measured.

## What 0.5.16 called on the same sets

- Example 3: take Toxic Bullets Enhanced (`report/win-model.md:169`). The build logged at the time (0.5.1) called take Rapid Recharge.
- Example 7: take Rapid Recharge, no re-roll (`data/calls-before.json`, row 33463).
- Example 9: re-roll (row 31725).

## Re-roll rate

- 0.5.17 against players on the 1,000-set loop sample: 37.0% against 20.5%. By round: r1 42.0/18.0 (n 50), r2 38.1/21.3 (310), r3 40.7/18.9 (275), r4 37.2/20.9 (239), r5 23.8/22.2 (126). (`build/loop-score/uncommitted.json`, made 6:20 AM ET)
- Players' own re-roll share by set of the round (`drafts-new.jsonl.gz`): set 1 2.8% (n 1,308), set 2 17.2% (9,671), set 3 27.8% (8,468).
- Unverified: the rate by re-rolls left; the stored rows have no such field. In drafts-new every set with a token has exactly 1 left.

## How `redealt` works, and the winner's curse

- It deals 3 new cards 600 times, keeping each slot's tier and Enhanced state, leaves out held and owned cards, scores with the same `winScore`, and averages the maximum (`call.ts:93-114`). It has no value for keeping the token for set 3.
- Winner's curse is small and favours the cards on screen: adding Gaussian noise of 1 to 3 tie margins raised the expected redeal best by +0.0001 to +0.006 (examples 3, 7) and +0.002 to +0.021 (example 9), while the best on screen rose by up to +0.034 (example 7) and +0.067 (example 9). Within a deal the card spread is SD 0.47 against SE 0.039. Monte Carlo SE of the expected best: 0.006 to 0.014.

## Rounds are summed at full weight

Rounds from the current one to 5 each count 1 (`win-table.ts:94-99`). By rounds played (377,431 matches): 3 rounds 29.3%, 4 rounds 29.3%, 5 rounds 41.4%. So round 4 is played in 70.7% of matches and round 5 in 41.4%.

## Calibration and the slope

- Held-out log-loss 0.60939 against 0.66018 hero-only (paired SE 0.00031). Bin 1 predicts 13.9% and wins 16.7%; bin 10 predicts 86.3% and wins 83.4%; in logits the predictions are about 12% too steep (researcher's arithmetic).
- Slope 0.026 (SE 0.009): across 171 items, one logit of predicted win-value gain went with 2.6 points of match win share among players offered the card (`report/win-model.md:5-6, 25-46`).
- Unverified: what slope a faithful model would show. The researcher's rough arithmetic puts it near 0.1 to 0.25, which would mean predicted gains are 4 to 10 times too large; not checked.

## Cause of each call

- Example 3: the re-roll gain is 0.129. The call has no value for keeping the token for set 3; an estimate of it (0.104) leaves 0.025, under the margin, so the call becomes take Rapid Recharge. Round weighting alone cuts the gain to 0.081. Not the cause: winner's curse, a thin cell, the Enhanced term (it already makes Rapid Recharge the top card).
- Example 7: the gain is 0.208. After the token value (0.096) it is 0.112; with round weighting too, 0.088; still above 0.077 by 0.011. What is left is the model's view that a round-2 Kelvin deal beats 1.40 on average (deal top averages 1.61, SD 0.30). Remaining cause: a margin too small for the real error of the scores.
- Example 9: Toxic Bullets beats Healing Nova by 0.0027 only through the rank-8 enemy term, on the thinnest cell. The re-roll gain is 0.033. Only removing the hero-item free terms (gain 0.088) or the 0.5.16 pick model calls re-roll here. No data-backed fix for the re-roll was found; round weighting alone turns the take into Healing Nova (0.462 against 0.461).

## Candidate changes and what each needs

1. Value of keeping the token for set 3 (0.5.13's `hold` idea). Code only in `call.ts`. On 250 New sets with a token left, re-roll calls fall from 41.6% to 36.0%; players re-roll 19.6%.
2. Rounds weighted by the chance they are played. Code in `win-table.ts`, shares written into the table facts by the fit's packing step; whether `--bootstrap-only` can write them was not checked.
3. A re-roll margin from per-cell SE. Needs `fit.ts` to keep the per-cell spread, then `--bootstrap-only` (run time not measured), likely with more than 60 iterations per bootstrap.
4. Shrinking thin hero-item cells by owner count. Done properly, a refit (about 3 h).
5. A blend with the pick score, or a prior from high-elo kept rates. Needs both tables packed (vpk room not checked) and a weight tuned on Tune.
6. A re-roll rate matched to players (about 20%). A constant tuned to imitation, against the user's aim.

## Each change on the three sets

| Change | Example 3 | Example 7 | Example 9 |
| --- | --- | --- | --- |
| Shipped 0.5.17 | re-roll | re-roll | Toxic Bullets |
| Token value only | take Rapid Recharge (0.025) | re-roll (0.112) | Toxic Bullets (-0.001) |
| Rounds weighted | re-roll (0.081) | re-roll (0.158) | Healing Nova by 0.001 |
| Weighted + token value | take Rapid Recharge (0.021) | re-roll (0.088 against 0.077) | Healing Nova |
| Hero-item free part halved | re-roll (0.188) | re-roll, Superior Cooldown on top (0.298) | Toxic Bullets (0.050) |
| Hero-item free part zeroed | re-roll | re-roll | re-roll (0.088) |
| 0.5.16 | Toxic Bullets Enhanced | take Rapid Recharge | re-roll |

Margin needed to make example 7 a take: above 0.208; above 0.112 with the token value; above 0.088 with token value plus weighting.

Researcher's recommendation: token value plus round weighting now, then a margin from per-cell SE. They come from the game's structure and the stored fit, need no refit, fix example 3, and leave example 7 within 0.011 of a take.

Unverified: the token value is an approximation (it treats set 3 as dealt with set 2's tiers and Enhanced states, within one round). The published rule, "Players can re-roll one set each round" (`infernus-kelvin-items-online-0517.md`), says the token comes back every round.

## Earlier practices

- Still apply: fit on Fit, choose on Tune, read Held-out once; keep a change only at 2 paired SE or more; replay the user's logged drafts; judge re-roll on value, not agreement; the 0.5.13 practices (a value for keeping the token, a hover box that adds up, one unit per label, `SBH draft` fields kept); the 40,000-byte table cap.
- No longer apply: kept-card Y1 as the score of the call; "add to the rule system, never replace it"; the pair-scale and the 0.30 tie; `hold` itself, which 0.5.17 dropped.
