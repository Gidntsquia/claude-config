# Why the table-swap 0.5.9 lost to 0.5.8 (research of 2026-12-10, to 11:09 ET)

Probe scripts: `/tmp/claude-1000/s/445630520069/scratchpad/why/probe.mts`, `probe2.mts`, `probe3.mts` (`npx tsx`). Run on 1,505 Test sets (every 8th, "sample") and all 531 covered sets ("covered"). Baselines matched the yardstick: 0.5.8 58.4 sample and 58.9 covered; table-swap 0.5.9 51.0 and 54.8.

## The rows of a card's score
- `callFor` (`src/draft/core.ts:724-850`) starts from the engine's rows (`vendor/app/src/brawl/engine.ts:243-248`): popularity 0.2·sqrt(pop) (`core.ts:20-21`), winLift, kit 0.3·kitNorm, tier 1.0·(tier-1), counter 0.5 (`vs`, `engine.ts:226-240`), synergy 0.5, upgrade 0.15, the enhanced terms (`BRAWL_WEIGHTS`, `engine.ts:24-43`). All read `item_stats`, `vs`, `permutation_stats`, `enhanced_stats` in `vendor/app/public/data/analytics`.
- `movesOf` (`core.ts:341-364`) under `SCORING_058` (`core.ts:214-221`): a flat win row (0.3 per point of a rate shrunk with k=500), the pick row 0.2·sqrt(pop), the unbacked-popularity penalty at 0.75 share, hero fit ×1. Then bonus pictures (`core.ts:836-846`), build fit 0.25·model share (`core.ts:75, 847-851`), the enhanced rule (`core.ts:860+`).

## What the table-swap changed
- Pick row and unbacked penalty read `pickRate` (picks over offers, null under 50 offers; `scripts/train/qualifying.ts:207-209`, `score059.ts:64-77`). Every other row reads `analyticsOf` (`qualifying.ts:178-204`), rows under 50 picks left out (`rowsAt`, `qualifying.ts:169`). Build fit reads `build/train/model-059.json`.
- Weights and constants are 0.5.8's (`score059.ts:83` runs under `withScoring(SCORING_058, …)`; `port.ts:8-29`). Nothing was fitted to the kept card. The only trained part, the build-fit model, has a winner's next item as its target (`scripts/train/train-qual.py`).
- The two pick rates differ in scale: 0.5.8's pop is the item's all-player match count over its tier's most-picked item on the hero (`engine.ts:205-206`); the table-swap's is picks over offers. Rescaling changed nothing (51.0 against 51.0 sample, 54.6 against 54.8 covered).

## Probes (Y1, sample and covered)
| Variant | sample | covered |
|---|---|---|
| 0.5.8 | 58.4 | 58.9 |
| table-swap 0.5.9 | 51.0 | 54.8 |
| table-swap without its pick row | 50.2 | 53.7 |
| 0.5.8 with the table-swap's pick rate | 58.3 | 58.8 |
| 0.5.8 without any pick row | 57.7 | 58.4 |
| table-swap with 0.5.8's model | 51.2 | 54.4 |
| 0.5.8 with the table-swap's model | 58.4 | 58.6 |
| 0.5.8 with everything of the table-swap except the analytics tables | 58.5 | 58.6 |
| 0.5.8 with only the table-swap's item_stats | 48.6 | 50.8 |
| 0.5.8 with the table-swap's vs, pairs and enhanced rows | 56.9 | 58.8 |
| 0.5.8 with only its vs | 58.2 | 59.1 |
| 0.5.8 with only its enhanced | 57.7 | 59.1 |
| highest Fit picks over offers first, alone | 22.6 | 59.9 |

## Cause
- Shown by probes: the whole gap sits in `item_stats`. The pick row at 0.2·sqrt is too small to move rankings, although the pick rate alone beats both scorers on the covered sets (59.9).
- Inferred from code: `item_stats` feeds the win row, winLift × pop, the counter scale and the penalty's backing. The table-swap's `item_stats` count far fewer player-matches and leave out every hero-item under 50 picks, so most cards get no win row and pop 0, and the rest get noisier win rates.
