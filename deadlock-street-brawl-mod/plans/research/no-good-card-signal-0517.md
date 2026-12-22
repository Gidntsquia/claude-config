# A measurable "no good card here" signal and the re-roll rules built on it (0.5.17)

Answers: how to tell from measured data that none of three draft cards is good for a hero, which rule re-rolls the Kelvin round-4 set (example 9) while keeping the other named calls, what strong players do on sets with no good card and what the re-roll gets them, what the rule costs elsewhere, what it needs in the mod.

Researcher pass of 2026-12-16, 10:00 to 10:11 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-n/` (`n1b.mts` with `out-n1b.txt` the final run, `n2.mts` with `out-n2.txt`).

## Setup

- Data: 80,898 high-elo replay sets that pass the tier check with no zero slot (43,810 Fit).
- PKS (pooled kept share) = (kept + 10 times prior) / (offered + 10) for item i on hero h. The prior is the kept share of the hero's 6 most similar heroes, weighted by similarity, smoothed toward the item's share across all heroes with strength 20. Similarity is the Pearson correlation of kept-share log-odds over items both heroes were offered 15 or more times. Fit only, leaving the set's own offer out. Plain and Enhanced offers pooled.
- Cut-offs chosen on 1,500 Fit token sets outside the 1,000-set sample, never on the named sets.
- Base = V2 c1 of `candidate-calls-compared-0517.md` (rebuild matches: 20.7% re-roll, 14.2% in round 4).

## Repo facts

- `ruleCall`'s `take` and `tie` are 1-based plate slot numbers; `take` 0 means no sure best card (`src/draft/core/rule.ts:155-180`).
- `matches.jsonl.gz` has no rank or badge field; high elo is only reachable by joining to `build/train/qual-meta.jsonl.gz` (2,293 of 79,739 Kelvin player-matches).

## Where example 9's cards stand among Kelvin's round-4 set-2 deals

Shipped win value (2 rounds left) and percentile among dealt cards: Spirit Snatch 0.217, 21st; Healing Nova 0.546, 64th; Toxic Bullets 0.549, 66th. The set's best is at the 25.9th percentile of best-of-a-dealt-set (median 0.646): a below-median set by 0.097. Against redeals that keep the slots' tiers, the 35.3rd percentile (expected 0.488 against best 0.462, weighted units).

## Owners' round wins on Kelvin, without the model

Round-matched owner difference, points, clustered SE, all players: Toxic Bullets -3.02 (0.62); Spirit Snatch -3.07 (0.73); Healing Nova +1.25 (0.41); Rapid Recharge +0.86 (0.21); Superior Cooldown -0.06 (0.20); Spirit Burn +1.46; Escalating Exposure +4.22; Juggernaut +2.82; Healing Tempo +0.87; Boundless Spirit +1.13. High-elo only: too thin (Toxic Bullets -3.25, SE 4.73, 119 rounds; Healing Nova +0.91, SE 2.43).

Toxic Bullets and Spirit Snatch are clearly poor on Kelvin by round wins. Healing Nova is not: about as good as Rapid Recharge.

## Kept share on Kelvin, raw and pooled

High-elo kept counts, all windows: Spirit Snatch 2 of 20, Healing Nova 5 of 17, Toxic Bullets 1 of 29. Commonly kept: Rapid Recharge 35 of 67, Superior Cooldown 37 of 59, Greater Expansion 44 of 65, Escalating Exposure 23 of 31, Spirit Burn 25 of 44.

PKS (Spirit Snatch / Healing Nova / Toxic Bullets): 0.139 / 0.231 / 0.093. For comparison Rapid Recharge 0.734, Superior Cooldown 0.554. Kelvin's neighbours: Pocket, Paige, Dynamo, Sinclair, Viscous, Solomon.

Pooling check (built on even Fit matches, tested on odd, log-loss in cells under 20 offers): item only 0.5106; shrink to the item's share 0.4916; kept-share neighbours 0.4903 (best at every prior strength); neighbours by the app engine's kit value 0.4916. The kit vectors correlate 0.99 to 1.00 between heroes and do not tell heroes apart.

## The older rule call on the named sets

Example 9: takes Healing Nova (2.13) over Spirit Snatch (1.14) and Toxic Bullets (0.51); the deciding term is winLift, the API's Street Brawl win rate for the item on the hero; the kit term is nearly flat (0.11 to 0.17). Example 3: Rapid Recharge Enhanced. Example 7: Superior Cooldown.

## What strong players do with no good card

Rounds 3 to 5, re-roll left: all three cards under PKS 0.35, players re-roll 35.1% of 11,587 sets; one card at 0.35 or more, 15.4% of 27,840. Round 4 set 2: 29.9% against 10.9%. Round 4 set 3: 46.2% against 23.5%.

What the re-roll got them (round 4 set 2, all under 0.35, 655 sets): best PKS from 0.229 to 0.411; best win value from 0.564 to 0.701, a gain of 0.137, above the usual token value of about 0.08. With a good card on the table: PKS 0.459 to 0.396, win value unchanged.

## Candidate rules on example 9

Numbers there: weighted best 0.462, expected redeal 0.488, token value 0.069, margin 0.074; best PKS 0.231.

- R1, re-roll if the base does or max PKS(held) < F: re-rolls example 9 only at F 0.24 or more; Fit agreement flat from 0.20 to 0.26.
- R2, percentile of max PKS among redealt-best PKS < Q: never re-rolls it at Q 0.3 or below.
- R3a, drop the token value when no held card reaches PKS G: never re-rolls it (gain 0.026 under the margin).
- R3b, when max PKS(held) < G, re-roll if and only if the expected redeal best beats the best held card (no token value, no margin); otherwise the base. Re-rolls example 9 at G 0.24 or more (0.488 > 0.462). Fit whole-action agreement against base: G 0.22 +0.53 (SE 0.40), 0.24 +0.47, 0.25 +0.53 (0.46), 0.26 +0.40, 0.28 -0.07.
- R4, score less a penalty for cards under a PKS floor, held and redealt alike: never re-rolls it; takes Healing Nova. Best Fit agreement of the study, +2.8 points at penalty 0.5, floor 0.2.
- R5, hero-fit terms of the old rule: re-rolls it by a thin edge; Fit agreement below base; its flips go against kept shares.

On every rule example 3 stays Rapid Recharge Enhanced (PKS 0.548), example 7 stays Rapid Recharge (0.734), the Solomon set stays Spirit Burn.

## Cost elsewhere

Re-roll rate on the sample / round 4 / re-roll agreement / kinds iii, iv on the sample / kinds iii, iv on the 453 logged choices / logged takes turned into re-rolls. Players: 21.1%, 28.4%.

| Rule | Rate | Round 4 | Agreement | Sample iii, iv | Logs iii, iv | Flips |
| --- | --- | --- | --- | --- | --- | --- |
| Base V2 c1 | 20.7% | 14.2% | 74.6% | 11, 68 | 7, 15 | |
| R3b G 0.25 | 25.2% | 20.4% | 73.5% | 10, 74 | 7, 16 | 4 |
| R3b G 0.24 | 25.0% | 19.9% | 73.7% | 10, 73 | 7, 16 | 3 |
| R1 F 0.24 | 26.7% | 22.3% | 72.8% | 10, 74 | 7, 16 | 4 |
| R1 F 0.30 | 32.1% | 30.3% | 71.2% | 10, 77 | 7, 20 | 17 |
| R5 Q 0.05 | 22.1% | 14.2% | 74.4% | 11, 70 | 7, 18 | 5 |

Logged takes R3b G 0.25 turns into re-rolls:
- Shiv round 3, set 2 [Majestic Leap, Cultist Sacrifice, Greater Expansion]: he took Greater Expansion.
- Shiv round 5, set 2 [Healing Tempo, Crushing Fists Enhanced, Capacitor]: he took Crushing Fists Enhanced.
- Infernus round 3, set 2 [Warp Stone, Counterspell, Heroic Aura]: he took Counterspell.
- Infernus round 2, set 3 [Escalating Resilience, Ballistic Enchantment, Knockdown]: he took Escalating Resilience.

## What it needs in the mod

A pooled kept-share table, 44 heroes by 172 items, dense whole-percent integers: 23,904 bytes, a separate data file (the win table keeps its 40,000-byte cap; vpk room 123,632 bytes). A script in `scripts/train/` builds it from Fit replay sets (high-elo rows, tier-check filter, kept-share neighbours, prior 10). In `call.ts` R3b only skips the token value and the margin when max PKS < the cut-off.

## Answer A: the quantity

max over held cards of PKS(hero, card). It beats item-only and global shrinkage on held-out thin cells, players act on it at 2 to 3 times the base re-roll rate, and re-rolling such sets paid +0.137 in win value in round 4 set 2.

## Answer B: the rule

R3b with G 0.25. Caveat: Fit is flat for G from 0.22 to 0.26 (all within 1 SE), and example 9's best PKS of 0.231 lies between 0.22, which does not re-roll it, and 0.24, which does. The cut-off is allowed by Fit, not forced by it. Its Fit gain (+0.53, SE 0.46) is under 2 SE.

## Answer C: the token value on this set

Not wrong by itself: even a token value of 0 leaves the gain (0.026) under the margin (0.074). Players do re-roll round 4 set 2 more than the model: 24.3% against the base's 8.1%. Dropping the token value and the margin everywhere gives 52.3% there, so they are dropped only on no-good-card sets.

## Not verified

- Whether R3b's extra re-rolls win more rounds: no win-side join run.
- Fit-subsample and logged-draft numbers use 60-draw token values (extra Monte Carlo noise).
- PKS for Enhanced cards apart from plain: not tested.
