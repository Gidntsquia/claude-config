# Build prediction data and approaches (researched 2026-12-08, 4:37 PM ET)

## Data

- Ordered picks: `GET https://api.deadlock-api.com/v1/matches/metadata?include_player_items=true` with filters `game_mode`, `hero_ids`, `include_item_ids`, `exclude_item_ids`, `min_unix_timestamp`, `limit`. `players[].items[]` carries `game_time_s`, `item_id`, `upgrade_id`, `sold_time_s`, `flags`, `imbued_ability_id`, `upgrade_info`, `net_worth_at_buy`. `players[].ability_points` exists. Street Brawl: `game_mode=street_brawl` (match field `KECitadelGameModeStreetBrawl`), 8 players a match. Schema: https://api.deadlock-api.com/openapi.json
- Ability upgrades appear to come through the same `items[]` list by `upgrade_id`; this was read from one sample, not confirmed across heroes.
- Volume since 2026-11-26 (`min_unix_timestamp=1795651200`): about 742k Street Brawl matches; Infernus 178,604 player-matches, 91,968 wins; a rare hero about 4k.
- Limits: analytics, metadata and graphql share one budget of about 26,000 MB read per minute per IP (metadata costs 2.7x per MB), at most 16 requests at once. `/v1/sql` is deprecated (10 req/min). The parquet data lake at https://data.deadlock-api.com has `match_player.ability_points` but no item columns.
- Analytics with hero and game-mode filters: `/v1/analytics/item-permutation-stats` (`item_ids`, `comb_size`), `/v1/analytics/item-stats` (`bucket`, enhanced include/exclude/only), `/v1/analytics/item-flow-stats` (`phase_count` = rounds), `/v1/analytics/ability-order-stats`, `/v1/analytics/ability-order-tree`.
- Not recorded: the three cards offered, re-rolls, the round number per player (round only from `game_time_s`). Enhanced shows only as a purchase flag.
- No per-player rank field was found for Street Brawl rows in the calls made.
- The repo's only API call today: `item-stats?hero_id&game_mode=street_brawl&bucket=imbued_ability&min_unix_timestamp` in `scripts/fetch-imbue.ts:12`.

## Approaches compared

1. Conditional win-rate tables (pair lift): cheapest, 1-3 MB, ranks a card, cannot name a build, inflates win-more items.
2. Archetype clustering plus Bayesian update: tens of KB, names the build; clusters follow patch noise. This was the researcher's recommendation.
3. Nearest neighbour over winning builds: ships raw builds, noisy.
4. Logistic or boosted win model: small, confounded by timing and survivorship.
5. Sequence model (GRU): best pick agreement, heavier to train, opaque, predicts what players do and not what wins. The user chose this one, trained on winners only and blended into the score.

## Judging a model offline

- Hold out the last 2-3 days by time, split by match, score on winners only.
- Top-1 and top-3 agreement on the next pick, among items available that round (offers are unknown).
- Comparable work: the Dota 2 sequential item recommender (Dota-350k, https://arxiv.org/abs/2201.08724) reports Rec@3 about 0.74 and NDCG@3 about 0.63 with RNNs, which beat Transformers. With 3 offered cards, 40-50% top-1 would be decent.
