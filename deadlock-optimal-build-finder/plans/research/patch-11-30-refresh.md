# Research: 11-30 patch refresh (2026-12-05, about 5:36 PM ET)

## Patches
Steam news feed (`ISteamNews/GetNewsForApp/v2/?appid=1422450&count=20`), posts since 11-26, times in ET:
- "Minor Update - 11-26-2026", 11-26 12:21 PM, unix 1795713708, 29,712 chars, hundreds of balance changes (the meta patch).
- "Minor Update - 11-27-2026", 11-27 9:33 PM, unix 1795833226, 705 chars, small fixes.
- "Minor Update - 11-29-2026", 11-29 9:04 PM, unix 1796004268, 3,126 chars, small balance patch.
- "Minor Update - 11-30-2026", 11-30 10:23 AM, unix 1796052223, 272 chars, small fix.
- Nothing after 11-30; no post dated 12/30 or 12/03. deadlock-api `/v1/patches` still ends at 09-29.
- The user picked the 11-30 patch as the cutoff after seeing this list.

## Game counts
`/v1/analytics/hero-stats?min_unix_timestamp=T[&min_average_badge=90]`, 44 heroes. `TOP_BADGE` = 90 (scripts/fetch-data.mjs:97).
- Since 11-30 (T=1796052223), Phantom+: total 207,312; per hero min 1,473, median 4,246, max 10,474. Fewest: hero 88 (no name in heroes.json) 1,473; Solomon 1,846; Mirage 1,992; Rat King 2,049; Deadman Danny 2,124. All ranks: total 11,970,645; min 75,825.
- Since 11-26 (T=1795713708), Phantom+: total 356,472; min 2,248, median 7,400, max 18,302.
- Not checked per item: whether each hero's most-bought item reaches 500 Phantom+ games and its best ability sequence reaches 200 since 11-30. Uncertain for hero 88, Solomon, Mirage, Rat King.
- `/v1/analytics/item-stats` and `/v1/analytics/ability-order-stats` accept `min_unix_timestamp`, `max_unix_timestamp`, `min_average_badge`, `max_average_badge` (openapi.json).

## Mikaels
Account 385814004, Shiv = hero 19. `/v1/players/385814004/match-history`: 9 Shiv games since 11-26, 3 since 11-30 (as of 12-05). `public/data/validation/385814004-19.json` holds `matches[]` with `match_id, start_time, duration_s, won, net_worth, items[] {item_id, game_time_s, sold_time_s}`; 9 matches now. `npm run verify` already prints the Shiv build's ability order beside his most-used order (last eval: 5 of 15 points matched, 53% agreement, 6 items he buys in 75–100% of games missing).

## Data windows
All in scripts/fetch-data.mjs unless named.
- `PATCH_NAME` line 87, `PATCH_SINCE` line 88, `let MIN_TS = PATCH_SINCE` line 104, `--since` flag lines 32–33; `--*-only` modes read MIN_TS back from `manifest.min_unix_timestamp` (lines 945, 957, 965, 985, 1010).
- analytics/<id>.json item and ability stats and styles: MIN_TS (lines 708, 725). Ability sequences: the hero's own `min_unix_timestamp`, else MIN_TS (494–508). Sell stats: same (578).
- validation/*: `sinceOf` = `--since`, else the hero's own window, else MIN_TS (900, 913); scoreboard can widen back to MIN_TS (744).
- hero-stats.json, item-stats.json: PATCH_SINCE (662, 682).
- Not on PATCH_SINCE: corrupted stats (`CORRUPTED_SINCE`, 603, 683); matchups ladder (badge 70, then all ranks 30 days, then 60 days via `WINDOW_DAYS`, `clampToPatch:false`, 136–176); imbue targets (top published builds, no window, 624–651); abilities.json (static).

## Rank fallback and styles
- `choosePopulation`, src/generator/build.ts:43–52: all-or-nothing. Phantom+ items used only if the hero's most-bought Phantom+ item has `MIN_TOP_ITEM_MATCHES`=500 (src/generator/stats.ts:64); Phantom+ ability sequences only if the best has `MIN_TOP_SEQ_MATCHES`=200 (stats.ts:65). No rank weighting exists.
- Styles: `fetchStyles` 441–474 with `detectStyles` (scripts/styles.mjs), Phantom+ item stats, window MIN_TS. Generator builds extra styles only with 2+ styles, a Phantom+ base population and `PARAMS.minStyleMatches` each (build.ts:79–82).
- Ability order: `pickAbilityOrder`, src/generator/abilities.ts:4, called at build.ts:423.
- Approaches the researcher named: blend ranks inside `choosePopulation` by adding Phantom+ counts with a weight to all-ranks counts; pre-blend Mikaels' games into analytics/19.json in fetch-data, or add a generator input for one player's games.

## Panel
`selectValidationPlayers` line 735; `VALIDATION_PINS = {19:[385814004]}` line 55; pinned player gets `PIN_SCORE_FACTOR` x top score and `pinned:true` (about 791–830); Details labels him "(main check)". Panel matches filtered by `min_unix_timestamp=sinceOf` (913).

## Details and dates
Details shows "Games since the X patch" and the fetch date from `analytics.min_unix_timestamp` and `manifest.fetched_at` (src/App.tsx:302–303, src/components/Details.tsx:51). Nothing shows the oldest game used.

## Delivery and untracked files
- scripts/export-to-game/: `export_to_game.py`, `gen-batch.ts`, README.md, 51 JSONs; backups under `scripts/export-to-game/backups/<YYYY-MM-DD-HHMM>/` (gitignored), latest 2026-12-01-0236. Flow as in the archived plan: `list | export <json> --apply | delete <ids> --apply`, Steam and Deadlock closed first.
- public/data/validation is tracked (646 tracked, 668 on disk). The 22 untracked files are dated 2026-12-01: panel files from the last refetch that were never committed.
- AGENTS.md line 49: "UI work must not change them" (src/generator, src/validation); nothing bars a non-UI change.
