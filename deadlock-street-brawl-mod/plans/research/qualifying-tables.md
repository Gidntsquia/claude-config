# Qualifying-only tables (research of 2026-12-09, 21:51 to 22:05 ET)

## What is on disk
- `build/train/drafts/window.json.gz` is gone; `fetch.log` says the window held 484,184 matches, 2026-11-29 00:00 to 12-07 00:00 ET (player rows [account_id, hero, team, slot], no items).
- `herostats.json.gz`: all 624,462 window accounts (games, wins, per hero ids inside the window). `ranks.json`: 58,917 accounts (6,594 at badge 70+). `items.json.gz`: items for 800 matches only.
- Qualifying hero-matches in the window, Test left out: 387,400 (lower bound); per hero median 8,070, minimum 1,860 (hero 88).
- Fit replays 2026-11-29 00:43 to 12-05 12:03 ET; Test 2026-12-05 12:09 to 12-06 23:37 ET; both inside the window.

## Player tables 0.5.8 reads
- `vendor/app/public/data/analytics/brawl/<hero>.json` (item_stats, enhanced_stats, permutation_stats, vs), `data/item-value.json` (approach B), `data/imbue.json` (since 2026-11-26), `data/model.json` (build fit, a GRU per hero trained by `scripts/train/train.py` on winners' ordered picks in `build/train/picks.jsonl.gz`, no account ids). `data/draw-rules.json` comes from the game files.
- `yardstick(…, score: Scorer)` (`scripts/train/yardstick.ts:385`, call at 434) takes any scorer, so swapped tables can be fed; `core.ts:254` has an item-value override.
- About 149,322 bytes left under the 1 MB cap (`scripts/build.ts:131-134`).

## Probes
- Tie rule (tie = equal at 2 decimals): 0.5.8 Test Y1 60.9 to 61.1 (SE 0.7); either-card 63.8 and Y2 5.1 unchanged, 4,436 sets. These differ from `data/yardstick.json` (59.2) because the probe used its own set list.
- Build fit off: Y1 60.9 to 60.0, either-card 63.8 to 63.1, Y2 5.1 to 3.9.
- Fetching the week again with items: about 400 to 700 calls, under an hour, hero-stats reused. A window back to 2026-11-26 needs hero-stats again for every account (about 70,000 MB, over one hourly budget).
