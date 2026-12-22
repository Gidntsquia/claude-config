# Research, 2026-11-30 (ET)

## Panel pinning
`selectValidationPlayers` (scripts/fetch-data.mjs:715) scores 25 Phantom+ candidates (recent games x hero experience x recency, min 5 recent games, win rate >= 40% at 10+ games) and keeps the top 5 (`VALIDATION_PLAYERS_PER_HERO`, :49). `selection.score` is already each player's weight in `src/validation/heldout.ts` (:103-105, :139-140); a missing or 0 score makes every weight 1. Smallest change: a pin map in fetch-data (`{19: [385814004]}`) that always includes the account, skips the min-games rule, and writes a score above the panel's top. Scoring code stays unchanged. Ability order is not compared anywhere today (heldout.ts:39 skips abilities).

## Shiv today
Hero id 19, class `hero_shiv`, 3 builds (main, style-3144988365, style-3403085434). Panel: Tim_sab 154.74, jiji 106.51, шнэки шмяк 93.77, Mac 92.58, Kurosaki 80.95. Agreement 76% (consensus 84%).

## Mikaels
Account 385814004 ("MikaelS", steamcommunity.com/id/MikaelS1, FI), rank 1 Europe Shiv leaderboard, 870 Shiv games. Look-alikes not to use: 301269013, 1074124575, 1702561137. Shiv games from `/v1/players/385814004/match-history`: 100 since 2026-09-29, 65 since 10-30, 9 since 11-26. `/v1/matches/{id}/metadata` gives per-player `items[]` and `ability_points`.

## Patches after 09-29 (Steam news, 2026-11-30 21:26 ET)
10-20 new hero; 10-30 Halloween + gameplay update (major); 11-04 minor; 11-05 ranked beta season 2; 11-26 update (titled minor, ~29.7k chars, hundreds of balance changes); minor updates 11-27, 11-29, 11-30. deadlock-api `/v1/patches` still ends at 09-29.

## Corruption removal
Unverified: no Steam announcement among the last 15 says corruption was removed; the 11-26 notes still name "Corrupted Variance".

## Corruption references
Build screen: BuildView, ItemTile, ItemCard ("Corrupt it" sheet), index.css. Details.tsx:130-131. TierList.tsx tab `corrupted` (`?list=corrupted`), tiers.ts. Share PNG `png.ts` (CORRUPT_FRAME, drawn when detailed). Export text `game-json.ts:64,112` ("Corrupt at the Broker, in order: ..."; 2 hits in each of the 67 export JSONs). Generator `build.ts:397-409`, stats.ts, types.ts. fetch-data CORRUPTED_SINCE. Checks: browser-check.mjs :264-371 and :1038-1145; verify.ts:113-126. Docs: README (:14,17,53), docs/tier-list.md. No feature-flag module exists in src. Approach: one constant `SHOW_CORRUPTION=false` gating every display point; each corruption check becomes an absence check.
