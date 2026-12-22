# Research for 0.5.8: why 0.5.7 moved little, the measure, the re-roll rule (2026-12-09, 12:55 to 1:30 am ET)

All numbers come from researcher passes on the repo, the game's files, the saved logs and `build/train/picks.jsonl.gz` (5,981,619 player rows). Scratch scripts are not kept; the worker rebuilds what it needs.

## Why 0.5.7 moved so little

- `scripts/heldout.ts` ranks a hero's items inside a tier by the score of a plain card (nothing owned, no enemies, no build fit), takes the top floor(n/3) items by item count (median group 43 items) and adds up every held-out pick of them. The result is weighted by picks: the top third holds 6.43M (0.5.6) and 7.62M (0.5.7) of 12.84M picks, about 57%.
- Inside one hero-tier group, item win rates spread only 1.7 points (pick-weighted SD, items with 50+ picks). So the pick-weighted top third can only run from 50.07% (random) to 51.63% (ranking by the held-out win rate itself). 0.5.7 at 51.07% is 0.56 under that ceiling.
- 0.5.7 is better per item: top third counted once per item 49.96% (0.5.6) to 50.53% (0.5.7); bottom third 48.27% to 47.32%. The R4 term (median spread 0.50 inside a group) reorders the bottom, which the top-third number does not see.
- Above the hero mean the engine's win term is still lift x 10 x pop, where pop is matches divided by the tier's most-picked item's matches (`vendor/app/src/brawl/engine.ts:207-210`): a +3 point item gets 0.015 at pop 0.05. Raising its weight 3x or 10x with the multiplier kept gives only 51.09 / 51.11.
- Train and held-out lifts correlate at r = 0.79, so item rates are stable; this is not regression to 50%.
- What raises it: one flat term w x (shrunk rate minus hero mean) x 10 above and below the mean with no pop multiplier reaches 51.25 to 51.29 (K from 50 to 2000 barely matters); dropping the popularity row reaches 51.23. Ranking by shrunk win rate alone gives 51.25.

## Measures on the held-out days

957,434 held-out players in 119,690 matches. SE = match-cluster bootstrap. "Win rate" = shrunk train win rate alone (K = 500).

| measure | random | pick count | win rate | 0.5.6 | 0.5.7 | hindsight | SE | SE of 0.5.7 minus 0.5.6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M1 top third minus the rest (points) | 0.08 | 1.91 | 2.73 | 1.99 | 2.42 | 3.17 | 0.029 | 0.019 |
| M3 team with the higher mean rank wins (%) | 50.15 | 57.84 | 63.06 | 60.58 | 61.88 | 66.61 | 0.138 | 0.109 |
| M5 gain per simulated set over the set's average (points) | -0.02 | 1.08 | 1.62 | 0.75 | 1.11 | 2.15 | 0.017 | 0.012 |
| M6 Spearman of score and held-out win rate, mean over hero-tier groups | -0.003 | 0.379 | 0.637 | 0.416 | 0.567 | 1.000 | 0.007 | 0.0055 |

- M1: win rate of held-out picks in the top third of their hero and tier minus the win rate of the other picks.
- M3: per player, the mean over his picks of the score's rank percentile inside hero and tier; per match, the team with the higher mean of its 4 players; share of matches that team won.
- M5: per hero and per round's set, 3 cards drawn by the draw rules below; the card the score ranks first; that item's held-out win rate minus the mean of the 3 cards' held-out win rates (hero-item rows with 50+ held-out picks, else the set is skipped); heroes weighted by matches.
- M6: items with 50+ held-out picks.
- 0.5.7 is ahead of 0.5.6 by 12 to 30 SE on every measure. Shrunk win rate alone beats 0.5.7 on every measure. Pick count alone gets 38% (M6) to 59% (M1) of the way from random to hindsight.
- No mirror heroes: 0 same-hero pairs across teams in 119,690 matches.
- Three blocks by ET calendar day: Fit 2026-11-25 to 12-02 (3,829,500 rows), Choose 12-03 to 12-05 (1,339,511), Final 12-06 to 12-08 (812,608).
- Other advisors: 17Lands reads a card's win rate against the format average with shrinkage; Dota draft models are judged by predicting the match from the draft (https://arxiv.org/pdf/2106.01782).

## How Street Brawl works

- Wiki page `Street-Brawl-Advisor.md` in `/home/jaxon/files/dsbh-wiki`; https://deadlock.wiki/Street_Brawl; `vendor/app/public/data/brawl-config.json`.
- 4v4, best of five rounds. No shop, no souls from kills. Every round every player gets 3 sets of 3 cards, keeps one per set, and has one re-roll (one more in rounds 1 to 3 on a random hero). Counts are the same whatever the score; the only score rule helps the team behind (objective health).
- Set tiers by round: R1 1-2/2-3/3-4, R2 2-3/3-4/3-4, R3 2-3/3-4/4-5, R4 3-4/3-4/4-5, R5 4-5 for all three. A rare card is one tier up; tier 5 is the 17 legendaries.
- All players draft in the same window at round start (median starts 14, 218, 419, 632, 841 s). 32.9% of rows hold a round-5 item; they win 50.2% against 49.9% without. So timing and match length carry no bias.
- Remaining confounds between "took X" and "won": the player's other items, team-mates and enemies, how often X is offered, player skill.

## Draw rules from the game

Source: `scripts/generic_data.vdata_c` and `scripts/heroes.vdata_c` in the game's pak01 (decompiled), checked against 211 logged sets and 44 logged re-rolls.

- `chance_rare` and `chance_enhanced` are weights over how many rare or enhanced cards one team gets in a round (36 cards). The game also has a per-set rare weight `m_flRareWeight` (round 3: 50/50/0, round 4: 40/40/20) that `brawl-config.json` lacks.
- Rare chance per card: rounds 1-2 9.8% in each set; round 3 14.7 / 14.7 / 0%; round 4 11.8 / 11.8 / 5.9%; round 5 5.1% in each set. Logs: 8.7 to 10.1% overall; round 3 set 3 had 0 rare in 54 cards.
- Enhanced chance per card: 6.25% in rounds 1-4, 8.8% in round 5 (logs 6.8%, 43 of 633).
- Flags are per card and independent; a set can hold two rare cards (0/1/2 rare: 158/51/2 sets).
- Per-item weights, the same for every hero: four items at 0.4 (Extra Regen, Restorative Shot, Runed Gauntlets, Shrink Ray), one at 0 (Golden Goose Egg). Counter weights by enemy hero: one item x2.5 or x2.0 against three heroes, one x2.0 against one hero.
- Good and Normal buckets per tier: Good gets 60% of draws at tier 1, 40% at tiers 2-3, 35% at tier 4, 20% at tier 5. An item is Good when the hero's pick rate for it (`m_PopularItems`) is above 15%, 10%, 5%, 5% for tiers 1-4. Tier 5 has no threshold in the file.
- The 3 cards of a set are distinct (0 repeats in 211). Sets of one round can repeat an item (7 of 1881 pairs). Owned items are never offered (0 of 123).
- A re-roll replaces all 3 cards (44 of 44), keeps each slot's rarity (132 of 132) and enhanced state (7 of 7), and leaves out only the 3 replaced cards (a card from an earlier set of the round came back twice).
- One re-roll per round, refilled each round, never carried (`item_draft_rerolls_per_round` [1,1,1,1,1]).
- No evidence for: `BRAWL_WEIGHTS.legendaryS = 4` (`vendor/app/src/brawl/engine.ts:38-42`, a guess from 2026-10-14) and the 4/27 and 3/27 chances in `src/draft/core.ts:177-227`.
- Not in the data: the Good threshold of tier 5; whether a re-roll keeps a slot's bucket; how a team's rare count is split between players.

## Draft 15 of the Solomon log

- Round 5, set 1, one re-roll left. 0.5.7: Prism Blast 3.82, Mercurial Magnum 2.87, Vortex Web 2.64; gain 0.42, hold 0.42 (gain ahead only past two decimals); fresh expected best 4.24; call re-roll.
- Rule: `reroll = gain > 0 && gain > hold` (`src/draft/core.ts:749-769`, `250-279`), no margin.
- The Prism Blast slot is redrawn as a legendary with certainty (true to the game). With the x4 weight on the two S-graded legendaries, 61% of redraws of that slot score above Prism Blast; with even odds 47%; with the game's 0.4 weights about 51%. With the x4 weight gone: gain 0.09, hold 0.32, call take Prism Blast.
- Prism Blast on Solomon: 975 matches, 46.87% (hero mean 53.99%, all heroes 53.36%), shrunk 49.07%; rows: wins below average -0.49, pick rate +0.13, hero fit +0.15, vs enemy +0.05, tier +4.00, unbacked popularity -0.05, build fit +0.03. It scores 9th of 17 legendaries (2.98 to 5.10); the four the user called useless score below it. No rule of the mode makes the rate understate it.
- In all logs 3 re-roll calls sat on a set whose top card was legendary; the player re-rolled two of them.

## Approaches

- A: one shrunk win-rate term per hero and item with a prior pooled across heroes. Needs counts only.
- B: one ridge logistic regression of the player's match result on all his items at once, with a hero term, so an item's value is net of the other items held. Replaces the first idea (items taken by a cutoff time), which rested on a bought-while-ahead bias the mode does not have.
- C: the 0.5.7 rows with weights fitted to match results, plus a shrunk pair term for items already owned.
- Data limits: rows hold hero, win, start time and time-ordered [seconds, item id, upgrade bits]; no offered cards, no rank. The existing build-fit model ships as `data/model.json` (821,589 bytes); `scripts/build.ts:131` caps what a model may add at 1 MB. `scripts/train/train.py` is Python and predates the TypeScript-only rule.
