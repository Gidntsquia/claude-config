# Research for 0.5.7: item picks (2026-12-09, about 12:10 am ET)

## Status at 0.5.6

- 0.5.6 was built 2026-12-08 11:18 pm ET (`plans/WORKER_NOTES.md`, section 0.5.6). The user then played one match on Solomon (hero id 85).
- Its log is `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log` (1,421,907 bytes, last written 12:00 am ET Dec 9): one `SBH start`, version 0.5.6, 18 drafts, 15 picks. It is not yet copied into `logs/`.

## The 0.5.6 Solomon match

- Bonus item: worked. Two `SBH bonusask` lines, both `why: "read"`: draft 7 Debuff Reducer 176 ms, draft 18 Cold Front 125 ms.
- Ability marks, round 2: `want` lists are `["1:3"]` four times, `["4:2","3:2","2:2"]` once, `[]` once. Mark costs and the budget are not logged, so the 6-point budget cannot be checked from the log.
- `Enhanced beats`: 0 lines. `SBH draft` lines carry scores and grades but no breakdown rows and no re-roll gain, so the log cannot say which rows decided a call.
- No error lines from the mod's scripts.
- Outside drafts: about 3.8 ticks/s and 0.3 to 1.2 ms/s (`SBH perf` hiddenTicks/hiddenMs/hiddenS: 448/138/118.7, 598/51/157.8, 827/142/219.1, 508/104/134.4). The round-1 draft had maxMs 510.

Drafts where the user did not follow the call:

| Draft | Cards and scores | Call | User did |
| --- | --- | --- | --- |
| 3 | Mercurial Magnum 3.22, Spirit Resilience 2.77, Alchemical Fire 2.2 | Mercurial Magnum | re-rolled |
| 7 | Headhunter 2.2, Infuser enhanced 3.54, Greater Expansion 2.97 | Infuser | re-rolled |
| 11 | Lightning Scroll 2.84, Escalating Exposure 3.36, Magic Carpet 3.45 | Magic Carpet | Escalating Exposure (gap 0.09) |
| 14 | Divine Barrier 3.24, Mystic Reverb 3.31, Scourge 3.34 | Scourge | Mystic Reverb (gap 0.03) |
| 15 | Prism Blast 4.05, Mercurial Magnum 3.28, Vortex Web 2.91 | re-roll | Prism Blast |
| 16 | Siphon Bullets 3.19, Witchmail 3.31, Vampiric Burst enhanced 3.35 | Vampiric Burst | re-rolled |
| 18 | Indomitable 3.12, Infuser 3.22, Silencer 3.10 | Infuser | Indomitable (gap 0.10) |

## Vampiric Burst on Solomon

Rows from `vendor/app/public/data/analytics/brawl/85.json` (Solomon: 81,875 matches, rank 29 of 45; Infernus 133,369; Paige 170,415). Solomon's item mean, weighted by matches: 54.0%.

| Item | All rows | Enhanced only | Plain |
| --- | --- | --- | --- |
| Vampiric Burst | 329 of 689, 47.7%, picked in 0.84% of matches | 73 of 150, 48.7% | 257 of 540, 47.6% |
| Siphon Bullets | 856 of 1808, 47.3%, pick 2.2% | 133 of 300 | 723 of 1508 |
| Witchmail | 3424 of 6727, 50.9%, pick 8.2% | 455 of 861 | 2971 of 5868 |

- Vampiric Burst has the lowest tier-4 pick rate on Solomon (44th of 44). Over all heroes the enhanced copy wins 50.3% of 35,851.
- Why it scored on top: the engine shrinks its win rate to 52.0% (toward the hero mean, K = max(200, 5% of the tier's most-picked count), `engine.ts:121, 44, 207`), then multiplies the lift by pick share 0.023, giving a win term of -0.004. The negative signal vanishes; tier (+3) and the enhanced bonus decide.
- The `Enhanced beats` rule did not fire: 150 enhanced-only matches is under `ENHANCED_WINS_MIN` 200 (`core.ts:79, 478`), and that rule uses raw rates with no shrinkage.
- Tested on the shipped rows: prior = hero mean plus the item's all-hero lift = 53.4%; with K = 500 the shrunk rate is 50.1%, 3.9 points under the hero mean. The 80% lower bound is 45.3%.

## Score formula in 0.5.6

- Engine base (`vendor/app/src/brawl/engine.ts:243-248`): popularity x sqrt(pop) + winLift + 0.3 x kit + 1.0 x (tier - 1). Weights at `engine.ts:24-35`: counter 0.5, synergy 0.5, upgrade 0.15, enhanced 0.6, enhancedCarry 0.15, enhanced800 0.9.
- `src/draft/core.ts`: popularity 0.2 (line 17); `UNBACKED_SHARE` 0.75 (25, 61); build fit 0.25 (72, 457); bonus item (465); `Enhanced beats` adds (mine - theirs) x 10 on raw rates (470-505).
- Kit term (`vendor/app/src/brawl/kit.ts:57-88`, `engine.ts:170-172`): from ability scaling counts and hero growth, 0 to 1 x 0.3. No match data feeds it.
- Re-roll (`engine.ts:663-722`, `core.ts:518-522`): gain = expected best card of a fresh draw minus the current best; fires when gain > 0 and above the value of holding the re-roll. Sound in shape; an overrated card raises the current best and blocks the call.
- Replay of the user's picks is committed: `scripts/report.ts:159-176`, section "Picks that differed from the advice".
- Data: per-hero files hold `item_stats`, `enhanced_stats` (only, plain, pooled), pairs, ability orders, `vs` rows; no per-round rows. `scripts/train/fetch.ts:11` pulls `/v1/matches/metadata?include_player_items=true&game_mode=street_brawl`.

## Best practices found online

- Rank by win rate against a baseline, not the raw rate: 17Lands' "improvement when drawn", Deadlock Labs' distance from the mean (https://mtgazone.com/17lands-in-defense-of-the-data/, https://deadlocklabs.gg/about/).
- Rarely picked options look too good; MetaTFT adjusts them down.
- Empirical-Bayes shrinkage, (wins + a) / (games + a + b), with the prior from the item's all-hero rate (partial pooling), predicts better than raw averages (https://doi.org/10.1214/07-aoas138). A Wilson lower bound pulls toward 0 and suits only a "not enough data" rule (https://www.evanmiller.org/how-not-to-sort-by-average-rating.html).
- Show when a call is uncertain and tie the reasons to the inputs, such as sample size and "close call" (https://pair.withgoogle.com/chapter/explainability-trust/).
- Panorama mods break when a patch renames a panel; look panels up defensively and show nothing when one is missing (https://www.exitlag.com/blog/deadlock-fatal-error-unable-to-find-child/).
- Not found within budget: 17Lands' minimum sample, what Dota and LoL advisors publish, GameBanana packaging rules, any Valve statement on data overlays.
