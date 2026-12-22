# Patch, API and community findings (researched 2026-12-05, about 17:35 ET)

## Updates since 2026-10-30

Source: `https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=1422450&count=15`.
- 10-30 Halloween and gameplay update (heroes, items, Street Brawl).
- 11-04 minor (Healbane, Apollo). 11-05 Ranked Beta Season 2, no gameplay change.
- 11-26 large update: hero health -8 %, damage amps and penalties apply to all damage, many hero and item changes; Street Brawl: final round reaches 35 boons, Cloak of Opportunity blocks Fear, each hero's offered items now follow currently popular items.
- 11-27 Apollo and Baba buffs. 11-29 base gun damage +4 % on most heroes. 11-30 Mid-Boss and rift only.
- No new hero and no added, removed or renamed shop item was found; Street Brawl hero stats still return 44 heroes.
- Street Brawl rules (deadlock.wiki/Street_Brawl): best of five, three sets of three items per round, one re-roll per round, 6/6/5/5/10 ability points.

## Match volume

`https://api.deadlock-api.com/v1/analytics/hero-stats?game_mode=street_brawl&min_unix_timestamp=1795651200` (2026-11-26 00:00 UTC): 44 heroes, about 4.45 M hero-matches, smallest hero 44,640, median about 97,700.

## API (openapi.json)

- `game_mode=street_brawl` with `min_unix_timestamp`/`max_unix_timestamp` on `/v1/analytics/item-stats`, `hero-stats`, `item-permutation-stats`, `ability-order-stats`, `game-stats`, `item-flow-stats`.
- `/v1/analytics/item-stats` takes `enhanced_items=include|exclude|only`; `exclude` and `only` need `game_mode=street_brawl`, are slower, and have no data before 2026-04-08. Not called during research.
- Limits: per IP 26000 MB/min and 65000 MB/h of database read; at most 16 requests at once, else 429 with `Retry-After: 1`; responses cached 1 h.

## Community

- Mobalytics Street Brawl guide (search snippet; page returned 403): enhanced Rescue Beam, Majestic Leap and Veil Walker are auto-picks; a hero's core item still beats a weak enhanced item. Disarming Hex is not named.
- deadlock.wiki/Enhanced_items: enhanced versions have "improved numerical stats"; no per-item values.
- games.gg guide: a re-roll stays in the same tier and rarity; save it for round 4 or 5 when early offers are decent.
- No Street Brawl specific Infernus guide was found.
