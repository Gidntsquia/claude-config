# The three re-roll routes on one table (0.5.17)

Answers: which call rule has the fewest badly wrong calls, which passes the user's named calls most robustly across redeal seeds and a pick-model refit, round-win check of each rule, pick table packed size.

Researcher pass of 2026-12-16, 10:32 to 10:38 AM ET. One script for every rule: `/tmp/claude-1000/s/975846445388/scratchpad/group-q/q.mts` (outputs `out-main.txt`, `out-win.txt`, `out-rf.txt`, `out-refit-eval.txt`).

## The rules

- 2C: the 0.5.16 pick model (`data/fit-table.json`) decides re-roll: re-roll when the expected best pick utility of 600 redealt sets less the best held utility exceeds theta (0.25 with one re-roll left, 0.05 with two). Card taken = highest base win value + 0.2 x ln(pick probability). Base win value = V2 c1 of `candidate-calls-compared-0517.md` (rounds weighted 1 / 1 / 1 / 0.707 / 0.414).
- R3b: `no-good-card-signal-0517.md`. P1+P3b: `free-shop-share-test-0517.md`.
- 2C or R3b: 2C's call, plus a re-roll when no held card has pooled kept share 0.25 and the expected redeal best beats the best held card.

## One table

1,000-set sample (players re-roll 21.1%, round 4 28.4%); 453 logged choices; Tune 15,506 kept sets.

| Rule | Re-roll | Round 4 | Re-roll agr. | Whole action | Sample iii / iv | Logs iii / iv | Changed from 0.5.17 | Matches his action | Tune take agr. (minus 0.5.17, paired SE) |
|---|---|---|---|---|---|---|---|---|---|
| 0.5.17 | 36.4 | 31.8 | 65.7 | 45.4 | 8 / 119 | 7 / 30 | 0 | 288 | 60.76 |
| 0.5.16 | 16.3 | 13.7 | 77.0 | 58.7 | 0 / 21 | 0 / 2 | 193 | 329 | 69.97 (+9.21, 0.41) |
| V2 c1 (base) | 20.7 | 14.2 | 74.6 | 48.7 | 11 / 68 | 7 / 14 | 76 | 303 | 60.56 (-0.20, 0.12) |
| 2C | 16.3 | 13.7 | 77.0 | 55.4 | 2 / 21 | 1 / 2 | 149 | 330 | 68.00 (+7.24, 0.29) |
| R3b | 25.2 | 20.4 | 73.5 | 48.7 | 10 / 74 | 7 / 15 | 72 | 304 | 60.56 (-0.20, 0.12) |
| P1+P3b | 28.7 | 26.5 | 71.8 | 48.8 | 2 / 71 | 4 / 17 | 108 | 311 | 63.33 (+2.57, 0.32) |
| 2C or R3b | 19.5 | 18.0 | 75.8 | 54.8 | 2 / 25 | 1 / 6 | 139 | 328 | 68.00 (+7.24, 0.29) |

## The named calls

- L5 [Extra Spirit, Mystic Expansion, Mystic Burst]: every rule takes Extra Spirit (right: not Mystic Burst); 0.5.16 takes Mystic Burst.
- All five named calls are right on 10 of 10 redeal seeds under 2C, R3b, P1+P3b and the combined rule.
- L3 (Kelvin round 4), smallest margin over 10 seeds: 2C +0.617; R3b +0.026; P1+P3b +0.002. 0.5.17 takes Toxic Bullets on 10 of 10.
- 2C's tightest point is L1's card: 0.882 for Rapid Recharge Enhanced against 0.791 for Toxic Bullets Enhanced.

## Round-win check

912 matches, 10,156 sets. On sets where a rule's call differs from 0.5.17's, round-win share of players who did the rule's action less that of players who did 0.5.17's: 2C -1.7 points (SE 2.0); R3b -1.8 (3.5); P1+P3b -1.4 (2.0); 2C or R3b -1.9 (2.1); 0.5.16 -1.2 (1.5). None reaches 1 SE, and the comparison is confounded (it compares players who chose differently). Every route rests on imitation, not on measured wins.

## 2C against the user's logged choices

Newly re-rolls where he took a card (7, one draft twice):

1. Victor r2 [Mystic Vulnerability, Slowing Hex, Weapon Shielding Enhanced], took Weapon Shielding Enhanced (in two logs).
2. Victor r3 [Suppressor, Heroic Aura, Duration Extender], took Heroic Aura.
3. Infernus r1 [Fleetfoot, Opening Rounds, Bullet Resist Shredder], took Opening Rounds.
4. Infernus r5 [Juggernaut, Indomitable, Crushing Fists], took Juggernaut.
5. Infernus r4 [Superior Duration, Point Blank Enhanced, Rapid Recharge], took Superior Duration.
6. Solomon r3 [Weapon Shielding, Long Range, Bullet Resist Shredder], took Weapon Shielding.

Takes a card where he re-rolled: 47 sets (first ten in `out-main.txt` LIST; for example Victor r2 [Blood Tribute, Warp Stone, Hollow Point] takes Warp Stone, Infernus r4 [Spirit Burn, Crushing Fists, Refresher] takes Spirit Burn).

## Pick model refitted without the faulty replay sets

Scratch refit (`rf.mts`, `fitRecipe` of `scripts/train/fit-tables.ts`, 36,373 of 45,019 sets kept; stopped at exactly 200 iterations, possibly a cap) at `/tmp/claude-1000/s/975846445388/scratchpad/group-q/fit-table-filtered.json`. Under 2C all five named calls still pass (L3 margin +0.739; L5 becomes a re-roll, still right). Sample re-roll 16.3 to 22.0%, round 4 13.7 to 17.5%, kinds 2/21 to 1/29; logs kinds 1/2 to 1/1, matches his action 330 to 319; Tune 68.00 to 68.26%. No all-sets refit was run as a control, so the moves mix the filter with a refit on today's data.

## Size

`data/fit-table.json` `table` is 79,569 bytes as JSON; vpk room 123,632 bytes leaves about 44,063. The filtered refit is 66,829 bytes. Bytes inside the built vpk not measured.

## Answers

- A: counting a clearly wrong card and a re-roll past a good card as the bad calls: sample 2C 23, combined 27, P1+P3b 73, R3b 84, 0.5.17 127; logs 2C 3, combined 7, P1+P3b 21, R3b 22, 0.5.17 37. 2C has the fewest.
- B: 2C's pass is the least sensitive (L3 margin 20 times R3b's, holds over theta -1.60 to 0.867, lambda below 0.30, and the refit).
- C: no practice rules a route out; P1+P3b fails on robustness. Researcher's recommendation: 2C, or the combined rule if round-4 re-rolls matter.
