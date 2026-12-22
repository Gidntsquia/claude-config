# The user's eight fresh-draft calls against builds, buy share and win rate online

Answers: do community builds, Eternus buy share and Street Brawl win rates back the user's eight calls on Infernus and Kelvin, the common thread of the misses, which public data gives build direction or owned-item pairs, how other advisors match an expert's eye, the Dec 11 patch.

Researcher, Dec 16 2026, 3:33 to 3:35 PM ET. Saved API answers: `/tmp/claude-1000/s/717568260078/scratchpad/online/` (session scratch, may be gone).

Abbreviations: SB = Street Brawl item stats from the deadlock-api, all ranks, last 30 days (`min_unix_timestamp=1794841250`); hero baselines about 51.0% Infernus, 49.7% Kelvin. Eternus = normal-mode item stats at badge 101 and up. Builds = community builds updated in the last 30 days that hold the item. Metabot = metabot.gg, Dec 9 to 16, "Dec 11 Patch", normal mode.

## Items exist, tiers and costs

All 17 named items exist, can be bought, none disabled (`/v1/assets/items/by-type/upgrade`; `vendor/app/public/data/items.json` has the same costs).

- Tier 3, 3,200: Burst Fire, Toxic Bullets, Heroic Aura, Cultist Sacrifice, Spirit Rend (weapon); Spirit Resilience, Dispel Magic (vitality); Radiant Regeneration, Rapid Recharge, Superior Cooldown (spirit).
- Tier 4, 6,400: Juggernaut, Plated Armor, Witchmail (vitality); Mercurial Magnum, Vortex Web (spirit).
- Tier 2, 1,600: Spirit Shielding, Weapon Shielding (vitality).

## Infernus by source

| Item | Builds | SB win, matches | Eternus matches | Metabot |
| --- | --- | --- | --- | --- |
| Burst Fire | 1,021 (rank 42) | 51.2%, 216,721 | 931 | no build; 24.7% pick, 49.3% win |
| Toxic Bullets | 2,303 (rank 8) | 50.8%, 267,039 (most bought) | 5,437 | meta build, mid game |
| Spirit Resilience | 2,030 (rank 14) | 53.3%, 180,741 | 1,427 | Vitality build only (42%) |
| Radiant Regeneration | 332 | 51.1%, 54,455 | 64 | none |
| Heroic Aura | 65 | 50.5%, 13,789 | 8 | none |
| Cultist Sacrifice | 78 | 47.5%, 5,906 | 39 | none |

Source: `/v1/analytics/build-item-stats?hero_id=1&min_last_updated_unix_timestamp=1794841250`; `/v1/analytics/item-stats?hero_id=1&game_mode=street_brawl|normal(&min_average_badge=101)&min_unix_timestamp=1794841250&min_matches=1`; https://metabot.gg/en/deadlock/hero/infernus/builds

## Kelvin by source

| Item | Builds | SB win, matches | Eternus matches | Metabot |
| --- | --- | --- | --- | --- |
| Juggernaut | 1,297 | 54.4%, 36,229 | 269 (61.3%) | Vitality build (29%), hidden gem 55.7% |
| Plated Armor | 1,080 | 50.1%, 15,163 | 180 | all-items 46.0% |
| Mercurial Magnum | 142 | 50.8%, 9,688 | 16 | none |
| Witchmail | 982 | 54.2%, 21,218 | 139 | hidden gem 56.2% |
| Vortex Web | 149 | 49.8%, 6,449 | 27 | none |
| Spirit Rend | 80 | 46.6%, 8,940 | 1 | none |
| Rapid Recharge | 1,837 (rank 2) | 50.5%, 112,118 | 3,578 | core build |
| Dispel Magic | 1,302 | 52.7%, 10,403 | 367 | items to avoid, 46.8% |
| Spirit Shielding | 169 | 49.9% | | |
| Weapon Shielding | 136 | 50.0% | | |

Metabot: "89% of Kelvin players finish with a Spirit build". Source: same endpoints with `hero_id=12`; https://metabot.gg/en/deadlock/hero/kelvin/builds

No written guide covers these items on the current patch; the Kelvin guides found are from 2024 or marked outdated (bo3.gg, Mobalytics, esports.gg).

## Do the sources back the eight calls

- Draft 2 (Burst Fire over Radiant Regeneration): agree. 3 times the builds, 15 times the Eternus matches; SB win rates tie.
- Draft 3 (Juggernaut over Mercurial Magnum): agree strongly, on every measure, win rate included (54.4% against 50.8%).
- Draft 4 (Spirit Shielding or Weapon Shielding also fine): silent; both near 50% and rare.
- Draft 5 (re-roll over Cultist Sacrifice): agree the card is weak (47.5%, rare in builds). Whether a re-roll beats the other two cards is not covered.
- Draft 9 (Spirit Resilience or Toxic Bullets over Heroic Aura): agree. Heroic Aura is almost never built.
- Draft 12 (Spirit Rend or Rapid Recharge over Dispel Magic): Rapid Recharge agree strongly. Spirit Rend disagree (46.6%, 80 builds, 1 Eternus match). Dispel Magic mixed.
- Draft 14 (only Vortex Web Enhanced over Witchmail): disagree on the data (Witchmail 54.2%, 982 builds; Vortex Web 49.8%, 149 builds). Only build direction backs him: Vortex Web is a spirit item. Enhanced-only numbers not fetched.
- Draft 20 (Plated Armor over Mercurial Magnum): agree on pick share (1,080 builds against 142); silent on win rate.

## Common thread

In 6 of 8 the mod took a card strong players rarely put on that hero (Radiant Regeneration, Heroic Aura, Cultist Sacrifice, Mercurial Magnum twice) while the user picked the hero's usual build items. It is not "weapon items overrated": Mercurial Magnum is a spirit item and he wants vitality items on Kelvin. The mod ignores popularity and build direction. A pick-share signal alone still fails draft 14 and the Spirit Rend half of draft 12.

## Public data on build direction and owned-item pairs

- No public source rates items per hero by role fit. Nearest: `/v1/analytics/build-item-stats` (`item_id, builds`); `/v1/builds?hero_id=&tag=&sort_by=favorites` with `/v1/assets/build-tags` (Crowd Control, Damage, Debuff, Headshots, Healing, Melee, Mobility, Spirit, Utility, Vitality, Weapon); `/v1/analytics/hero-build-stats`; Metabot sorts finished builds into gun, spirit or vitality at 45% of souls.
- `/v1/analytics/item-permutation-stats?hero_id=12&game_mode=street_brawl&comb_size=2&min_matches=200`: `item_ids, wins, losses, matches`; 8,254 pairs for Kelvin; 32 MB compressed.
- `/v1/analytics/item-flow-stats?hero_ids=&game_mode=street_brawl&phase_count=5`: per-round nodes and edges; one call cost 10.76 GB compressed, about 10,760 of the 65,000 MB hourly budget.
- `/v1/analytics/item-stats` takes `include_item_ids` and `exclude_item_ids`.
- Headers: `ratelimit-limit: 26000`, `ratelimit-period: 60`; results cached 1 hour.
- No API call is needed for an owned-item term: the repo's round data stores each player's items per round (`Owned = [id, enhanced, from, until]`, `scripts/train/rounds/build.ts` lines 19 to 124). `scripts/train/rounds/model.ts` has hero-item, item-round, Enhanced, duel and rank-8 hero-against-enemy-item terms and no own-item-with-own-item term.

## The Dec 11 patch

- A Dec 11, 2026 holiday update is the current patch (Steam news API, appid 1422450). The repo's Held-out window starts at the same moment (`HELD_FROM`, `scripts/train/rounds/read.ts` line 11).
- Unverified: whether it changed any item, Kelvin, Infernus or Street Brawl (mobalytics patch notes HTTP 403, deadlock.wiki Update_history HTTP 404).

## How other advisors match an expert's eye

1. Show an expert tier beside the data without merging: MetaTFT, Arena Tracker, the 17lands tool.
2. Blend by hand with feedback on picks made against the advice: HearthArena.
3. Pull the win value toward a measured popularity prior with a weight: piKL, TD3+BC. The earlier test here (Eternus buy share, weight 0.1 chosen on Tune) gained 2.77 points of take agreement.
4. Bayesian Bradley-Terry with the expert's pairs as evidence: needs many pairs; about 13 labelled sets can set one or two weights at most.
5. Keep the expert's cases as pass-or-fail tests nothing is fitted to: CheckList, HearthArena's review.
6. Condition on build direction: Dota Plus, the 17lands deck-colour filter; here, an owned-item term.

Researcher's recommendation: a fitted popularity prior (high-elo kept share or Eternus buy share, weight chosen on Tune) plus an owned-item term fitted on the replay rounds, with the 13 sets as a check only: his calls follow pick share in 6 of 8, draft 9 needs the owned items, and 13 labels cannot fit more than a weight.

Sources: https://www.heartharena.com/blog/the-big-heartharena-tierlist-overhaul ; https://ghost.metatft.com/how-to-use-the-metatft-app ; https://arxiv.org/abs/2112.07544 ; https://arxiv.org/pdf/2501.02505v2 ; https://arxiv.org/pdf/1709.09676

## Earlier research: what applies and what is ruled out

Applies: the win model as a proxy with a measured prior as regulariser, weight set on Fit or Tune (`expert-signal-online-0517.md`); named calls as must-pass tests nothing is tuned toward (`draft-advisors-online.md`); win metric and high-elo agreement reported side by side, score before the round as a covariate (`win-bias-and-advisors-online-0517.md`); the kept-share bar for re-rolls (`similar-advisors-online-0517.md`).

Ruled out: tuning a weight until the named calls pass; filtering Street Brawl stats by rank (API 400); the gun-and-health duel value deciding cooldown items; a re-roll whenever no card is good (41% of sets against players' 21%); an imitation model making the re-roll call; a hard "never take" veto; normal-mode buy share where it is wrong for Street Brawl (Cultist Sacrifice bought often, rarely kept; no tier 5 rows).

Limit: the earlier residual test found the win model does not measurably underrate what Eternus players buy (+0.00046 logit per round per unit, 1.7 SE), so a prior changes calls without proven round wins.
