# Ability order, 0.5.13

Answers: How does the mod pick the suggested ability point order, why does Solomon's differ from the order the user plays, which high-elo Street Brawl ability orders are most common, ways to suggest a better order.

Researcher run 2026-12-12 11:30 to 11:38 AM ET, tier repo plus external, two open questions. Slots on Solomon: 1 Setup Bishop, 2 Kingside Knight, 3 Rook Battery, 4 Develop Queen (ult). `2.1` means slot 2, tier 1.

## How the order is found today

- In the mod the marks come from the build-fit model, not the app's order. `pipPlan` (src/draft/core.ts:1735-1764) spends the points the round has handed out; each step buys the open pill `pointRate` rates highest (src/draft/main.ts:1207-1222) from the GRU's next-pick chance in `data/model.json` (src/draft/model.ts). Ties fall back to `stats[hero].pills`, the round each pill is bought in the app's order (`pillRoundsOf`, scripts/slim.ts:148). Every Solomon `SBH pips` line has `"order":"model"`; all 44 heroes have `abilities: true`, so the pills order is only a tie-break.
- The app's order: `brawlAbilityOrder` (vendor/app/src/brawl/abilities.ts:37-82) chooses one step at a time among sequences that start with the steps chosen so far, by shrunk win rate × ln(matches), K = max(50, 5% of the largest row) toward the hero's mean, at least 100 matches per step (`MIN_ORDER_MATCHES`).
- The app's data: `/home/jaxon/files/deadlock-street-brawl-helper/scripts/fetch-data.mjs:205-208` calls `GET /v1/analytics/ability-order-stats?hero_id=<id>&game_mode=street_brawl&min_unix_timestamp=…&max_unix_timestamp=…&min_matches=5`, keeps the 200 most-played rows, all ranks (the API answers 400 "Cannot filter by average badge for street brawl"). Stored as `ability_order_stats` in `vendor/app/public/data/analytics/brawl/<hero>.json`; window 2026-11-25 7:00 PM ET to 2026-12-05 about 7:00 PM ET.
- The model: scripts/train/train.py:2-3, the newest 20,000 winning player-matches per hero from `build/train/picks.jsonl.gz`, all ranks, last 3 days held out.
- On screen: the game's own pills (`slot_signature_1-4` > `AbilityUpgradePips` > `AbilityUnlock1-3`) are marked in the ability-point colour with a glow (main.ts:1117-1131); no text. Every point the round's budget can buy is marked. Marks appear two ticks after a draft's plates (main.ts:1388) and are redone after each purchase (main.ts:1226-1253, 1373-1374, 1889-1900). Each point bought is logged as `SBH ability {ability, level, marked}` (main.ts:1242).

## Solomon's suggested order today

- App's pills order: Bishop1 Bishop2 Knight1 Rook1 Queen1 | Bishop3 Knight2 Rook2 Queen2 Queen3 Knight3 Rook3. Full order backed by 505 all-rank matches at 47.9% wins.
- What the model marks in game (`plans/console-2026-12-09-1031.log`, `SBH pips` want): round 1 = 1.1 1.2 2.1 3.1 4.1; round 2 = 4.2 3.2 2.2, not Bishop3.

## The order the user plays

- Account id: in the game console log as `[U:1:<id>]`; not stored in the repo.
- deadlock-api match history: 8 Solomon matches, all Street Brawl, newest 152570083 on 2026-12-11 3:56 PM ET. Seven follow the suggested order by round: R1 1.1 1.2 2.1 3.1 4.1, R2 1.3, R3 2.2 3.2 4.2, R4 4.3, R5 2.3 3.3.
- New order, in both of today's matches (`logs/console-2026-12-12-0943.log` and the game's console.log written 11:25 AM ET):

      R1 Bishop1 Bishop2 Queen1 Queen2
      R2 Bishop3 Knight1
      R3 Queen3
      R4 Rook1 Rook2 Knight2
      R5 Knight3 Rook3

- Against the suggestion: R1 goes to the ult (4.1 4.2) in place of 2.1 3.1 4.1; R2 is Bishop3 plus Knight1; the ult is maxed in R3, not R4; Rook 1-2 and Knight2 come in R4.

## Street Brawl points

- `extracted/vdata/scripts/generic_data.vdata:1999-2002`: `m_vecAPPerRound = [6, 6, 5, 5, 10]`. Pills cost 1, 2, 5; the 32 points buy every pill. All four abilities start unlocked (abilities.ts:19).
- An order is five round budgets. Points within a round are bought within a second or two, so the order inside a round carries little.

## Data on disk

- `build/train/qual-meta.jsonl.gz`: 386,888 qualifying player-matches (badge 70+, or 55%+ win rate on an experienced hero), no account ids. Ability rows `[t, ability_id, 0, 3|7|15]` for tiers 1, 2, 3. Per hero: minimum 1,843 rows, median 7,954, maximum 27,344. Solomon: 7,801 rows, 2,640 with all 12 points.
- Unverified: full-12 row counts for the other 43 heroes were not counted; estimate about a third of each hero's rows, so about 600 for the smallest.
- `build/train/picks.jsonl.gz` (640 MB, all ranks) holds the same tokens.

## Solomon's top full orders, high-elo

2,640 full rows, 53.0% wins overall. Points bought in the same second are sorted by slot.

| # | Order | Matches | Share | Wins |
|---|---|---|---|---|
| 1 | 1.1 1.2 4.1 4.2 1.3 2.1 4.3 2.2 3.1 3.2 2.3 3.3 (the user's new order) | 212 | 8.0% | 55.7% |
| 2 | 1.1 1.2 2.1 3.1 4.1 1.3 2.2 3.2 4.2 4.3 2.3 3.3 (the app's order) | 103 | 3.9% | 55.3% |
| 3 | 1.1 1.2 3.1 3.2 1.3 2.1 3.3 2.2 4.1 4.2 2.3 4.3 | 79 | 3.0% | 49.4% |
| 4 | 1.1 1.2 4.1 4.2 4.3 2.1 1.3 2.2 3.1 3.2 2.3 3.3 | 77 | 2.9% | 62.3% |
| 5 | 1.1 1.2 2.1 3.1 4.1 1.3 2.2 3.2 4.2 3.3 2.3 4.3 | 76 | 2.9% | 50.0% |

First 4 steps: 1.1 1.2 4.1 4.2 has 1,908 matches (24.5%); 1.1 1.2 2.1 3.1 has 1,690 (21.7%).

## Why the method gives Solomon the other order

1. It chooses one step at a time. At step 3 Knight1 (12,852 matches) beats Queen1 (8,648) because the Knight1 branch adds up several later orders, while ult-early is one line; yet ult-early is the most common full order among all ranks (531 against 505) and high-elo players (212 against 103).
2. The score is shrunk win rate × ln(matches); win rates differ by under 1 point, so popularity decides.
3. Win rate by sequence length measures how long the match lasted: all-rank full-12 rows win 48% against 60%+ for shorter rows.
4. The data is all ranks, the top 200 rows only, window 11-25 to 12-05. The model, trained on all-rank winners, then adds Knight2, Rook2, Queen2 in R2.

## Ways to suggest a better order

- (a) Most common full order among high-elo players, compared as five round bundles (sets): for Solomon the user's new order, 212 matches.
- (b) The same among high-elo winners only: not run.
- (c) Best full-order win rate with shrinkage: 15 matches at 93% for Solomon; noise, and biased by match length.
- (d) Next point by count given the points spent: the same as the model today.
- (e) Conditioned on drafted items: too thin.
- (f) The user's own last order per hero from `SBH ability` log lines, baked in at build: only for heroes he has played.
- Researcher's pick: (a), with (f) optional.

## Room

- `build/pak06_dir.vpk` 7,537,220 bytes, cap 7,557,186, 19,966 free. An order table of 12 small numbers per hero is about 1.5 to 2 KB uncompressed.
- Unverified: exact bytes of ability data in the vpk; estimate pills 1.5 to 2 KB, the model's ability rows about 35 KB as base64 of `model.json`'s 821,589 bytes.
