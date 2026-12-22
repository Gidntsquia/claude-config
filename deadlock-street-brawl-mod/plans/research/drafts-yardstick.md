# Research for the high-elo drafts plan (2026-12-09, 10:58 to 11:18 am ET)

From five researcher passes after rounds 1 and 2. Scratch files of the passes are not kept.

## Drafts inside replays

- `POST https://api.deadlock-api.com/v1/matches/demo/query` runs SQL over one match's demo; `GET /v1/matches/demo/query/{job_id}` gives the result URL (NDJSON or Parquet, zstd). `GET /v1/matches/demo/schema` lists tables. Worked on Street Brawl matches 149746408 (3 days old, 15 s, 111 rows) and 145821932 (10 days old, 17 s, 136 rows). A 4-hour-old match answered `404 No demo available`. No salt lookup was needed.
- Body that worked (column names in double quotes, table name bare):
  `{"match_id":149746408,"format":"ndjson","query":"SELECT entity_index, \"m_ItemDraftRoundState__m_nID\" AS id, \"m_ItemDraftRoundState__m_nDraftsRemaining\" AS dr, \"m_ItemDraftRoundState__m_nDraftsTotal\" AS dt, \"m_ItemDraftRoundState__m_nRoundsRemaining\" AS rr, \"m_ItemDraftRoundState__m_nRoundsTotal\" AS rt, \"m_ItemDraftRoundState__m_vecOptions__m_unItemID\" AS items, \"m_ItemDraftRoundState__m_vecOptions__m_bHasBeenDrafted\" AS drafted, \"m_ItemDraftRoundState__m_vecOptions__m_bRare\" AS rare, \"m_ItemDraftRoundState__m_vecOptions__m_nUpgradeBits\" AS ub, \"m_ItemDraftRoundState__m_vecOptions__m_nAbilityLevel\" AS al, MIN(tick) AS t0, MAX(tick) AS t1 FROM CCitadelPlayerPawn GROUP BY 1,2,3,4,5,6,7,8,9,10,11 ORDER BY entity_index, t0"}`
- All 8 pawns have draft rows (12 to 17 each). Item ids, upgrade bits and `id` come back as little-endian hex strings; read as uint32 they equal the item ids in the match metadata. `m_nHeroID` on the pawn is empty.
- A placeholder set with three ids of 0 comes first in a round. `m_nRoundsRemaining` counts 3, 2, 1 inside a round; `m_nDraftsRemaining` is always 1; `m_nAbilityLevel` always 1.
- `m_bHasBeenDrafted` is never true and `ItemDraftOption_t` returned 0 rows, so the kept card is not in the demo. It is read by matching a set's option ids against the player's items in the match metadata (one pawn held 8 of its option ids, one per set, at 291 s, 296 s, 309 s and on).
- No re-roll field. Candidate signal: a new `id` while `rr` stays the same (seen on three pawns). Not confirmed against a known re-roll.
- No tick-rate column. Sets were on screen 191, 205 and 238 ticks; 3.0 to 3.7 s at 64 ticks/s, which is assumed.
- Limits from openapi.json: demo query 200 per hour per IP, 400 with a key (`X-API-KEY`), 1200 globally; identical jobs are deduplicated; the docs ask for no parallel bursts and answer overload with 503 and `Retry-After`.
- Parsers that exist if the API route closes: deadem (Node, npm), boon (Rust, Python), demofile-net (C#), source2-demo (Rust).
- Nobody was found publishing Street Brawl draft data.

## Marking high-elo and hero-experienced players

- Street Brawl has no rank. `average_badge` is null on every Street Brawl match; `/v1/analytics/item-stats` refuses a badge filter for the mode (400).
- `/v1/matches/metadata?game_mode=street_brawl&include_player_items=true` returns `account_id` per player; `scripts/train/fetch.ts` drops it.
- `/v1/players/rank?account_ids=` (500 ids per call) returns `badge` (tier x 10 + subrank, 0 = unrated) from normal ranked play, the current value. Sample of 200 matches, 1,461 accounts: 35% rated; quartiles 42 / 53 / 71. Rows kept at badge 70+: 9.1%.
- `/v1/players/hero-stats?game_mode=street_brawl&account_ids=` (500 per call) returns per account and hero `matches_played`, `wins` and a `matches` list of match ids. Earlier games on a hero = ids in that list below the match's id. Street Brawl games per player: quartiles 22 / 63 / 160. Win rate 55%+ over 100+ games keeps 13.1% of rows. Totals are as of today and include the match itself.
- Earlier games on the hero: quartiles 1 / 3 / 11; 24.8% of rows are a first game. 10 or more keeps about 27% of rows.
- About 7,000 Street Brawl matches a day. Rate limit 100 requests per second per IP on these endpoints.
- Bulk route: the data lake at `https://data.deadlock-api.com/v1/manifest.json` (hourly Parquet, `match_player` with `account_id`, `game_mode`, items); 84.6 GB for 2026-11-25 to 12-08 across all modes.

## Yardsticks in similar apps

- Agreement with top players' picks: 17Lands (ATA, top-player tier, about 60.7% win rate), HearthArena (compares picks with its own advice, 2025-11-07), Dota item papers (Rec@k, NDCG, https://arxiv.org/abs/2201.08724). Needs offered sets and picks. Weakness: copies experts' errors and popularity.
- Result of the pick against the offered alternatives: TFT item delta, 17Lands IWD. Needs offers, picks, results. Weakness: noise, survivor bias.
- Off-policy value (inverse propensity, doubly robust, https://arxiv.org/abs/1103.4601): the win rate if players followed the advisor. Needs offers, pick probabilities, results. Fails once nearly everyone follows the advisor.
- Dota2ProTips ranks items by how often Legend to Immortal players buy them, not by win rate, because win rate follows game state (https://www.dota2protips.com/methodology/items).
- Feedback loop: named "degenerate feedback loop" and "popularity bias amplification" (https://arxiv.org/abs/1902.10730, https://arxiv.org/abs/2007.13019). Riot pulled TFT augment win rates from its API from patch 13.12 (June 2023) as "unhealthy" for choice, and reversed it in August 2023. No public field marks a mod user, so mod users cannot be left out of public data.
- No Street Brawl item tier list exists (tracklock.gg, esportsinsider and mobalytics rank heroes only).

## Drafts 1 and 8 in the old match data

- Solomon on the Fit block, raw win rate and matches: Spirit Burn 53.39% / 23,617; Greater Expansion 55.63% / 48,581; Mystic Expansion 55.20% / 16,869; Extra Spirit 56.05% / 20,317; Mystic Burst 56.26% / 19,125. Extra Spirit and Mystic Expansion are about 1.5 SE apart.
- The win row compares with the hero's mean over all tiers (`src/draft/core.ts:139`); Solomon's mean per tier runs 55.24 (tier 1) to 48.99 (tier 5).
- The researcher's reading was that a card's win rate depends on the round it is taken in. The user does not accept this reading; no requirement rests on it.
- In the logs the user went against the call in at least 11 of 261 sets; in the 0.5.8 match 2 of 12, drafts 1 and 8.
- `SBH draft` lines split over several log lines; read `"call"` with a regex.
