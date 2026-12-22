# The 0.5.19 fresh page: the five drafts the user named and the 15 he did not

Answers: why 0.5.19 took Magic Carpet on fresh draft 8 and did not re-roll, which number stopped it, what other calls take there, do drafts 9, 14, 17, 19 already meet the user's words, how often strong players re-roll round-5 set-1 sets, the 15 unfaulted drafts with sources, how a page set is rebuilt.

Researched Dec 16, 2026, 4:44 PM ET, by rebuilding all 20 sets from `data/shown-sets.json` (entries with `on` = "the 0.5.19 fresh page") through `draftLists(...).rest` and `replayCall`. Every rebuilt call, value and sign matched the page. w = win value, u = absolute pick utility, p = its softmax share; band = 0.074 x (6 - round).

User's words on the page: "8 should be reroll, 9 could be either boundless spirit or spiritual overflow (also 9 doesn't show me what the bonus item is), 14 Colossus or greater expansion are good, 17 superior cooldown or bullet resilience would be acceptable, and 19 either taking cloak of opportunity or rerolling would be fine".

## The five sets

| Draft | Hero, round, set, re-rolls left | Source | Cards | Mod's call | Meets his words |
|---|---|---|---|---|---|
| 8 | Infernus r5 s1, 1 left | console-2026-12-08-0254.log draft 28 (mod 0.4.0) | Magic Carpet, Spellslinger, Glass Cannon | take Magic Carpet | no (he wants re-roll) |
| 9 | Infernus r5 s1, 0 left | same log, draft 29 (the set dealt after he re-rolled draft 8) | Siphon Bullets, Boundless Spirit (uses up Extra Spirit, bonus name not read), Spiritual Overflow | take Spiritual Overflow | yes |
| 14 | Kelvin r2 s2, 1 left | match 154659723 | Rapid Recharge (uses up Extra Charge, bonus Extra Spirit), Colossus, Greater Expansion | take Greater Expansion | yes |
| 17 | Kelvin r3 s2, 0 left | match 154765860 | Superior Cooldown, Bullet Resilience, Escalating Resilience | take Superior Cooldown | yes |
| 19 | Kelvin r4 s3, 1 left | match 153470921 | Spirit Burn, Glass Cannon, Cloak of Opportunity | take Cloak of Opportunity | yes |

Owned items and enemies:
- 8 and 9: owned Extra Spirit, Titanic Magazine, Swift Striker (Enh), Healbane, Spirit Resilience, Burst Fire, Rapid Recharge, Spirit Rend, Toxic Bullets, Escalating Exposure, Spellbreaker, Mercurial Magnum; enemies Silver, Holliday, Seven, Shiv.
- 14: owned Extra Charge, Torment Pulse, Hollow Point, Battle Vest; enemies Victor, Graves, Solomon, Rem.
- 17: owned Headhunter, Hollow Point, Sprint Boots, Tankbuster (Enh), Rapid Recharge (Enh), Greater Expansion, Swift Striker; enemies McGinnis, Shiv, Venator, Lash.
- 19: owned Rebuttal, Greater Expansion, Rapid Recharge, Leech, Superior Duration (Enh), Suppressor, Intensifying Magazine, Superior Cooldown, Escalating Exposure, Bullet Resilience, Torment Pulse (Enh); enemies Mina, Billy, Bebop, Paradox.

Card values as shown:
- 8: Magic Carpet A + w 0.33, pick -1.14. Spellslinger A + w 0.24, pick 0.00, Behind on win value. Glass Cannon D - w 0.00, pick -1.37, Behind on win value. In the log the user re-rolled this set.
- 9: Siphon Bullets A + w 0.34, pick -0.67. Boundless Spirit A + w 0.20, pick 0.00, Behind on win value. Spiritual Overflow A ++ w 0.40, pick -0.13.
- 14: Rapid Recharge A ++ w 1.06, pick 0.00, Behind. Colossus A ++ w 1.15, pick -1.20, Behind. Greater Expansion S +++ w 1.69, pick -0.66. The player kept Rapid Recharge.
- 17: Superior Cooldown B + w 0.69, pick 0.00. Bullet Resilience A ++ w 0.85, pick -1.77, inside the band. Escalating Resilience C + w 0.42, pick -3.22, Behind. The player kept Superior Cooldown.
- 19: Spirit Burn A ++ w 0.72, pick -2.08. Glass Cannon B ~ w 0.25, pick -7.71, Behind. Cloak of Opportunity S +++ w 0.82, pick 0.00. The player kept Cloak.

## Why draft 8 did not re-roll

The re-roll rule decided it, not the take rule.

- Pick gap +0.148 at seed 0; 0.118 to 0.225 over seeds 1 to 10.
- Keep value for round 5, set 1: 0.421 (`data/fit-table.json` keep row 5 = [0.4208, 0.2468]). It is what holding the re-roll for set 2 or 3 is worth (`keepValues`, `scripts/train/fit-tables.ts:116-126`).
- The pick gap is about 0.27 short of the keep value. All ten seeds call "take Magic Carpet".
- The `GOOD_SIGNS` block did not act: the best win-value card, Magic Carpet, has sign `+`.
- Win value: best 0.325, expected best after a re-roll 0.352, a gain of +0.027.
- Absolute u: Magic Carpet -1.365 (p 0.20), Spellslinger -0.227 (p 0.63), Glass Cannon -1.594 (p 0.16). Spellslinger is behind on win value by 0.084 against a band of 0.074.

What other calls do on draft 8:

| Call | Draft 8 |
|---|---|
| 0.5.19 | take Magic Carpet |
| pure win value / 0.5.18 (same re-roll rule) | take Magic Carpet |
| pure pick model | take Spellslinger |
| rule call | take Magic Carpet |

None re-rolls. No take rule can meet his call; the binding number is the keep value 0.42.

## Draft 19's re-roll numbers

Pick gap +0.348 at seed 0 (0.235 to 0.376 over seeds); keep value 0 (set 3); win gain +0.337. Only the `GOOD_SIGNS` block (Cloak's `+++`) stops a re-roll: without it the mod re-rolls on all 10 seeds, which he also accepts.

## Other calls on the five

| Call | Accepted | Misses |
|---|---|---|
| 0.5.19 | 4 of 5 | 8 |
| win value / 0.5.18 | 4 of 5 | 8 (17 passes with Bullet Resilience) |
| pure pick model | 3 of 5 | 8; 14 takes Rapid Recharge |
| rule call | 3 of 5 | 8; 19 takes Spirit Burn |

No close mark on any of the five. Draft 9: Boundless Spirit is behind on win value though the pick model ranks it first. Draft 17: Bullet Resilience is in the band but its u gap 1.77 is above the set-1 keep value 0.31.

## What strong players do on sets like draft 8

- Round 5, set 1 in the Fit replay sets: 335 qualifying rows, all with a re-roll left, 0 re-rolled. Infernus: 12, 0 re-rolled.
- Round 4, set 1: 559 rows, 0 re-rolled. Round 3, set 1: 13 of 818. Round 5, set 2: 274 of 2,513 (about 11%).
- By best pick utility at round 5, set 1: no group re-rolls; best u below 0 has 12 sets, the bin around draft 8's -0.23 has 8.
- Unverified: whether replays miss set-1 re-rolls (set-1 rows are about a seventh as many as set-2 rows; 3 set-1 re-rolls are recorded at round 1, so they can be captured).

Kept share in Fit kept sets:

| Card | Infernus, all rounds | Infernus, round 5 | Any hero |
|---|---|---|---|
| Magic Carpet | 1 of 22 | 0 of 5 | 157 of 791 (20%) |
| Spellslinger | 13 of 42 (31%) | 4 of 14 | 391 of 1,214 (32%) |
| Glass Cannon | 6 of 37 | 3 of 12 | 287 of 1,157 (25%) |

Magic Carpet tops win value but is the least kept card on Infernus. Players' behaviour and the keep value do not back a re-roll here: draft 8 as "re-roll" is the user's judgement against the data.

## The 15 unfaulted drafts

"draft n" is console-2026-12-08-0254.log draft n.

| Draft | Hero, round, set, left | Source | 0.5.19's call | What the player did |
|---|---|---|---|---|
| 1 | Infernus r3 s1, 1 | draft 21 | take Swift Striker (Enh) | took it |
| 2 | Infernus r3 s2, 1 | draft 22 | take Spirit Rend (bonus name not read) | took it |
| 3 | Infernus r3 s3, 1 | draft 23 | take Leech | re-rolled |
| 4 | Infernus r3 s3, 0 | draft 24 | take Escalating Exposure | took it |
| 5 | Infernus r4 s1, 1 | draft 25 | take Spellbreaker | took it |
| 6 | Infernus r4 s2, 1 | draft 26 | take Toxic Bullets | took it |
| 7 | Infernus r4 s3, 1 | draft 27 | take Mercurial Magnum | took it |
| 10 | Infernus r5 s2, 0 | draft 30 | take Spirit Burn (Enh) | took it |
| 11 | Kelvin r4 s2, 1 | match 153008346 | take Superior Cooldown, close with Tankbuster | kept Superior Cooldown |
| 12 | Kelvin r3 s3, 1 | match 153008346 | take Indomitable (bonus Swift Striker) | kept |
| 13 | Kelvin r3 s2, 1 | match 152892172 | take Superior Duration | kept Radiant Regeneration |
| 15 | Kelvin r3 s2, 1 | match 154184716 | take Rapid Recharge (Enh) | kept |
| 16 | Kelvin r5 s3, 0 | match 153410758 | take Spirit Burn | kept |
| 18 | Kelvin r2 s2, 1 | match 153470921 | take Leech | kept |
| 20 | Kelvin r2 s2, 0 | match 153752259 | take Superior Cooldown | kept |

Every call on the page is a take. No card is unread.

## How a page set is rebuilt

`freshPage` in `scripts/report/loop-end.ts:33-41,133-158` (with `scripts/report/judged-drafts.ts:67-121`) calls `factsOf()` and `draftLists(f.g).rest`. Each `data/shown-sets.json` `sets[]` entry has `on` ("the 0.5.19 fresh page"), `source` ("console-2026-12-08-0254.log draft 28" or "match 153470921"), `hero` (1 or 12), `round`, `set` (1 to 3, equal to `reads.choice`) and `cards` (names). To rebuild a set, match source, round, set and cards against `rest.logged` or `rest.replayed`; all 20 rebuild now.
