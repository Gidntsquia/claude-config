# Infernus and Kelvin: Rapid Recharge, Superior Cooldown, Toxic Bullets, and the Street Brawl deal rules (online, 0.5.17)

Answers: do current stats back taking Rapid Recharge or Superior Cooldown on Infernus and Kelvin and re-rolling past Toxic Bullets on Kelvin, what those items do, published Street Brawl draft rules and tiers, can a set mix 800 and 6400 items, does a gun-and-health value see cooldown items.

Online researcher pass of 2026-12-16, 9:12 to 9:15 AM ET. Scratch API answers: `/tmp/claude-1000/s/975846445388/scratchpad/group-f/`.

## The items

- Rapid Recharge: tier 3, 3,200 souls, Spirit, built from Extra Charge (tier 1). Base then Enhanced: +2 then +4 ability charges, +30% then +35% faster time between charges, +14% then +29% cooldown reduction for charged abilities, +14 then +34 spirit power for charged abilities.
- Superior Cooldown: tier 3, 3,200, Spirit, built from Compress Cooldown (tier 2), builds into Transcendent Cooldown (tier 4). +20% then +30% ability cooldown reduction, +4 then +10 out-of-combat regen.
- Toxic Bullets: tier 3, 3,200, Weapon, no upgrade path. Bleed of 1.9 then 2.6 % max HP per second plus 0.006 times spirit power, built up by bullets; -40% then -70% healing on the target.
- Extra Regen: tier 1, 800, Vitality, builds into nothing (wiki history, Oct 30, 2026: "No longer builds into Healing Booster"; no item in the assets API lists `upgrade_endurance` as a component). Enhanced gives +11.5 regen.
- Each item keeps one id whether Enhanced or not. The API's item-stats endpoint takes `game_mode=street_brawl` and `enhanced_items=include|exclude|only`.
- Sources: `curl https://api.deadlock-api.com/v1/assets/items/by-type/upgrade`; https://deadlock.wiki/Rapid_Recharge, /Superior_Cooldown, /Toxic_Bullets, /Extra_Regen; `https://api.deadlock-api.com/openapi.json`.

## The heroes' abilities

- Infernus: Napalm 25 s cooldown, 1 charge (first upgrade +1 charge); Flame Dash 38 s, 2 charges at its T3 upgrade; Concussive Combustion 190 s; Afterburn passive. Rapid Recharge acts on Napalm, and on Flame Dash once T3 is taken; Superior Cooldown on all three actives. (`/v1/assets/items/by-hero-id/1`; https://deadlock.wiki/Infernus)
- Kelvin: Frost Grenade 30 s, 2 charges (the one charged ability); Arctic Beam 29 s; Ice Path 50 s; Frozen Shelter 190 s. (`/v1/assets/items/by-hero-id/12`)
- Offer chance to Infernus in Street Brawl (wiki groups): Rapid Recharge High, Toxic Bullets High, Superior Cooldown Low, Extra Regen Low.

## Item statistics, last 30 days (deadlock-api `v1/analytics/item-stats`)

| Hero, mode | Item | Player-matches | Wins | Rank by buys among 46 tier-3 |
| --- | --- | --- | --- | --- |
| Infernus, standard (baseline 50.2%) | Toxic Bullets | 1,920,260 | 49.3% | 2 |
| | Rapid Recharge | 906,815 | 50.9% | 4 |
| | Superior Cooldown | 75,730 | 52.4% | 14 |
| Infernus, Street Brawl (baseline 51.0%) | Toxic Bullets | 268,004 | 50.8% | 1 |
| | Rapid Recharge | 205,943 | 51.8% | 5 |
| | Superior Cooldown | 64,594 | 49.3% | 9 |
| Kelvin, standard (baseline 54.5%) | Rapid Recharge | 740,936 | 54.4% | 1 |
| | Superior Cooldown | 703,081 | 55.6% | 2 |
| | Toxic Bullets | 1,837 | 42.5% | 32 |
| Kelvin, Street Brawl (baseline 51.0%) | Rapid Recharge | 112,704 | 50.5% | 2 |
| | Superior Cooldown | 101,684 | 50.9% | 4 |
| | Toxic Bullets | 6,773 | 44.0% | 25 |

Enhanced picks only, Street Brawl: Infernus Rapid Recharge 26,464 at 53.3%, Toxic Bullets 22,723 at 51.0%, Superior Cooldown 8,385 at 48.8%. Kelvin Rapid Recharge 12,463 at 52.7%, Superior Cooldown 11,323 at 52.3%, Toxic Bullets 1,100 at 44.7%.

deadlocktiers.com (daily from deadlock-api, 30 days of Street Brawl): Kelvin's most bought are Rapid Recharge (59% of games, 50.6%) and Superior Cooldown (53%, 50.9%); Toxic Bullets is on neither list. Infernus's most bought are Toxic Bullets (56%, 50.8%), Superior Duration, Burst Fire, Rapid Recharge (43%, 51.8%); Superior Cooldown is on neither list. https://deadlocktiers.com/street-brawl/builds/

These are raw pick and win rates: player skill and the rest of the build are not controlled.

## Do sources side with the user or the mod

- Example 9 (Kelvin, mod took Toxic Bullets): with the user. Toxic Bullets is rarely bought on Kelvin and wins 44.0%, about 7 points under his baseline. Whether a re-roll beats the other two cards depends on those cards.
- Example 7 (Kelvin, mod re-rolled; user: take Rapid Recharge or Superior Cooldown): with the user on pick rate (his two most bought); near neutral on win rate plain, +1.5 Enhanced. Medium strength.
- Example 3 (Infernus, mod re-rolled; user: take Enhanced Rapid Recharge): with the user. Enhanced Rapid Recharge is 53.3% over 26,464 rows against a 51.0% baseline, the largest gain among the items checked.
- Superior Cooldown on Infernus is not backed: Low offer chance, below baseline in Street Brawl.
- No source calls any of these items "core". No guide, forum post or strong-player advice on these exact calls was found.

## Published Street Brawl draft rules

- Each round brings 3 sets of 3 items. Tiers by round: R1 tiers 1 to 3; R2 tiers 2 and 3; R3 tiers 2 to 4; R4 tiers 3 and 4 with a chance of tier 5; R5 tier 4 with a chance of tier 5. One re-roll of a set each round; random-hero players get one more in rounds 1 to 3. "Using a re-roll will drop items of similar tier and rarity." Enhanced means "improved numerical stats". "If an offered item upgrades from one you already chose, … another item of a lower tier as a bonus." Draft time 50 s. Nov 24, 2026: hero item lists update from popular items. The page does not say whether one set can mix tiers. https://deadlock.wiki/Street_Brawl
- 2026 draft changes: random-hero bonus re-roll (Jan 30), round 3 added (Feb 4), "Increased item randomness a bit" (Jun 30), corrupted item after round 5 added (Sep 29) and removed (Oct 4). None found for December 2026. https://deadlock.wiki/Street_Brawl/Update_history
- Street Brawl only: Frost Grenade and Flame Dash lost 15% radius (Mar 30, 2026 by the update history; a search summary said Apr 30).
- Local cross-check: `scripts/build/deal-rules.ts` reads one normal tier and one rare tier per set; `plans/research/scoring-0-5-8.md` lines 37 to 54 give the sets by round and record that a re-roll keeps each slot's rare and Enhanced status.

## Can an 800 item share a set with two 6400 items

No, on everything published and in the game data: the only set with tier 1 is round 1 set 1, whose cards are tier 1 or 2. Extra Regen is a component of nothing since Oct 30, 2026, so it cannot be the component-style bonus of a 6400 card. Caveat: which item the bonus rule hands out is not documented (see `replay-low-card-0517.md`, which reads the low card as a bonus item of any lower tier from purchase evidence; the two readings are reconciled by the follow-up pass).

Researcher's recommendation: a check that every card in a set reads as tier N or N+1 for the set's rule.

## Does a gun-and-health value see a cooldown or charge item

Hardly: Rapid Recharge and Superior Cooldown give no weapon stats; their only non-ability stats are Superior Cooldown's out-of-combat regen and Rapid Recharge's spirit power for charged abilities. A duel value from gun DPS and effective health gives them about zero. Toxic Bullets is the reverse: its bleed builds from bullets, so a gun-based value counts it even on Kelvin, where it wins 44%. No source puts a number on the split; this follows from the item texts.

Researcher's recommendation: do not let the duel value decide cooldown or charge items.

## Not verified

- Blitz.gg Street Brawl pages for Kelvin and Infernus: `WebFetch https://app.blitz.gg/deadlock/heroes/kelvin/street-brawl` and `/infernus/street-brawl` returned HTTP 403.
- Mobalytics Street Brawl tier list: `WebFetch https://mobalytics.gg/deadlock/tier-list/street-brawl` returned HTTP 403 (a snippet says it calls Kelvin's cooldowns too long for a round).
- `curl https://assets.deadlock-api.com/v2/items/by-type/upgrade`: could not resolve host; `https://api.deadlock-api.com/v1/assets/` answered instead.
- Reddit or strong-player advice on re-roll timing: no results. Guide snippets disagree (one says re-roll every round, another says save it for rounds 4 and 5): https://senseos.gg/guides/deadlock/street-brawl/, https://deadlockhandbook.com/modes/street-brawl/
- Which lower-tier item the bonus rule hands out: the wiki sentence does not say.
