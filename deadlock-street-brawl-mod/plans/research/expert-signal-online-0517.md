# What strong players buy with the full shop open, and building a model around expert-named calls (online, 0.5.17)

Answers: which outside signal matches a strong player's eye for an item on a hero, what Eternus players buy on Kelvin and Infernus, do experts agree Toxic Bullets is useless on Kelvin and Healing Nova is not good, how to build a recommender around a few expert-named calls without overfitting them.

Researcher pass of 2026-12-16, 10:00 to 10:05 AM ET. Saved API answers: `/tmp/claude-1000/s/975846445388/scratchpad/kelv/` (`bulk.json`, `is1_12.json`, `sb_12.json`, `hs_normal.json`). Window for every API figure: the last 30 days (`min_unix_timestamp=1794841250`). Badge = rank times 10 plus subrank: 101 is Eternus and up, 91 Ascendant and up.

## The API cannot filter Street Brawl by rank

`GET /v1/analytics/item-stats?hero_id=12&game_mode=street_brawl&min_average_badge=101` returns `{"status":400,"error":"Cannot filter by average badge for street brawl game mode"}`. A rank-restricted signal has to come from normal mode (full shop).

## Kelvin, normal mode, Eternus and up (4,897 matches, 51.3% wins)

Query: `/v1/analytics/item-stats?hero_id=12&game_mode=normal&min_average_badge=101&min_unix_timestamp=1794841250&min_matches=1`; totals from `/v1/analytics/hero-stats` with the same filters. Pick share = matches with the item over all Kelvin matches. Without `min_matches=1` the rare items are left out.

| Item | Matches | Win rate | Pick share |
| --- | --- | --- | --- |
| Rapid Recharge | 3,569 | 53.3% | 72.9% |
| Superior Cooldown | 2,750 | 56.7% | 56.2% |
| Healing Nova | 169 | 50.9% | 3.5% |
| Toxic Bullets | 8 | | 0.2% |
| Spirit Snatch | 3 | | 0.1% |
| Express Shot | 1 | | 0.0% |

Other ranks: Archon and below (151,055 matches) Rapid Recharge 75.3%, Superior Cooldown 69.5%, Healing Nova 3.7%, Toxic Bullets 0.1%; Ascendant and up (18,071) 74.0%, 61.9%, 3.0%, 0.3%. Healing Nova does not get rarer as rank rises.

Most bought by Eternus Kelvins: tier 4 Boundless Spirit 56%, Escalating Exposure 56%, Spirit Burn 31%, Transcendent Cooldown 12%, Mystic Reverb 10%, Refresher 7%; tier 3 Rapid Recharge 73%, Superior Cooldown 56%, Greater Expansion 54%, Superior Duration 46%, Torment Pulse 44%, Tankbuster 31%, Rescue Beam 12%.

## Kelvin, Street Brawl, all ranks (187,273 matches, 49.7% wins)

| Item | Matches | Win rate | Pick share | Enhanced only |
| --- | --- | --- | --- | --- |
| Rapid Recharge | 111,142 | 50.5% | 59.3% | 52.8% |
| Superior Cooldown | 100,140 | 50.8% | 53.5% | 52.3% |
| Healing Nova | 20,652 | 52.1% | 11.0% | 55.1% over 3,169 |
| Stamina Mastery | 11,357 | 48.0% | 6.1% | |
| Toxic Bullets | 6,591 | 44.0% | 3.5% | 45.1% |
| Spirit Snatch | 5,420 | 47.7% | 2.9% | 48.4% |
| Express Shot | 4,607 | 46.2% | 2.5% | 49.9% |

## Infernus, normal mode, Eternus and up (6,934 matches, 48.5% wins)

Toxic Bullets 77.5% pick share (48.7% wins); Rapid Recharge 43.5% (50.0%); Superior Cooldown 0.8%; Stamina Mastery 0.2%.

## Builds and guides

- In-game builds (`/v1/builds?hero_id=12&sort_by=favorites&sort_direction=desc&only_latest=true&limit=20`): of the 20 most-favourited Kelvin builds of all time, Superior Cooldown is in 18, Rapid Recharge 12, Healing Nova 8, Toxic Bullets 2, Spirit Snatch 0, Express Shot 0. Of the 20 most-favourited updated in the last 120 days: 18, 17, 4, 1, 1, 1. Build lists are long option lists, so membership is a weak signal.
- Metabot's Kelvin build (130,589 games, Dec 9 to 16): Rapid Recharge and Superior Cooldown in the core; Healing Nova, Toxic Bullets, Express Shot not in the build (https://metabot.gg/en/deadlock/hero/kelvin/builds).
- Dodge.gg: Kelvin's "slow fire rate on his primary gun makes him weak in raw gun duels"; no weapon items recommended (https://www.dodge.gg/en-US/deadlock/news/kelvin-build-2026). Guides-factory mentions Toxic Bullets only as an enemy counter to his healing (https://guides-factory.com/guides/deadlock-kelvin-guide).

## Item texts and Kelvin's kit

- Toxic Bullets: tier 3 weapon; bullets build a bleed of 1.9% max HP per second; target gets 40% less healing.
- Healing Nova: tier 3 vitality active; heals self and allies within 18 m for 325 over 2 s, 60 s cooldown, +8 spirit; Enhanced heals 750; scales with spirit since Oct 30, 2026, raised Nov 26, 2026.
- Spirit Snatch: tier 3 spirit; melee hits on heroes deal 50 spirit damage and steal spirit resist and power.
- Express Shot: tier 3 weapon; next shot fires twice at 125% damage, 8 s cooldown.
- Kelvin: gun 70.9 DPS, crit bonus -25%; Eternus Kelvins hit about 503 shots a match against Infernus's 2,557. Bullet-based items do little for him.

## Bulk free-shop data is two calls

`GET /v1/analytics/item-stats?game_mode=normal&min_average_badge=101&min_unix_timestamp=<t>&bucket=hero` returned 4,457 rows for 44 heroes in 1.1 MB (fields `item_id, bucket (hero id), wins, losses, matches, players, ...`). Denominators from one `/v1/analytics/hero-stats` call with the same filters (about 29 KB).

## Other advisors and methods

- Riot's Recommended Items (patch 10.25) use "high level player data", trend-based, "not 100% optimal". Dota Plus suggestions come from "millions of recent games at each skill bracket". No advisor found publishes a "never recommend" floor or a pass threshold.
- LoLTheory: Zhonya's looks weak "because you buy it when you're desperate"; their fix adjusts for gold difference, skill and matchup (https://blog.loltheory.gg/in-game-item-recommendations/).
- Inverse Reward Design (arXiv 1711.02827): "reward functions are merely observations about what the designer actually wants". CheckList (arXiv 2005.04118): held-out accuracy "often overestimates the performance"; expert cases as behavioural tests. Posterior regularization (Ganchev et al., JMLR v11): knowledge as constraints on posterior expectations. Christiano et al. 2017 (arXiv 1706.03741): Bradley-Terry reward from pairwise preferences, needs many pairs.

## Answer A: the outside signal

Free-shop pick share among Eternus-and-up players in normal mode, per hero and item. It is the one measure available for every pair that ranks the user's rejected cards lowest (Toxic Bullets 0.2%, Spirit Snatch 0.1%, Express Shot 0.0%, Healing Nova 3.5%, against Rapid Recharge 73% and Superior Cooldown 56%). Caveats: situational counter items show a low share; normal games run longer than Street Brawl rounds.

## Answer B: the approach

Treat the win model as a proxy for what is wanted, add a measured prior (free-shop pick share) as a regulariser, and keep the user's calls as a must-pass test suite that is not fitted to. Main risk: tuning the weight until the named calls pass, which is fitting to them; the weight is to be chosen on measured data and the named calls only checked.

## Answer C: do experts agree

Toxic Bullets on Kelvin: yes in practice (0.2% of Eternus Kelvin games, no guide recommends it, 44.0% in Street Brawl). Spirit Snatch: near absent everywhere. Healing Nova: strong players buy it rarely (3.5%), but it wins 52.1% in Street Brawl (55.1% Enhanced), is in 8 of the top 20 all-time builds, and was strengthened on Oct 30 and Nov 26, 2026; that it is "not a good item" is the user's view, backed by pick share and not by win rates.

## Not verified

- CheckList's three test types: `https://aclanthology.org/2020.acl-main.442.pdf` not readable.
- Mobalytics, Blitz, tracklock, YouTube and Reddit Kelvin write-ups: not reached (403 earlier, budget).
