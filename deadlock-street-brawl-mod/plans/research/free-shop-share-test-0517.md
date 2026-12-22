# What Eternus players buy in the full shop, tested as a signal for the draft call (0.5.17)

Answers: does the Eternus normal-mode buy share get the user's named calls, how to make it comparable within a tier, how it tracks kept share and round wins, where it is wrong for Street Brawl, its size and how fast it goes stale.

Researcher pass of 2026-12-16, 10:10 to 10:14 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-o/` (`sig.mts`, `m.mts`, `deep.mts`, `r4.mts`, `stale.mts`, `out-light.txt`, `out-r4.txt`, `out-deep2.txt`, `prev/bulk-prev.json`). No round-win check of any rule here was run.

## Definitions

- rel = (m + k H) / (top + k H), k 0.005: m the Eternus-and-up normal-mode matches where the hero bought the item, H the hero's matches, top the hero's most-bought item of the same tier in the deal pool. x = ln(rel).
- Base = V2 c1 of `candidate-calls-compared-0517.md`.
- Sets with a tier spread over one or an unknown id left out (22,697 sets).

## Coverage

44 heroes times 173 pool items = 7,612 pairs; 4,457 have a row, 3,155 have none (share 0). Tier 5: no pair has a row, so rel is 1 for every tier-5 card and the signal is blind there (why: not checked). Median share by tier: t1 3.88%, t2 1.94%, t3 0.62%, t4 0.50%.

## The named cards

- Infernus: Rapid Recharge rel 0.561 (4th of 46), Toxic Bullets 1.000 (1st), Stamina Mastery 0.
- Kelvin: Rapid Recharge 1.000, Superior Cooldown 0.771, Healing Nova 0.047 (14th); Toxic Bullets, Spirit Snatch and Express Shot never bought.
- Solomon: Greater Expansion 0.931, Spirit Burn 0.502 (2nd of 44 in tier 4), Spirit Snatch 0.

## How it tracks the other measures

- Rank correlation over 2,244 plain hero-card pairs with 20 or more Fit offers: with Street Brawl kept share 0.727, with the Tune owner round-win difference 0.548, with the model's round-3 score 0.527 (kept share against owner difference 0.657).
- Tune take agreement, 15,506 sets: base 60.56%; base + lambda x gains +1.64 (lambda 0.025), +2.37 (0.05), +2.77 (0.1, paired SE 0.33), +1.99 (0.2), +0.66 (0.4). Chosen on Tune: k 0.005, lambda 0.1. The raw log share does worse.
- Residual check on Tune (7,466 cells): the win model's residual rises +0.00046 logit a round per unit of x (robust SE 0.00027, 1.7 SE), and not steadily across quintiles. The win model does not measurably underrate what Eternus players buy.

## Cut-offs from Fit sets

- A "never take" floor: as specified the floor is 0 (even cards under rel 0.01 are kept 11.5%). On plain cards only: rel 0.0133. Enhanced cards must be exempt (kept 42.8% even under rel 0.01).
- "Good card" cut: rel 0.171 (maximum Youden J on 33,711 Fit token sets). Sets with no card at or above it are 33.8% of sets, re-rolled 33.4% against 15.0% for the rest.

## The rules

Sample columns: re-roll rate, round 4, re-roll agreement, kind iii, kind iv on the 1,000 sets (players 21.1%, round 4 28.4%). Logs columns: kind iii, kind iv, calls changed from base, calls matching his action of 453.

| Rule | Named calls right (L1 to L4) | Sample | Logs | Tune take agreement |
| --- | --- | --- | --- | --- |
| base | 3 | 20.7 / 14.2 / 74.6 / 11 / 68 | 7 / 14 / 0 / 303 | 60.56 |
| P1 score term, lambda 0.1 | 3 | 24.1 / 21.8 / 74.4 / 2 / 60 | 4 / 15 / 83 / 312 | +2.77 |
| P2 plain floor 0.0133 | 3 | 24.6 / 20.4 / 74.3 / 5 / 68 | 3 / 12 / 33 / 311 | +2.04 |
| P3 forced re-roll with no good card | 4 | 41.0 / 38.4 / 66.3 / 10 / 124 | 7 / 38 / 65 / 291 | = base |
| P5 (Enhanced cards by kept share) | 3 | 23.8 / 22.7 / 74.7 / 1 / 57 | 4 / 12 / 76 / 322 | +4.29 |
| P1+P3b | 4 | 28.7 / 26.5 / 71.8 / 2 / 71 | 4 / 17 / 95 / 311 | +2.77 |
| P5+P3b | 4 | 29.1 / 28.4 / 72.4 / 1 / 70 | 4 / 18 / 92 / 316 | +4.29 |

P3b: when no held card reaches rel 0.171, the re-roll margin is 0 in place of k times 0.037.

P1+P3b on the named sets: L1 Rapid Recharge Enhanced 1.072 against Toxic Bullets Enhanced 0.861; L2 Rapid Recharge 1.184 against Superior Cooldown 1.074; L3 best rel 0.054, margin 0, gain 0.027, re-roll; L4 Spirit Burn 1.591 against Greater Expansion 1.368. L3 passes by 0.027, inside the Monte Carlo noise of 0.006 to 0.014, on one seed (seed sweep not run). L5 not tested.

## Logged sets P1+P3b newly calls re-roll where he took a card

21 sets. The first ten:

1. Victor r2 [Superior Duration, Radiant Regeneration, Blood Tribute], took Radiant Regeneration (two drafts).
2. Shiv r3 [Majestic Leap, Cultist Sacrifice, Greater Expansion], took Greater Expansion.
3. Shiv r2 [Weakening Headshot, Opening Rounds, Slowing Bullets], took Opening Rounds.
4. Shiv r5 [Healing Tempo, Crushing Fists Enhanced, Capacitor], took Crushing Fists Enhanced.
5. Infernus r4 [Burst Fire, Cultist Sacrifice Enhanced, Transcendent Cooldown], took Cultist Sacrifice Enhanced.
6. Infernus r2 [Burst Fire, Radiant Regeneration, Lifestrike], took Burst Fire.
7. Infernus r1 [Fleetfoot, Opening Rounds, Bullet Resist Shredder], took Opening Rounds.
8. Infernus r3 [Warp Stone, Counterspell, Heroic Aura], took Counterspell.
9. Infernus r2 [Bullet Resist Shredder, Kinetic Dash Enhanced, Active Reload], took Kinetic Dash Enhanced.

The rest are under NEWRR in `out-deep2.txt`.

## Where the signal is wrong for Street Brawl

- Kept often, rarely bought in the full shop: Dynamo Boundless Spirit (59% kept, 1.1% bought), Bebop Transcendent Cooldown (58%, 1.9%), Dynamo Mystic Reverb (56%, 1.7%), Paige Mystic Reverb (55%, 0.7%), Mina Ricochet (52%, 1.3%), Shiv Boundless Spirit (52%, 1.7%), Wraith Rapid Recharge (50%, 0.5%), Infernus Siphon Bullets (50%, 0.4%).
- Bought often, rarely kept: Cultist Sacrifice, a normal-mode farming item (Billy 79% bought, 2% kept; Pocket 78%, 9%; Venator 76%, 6%), Drifter Warp Stone (14%, 3%).

## Shipping

- Size: one integer per hero and pool item, 23,414 bytes as dense JSON, a file of its own under `data/` written by a committed fetch script (the mod makes no network call).
- Staleness, Oct 17 to Nov 16 against Nov 16 to Dec 16: rank correlation of rel 0.928; 5.6% of pairs cross the 0.171 cut; 21.4% move more than 2 times. The named cards barely move.

## Answers

- A: P1+P3b gets L1 to L4 with every number chosen on Fit or Tune; L3 only inside noise.
- B: against base it re-rolls 28.7% against 20.7% (round 4 26.5% against 14.2%, players 28.4%), kind iii 2 against 11 on the sample, changes 95 of 453 logged calls.
- C: the score term is the best take signal (3 of 4); a forced re-roll with no good card overshoots (41%); the margin switch gets the fourth call.
- Not verified: L3 under other seeds; round-win effect; why tier 5 has no rows; hero totals of the earlier window.
