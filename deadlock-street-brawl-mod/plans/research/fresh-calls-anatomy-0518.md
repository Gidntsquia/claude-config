# The eight faulted fresh-draft calls of 0.5.18, term by term

Answers: which terms made 0.5.18 take Radiant Regeneration, Mercurial Magnum, Cultist Sacrifice, Heroic Aura, Dispel Magic and Witchmail against the user's calls, what the pick model, 0.5.17 and the rule call take on those sets, why draft 5 did not re-roll, the 12 unfaulted drafts, the named-calls entry format.

Researcher, Dec 16 2026, 3:35 PM ET. Scratch script and output: `/tmp/claude-1000/s/717568260078/scratchpad/anatomy/a.mts`, `b.mts`, `out1.txt` (session scratch, may be gone; the page is rebuilt by `scripts/report/loop-end.ts` `freshPage`).

W = win value; SE = bootstrap SE of the card; u = pick-model utility, p = its softmax share; kept = strong players on this hero, Fit replays.

## How the page orders its drafts

Calls changed from 0.5.17 first, then `lists.fresh(FRESH_EACH)`: the user's Infernus logged drafts 11-20 of the list and replay Kelvin sets 11-20 (seed 1). So page numbers do not split 1-10 Infernus, 11-20 Kelvin.

## Correction to EVAL.md

Draft 20: the mod takes Plated Armor and marks Mercurial Magnum close (+0.04, within the pair SE). It does not take Mercurial Magnum. The user's complaint is the close mark.

## The eight sets

| # | Hero, round, set, re-rolls left | Source | Owned | Enemies |
|---|---|---|---|---|
| 2 | Infernus r2 set 2, 1 | user log console-2026-12-08-0254.log draft 18 (mod 0.4.0) | Extra Spirit, Titanic Magazine, Spirit Shredder, Spirit Resilience | Silver, Holliday, Seven, Shiv |
| 3 | Kelvin r5 set 1, 1 | drafts-new replay, match 152256839 | Healbane, Torment Pulse, Enduring Speed, Healing Tempo, Greater Expansion, Spirit Sap, Tankbuster, Boundless Spirit, Unstoppable, Rapid Rounds, Rapid Recharge, Eternal Gift | McGinnis, Baba, Shiv, Vindicta |
| 4 | Kelvin r2 set 1, 1 | replay 153008346 | Reactive Barrier, Mystic Vulnerability, Dispel Magic | Infernus, Drifter, Venator, Paige |
| 5 | Infernus r4 set 2, 1 | user log 0254 draft 11 | Extended Magazine, Spirit Shielding, Enduring Speed, Spirit Rend, Rapid Recharge, Dispel Magic, Superior Duration, Leech (Enhanced), Escalating Exposure, Spiritual Overflow | Shiv, Paige, Mina, Ivy |
| 9 | Infernus r1 set 3, 1 | user log 0254 draft 16 | Extra Spirit, Titanic Magazine | Silver, Holliday, Seven, Shiv |
| 12 | Infernus r2 set 3, 0 | user log 0254 draft 20 | Extra Spirit, Titanic Magazine, Spirit Shredder, Spirit Resilience, Burst Fire | Silver, Holliday, Seven, Shiv |
| 14 | Kelvin r4 set 3, 0 | replay 154275350 | Guardian Ward, Greater Expansion (Enh), Spirit Lifesteal, Superior Duration, Torment Pulse, Healbane, Rapid Recharge, Slowing Bullets, Boundless Spirit, Superior Cooldown, Counterspell | Drifter, Lady Geist, Rem, Nurse Harrow |
| 20 | Kelvin r4 set 3, 0 | replay 153967686 | Weapon Shielding (Enh), Greater Expansion, Spirit Shielding, Split Shot, Escalating Exposure, Rapid Recharge, Battle Vest, Spirit Snatch (Enh), Phantom Strike, Magic Carpet (10 items; 11 expected) | Shiv, Vindicta, Infernus, Paige |

| # | Card (tier, Enh, part/bonus) | W | SE | sign | u (p) | kept on hero |
|---|---|---|---|---|---|---|
| 2 | Burst Fire t3 | 1.046 | 0.013 | + | -0.625 (0.62) | 56/146 (38%) |
| 2 | Radiant Regeneration t3 | 1.272 | 0.030 | ++ | -1.218 (0.34) | 18/60 (30%) |
| 2 | Lifestrike t3 | 0.673 | 0.091 | + | -3.275 (0.04) | 4/42 |
| 3 | Colossus t4 | 0.122 | 0.026 | ~ | -1.660 (0.02) | 2/9 |
| 3 | Juggernaut t4, uses Enduring Speed -0.19, bonus Trophy Collector +0.08 (read) | 0.235 (main 0.350) | 0.018 | + | 2.173 (0.95) | 10/26 (38%) |
| 3 | Mercurial Magnum t4 | 0.267 | 0.039 | + | -1.344 (0.03) | 1/8 (13%) |
| 4 | Quicksilver Reload t2 | 0.726 | 0.037 | + | -2.799 (0.26) | 1/1 |
| 4 | Spirit Shielding t2 | 0.803 | 0.032 | + | -2.392 (0.38) | 0/1 |
| 4 | Weapon Shielding t2 | 1.005 | 0.069 | + | -2.453 (0.36) | 0/1 |
| 5 | Burst Fire t3 | 0.476 | 0.007 | + | -1.455 (0.06) | 56/146 |
| 5 | Cultist Sacrifice t3 Enh | 0.688 | 0.061 | ++ | 1.259 (0.84) | 2/3 (any hero 55/95) |
| 5 | Transcendent Cooldown t4 | 0.355 | 0.024 | + | -0.863 (0.10) | 7/41 |
| 9 | Spirit Resilience t3 | 1.927 | 0.024 | ++ | -0.512 (0.35) | 61/157 (39%) |
| 9 | Heroic Aura t3 | 2.049 | 0.064 | +++ | -1.848 (0.09) | 2/46 (4%) |
| 9 | Toxic Bullets t3 | 1.435 | 0.023 | ++ | -0.062 (0.55) | 79/152 (52%) |
| 12 | Rapid Recharge t3 | 1.216 | 0.013 | ++ | -1.121 (0.21) | 65/166 (39%) |
| 12 | Dispel Magic t3 | 1.344 | 0.012 | ++ | -1.501 (0.14) | 48/187 (26%) |
| 12 | Spirit Rend t3, uses Spirit Shredder -1.10, bonus unread (name "") so tier-2 average of 41 items +0.83 | 1.025 (main 1.291) | 0.020 | + | 0.027 (0.65) | 56/136 (41%) |
| 14 | Siphon Bullets t4 | 0.359 | 0.028 | + | -1.953 (0.01) | 1/10 |
| 14 | Witchmail t4 | 0.648 | 0.045 | ++ | 1.240 (0.20) | 7/13 (54%) |
| 14 | Vortex Web t4 Enh | 0.639 | 0.066 | ++ | 2.643 (0.80) | 1/1 (any hero 41/95) |
| 20 | Plated Armor t4 | 0.592 | 0.042 | ++ | 0.414 (0.50) | 2/5 (40%) |
| 20 | Arctic Blast t4 | 0.458 | 0.049 | + | -0.037 (0.32) | 2/7 |
| 20 | Mercurial Magnum t4 | 0.547 | 0.060 | ++ | -0.647 (0.17) | 1/8 (13%) |

| # | Mod call (margin, close) | Re-roll: best / expected / win gain; pick gap vs keep | What was done |
|---|---|---|---|
| 2 | take Radiant Regeneration, +0.23, not close | 1.27 / 1.34 / +0.07; -0.235 vs 0.173 | user took Burst Fire |
| 3 | take Mercurial Magnum, +0.03, close with Juggernaut | 0.27 / 0.35 / +0.08; -1.767 vs 0.421 | player kept Juggernaut |
| 4 | re-roll (Weapon Shielding over Spirit Shielding +0.20) | 1.00 / 0.97 / -0.03; 0.571 vs 0.293 | player kept Quicksilver Reload |
| 5 | take Cultist Sacrifice, +0.21, not close | 0.69 / 0.72 / +0.03; -0.085 vs 0.232 | user took Cultist Sacrifice |
| 9 | take Heroic Aura, +0.12, not close | 2.05 / 1.92 / -0.13; -1.192 vs 0 | user took Spirit Resilience |
| 12 | take Dispel Magic, +0.13, not close | none left | user took Rapid Recharge |
| 14 | take Witchmail, +0.01, close with Vortex Web | none left | player kept Vortex Web |
| 20 | take Plated Armor, +0.04, close with Mercurial Magnum | none left | player kept Plated Armor |

## Which terms decided

Mod card minus user card: onHero (hero-item term times reach weight), roundsLeft (item-round plus Enhanced), versus (rank-8 enemy terms), part/bonus; then the pair SE.

- 2, Radiant Regeneration over Burst Fire, +0.226: onHero +0.268 (hero-item 0.244 against 0.158 a round, weight 3.117), roundsLeft -0.052, versus +0.010. The hero-item term decides. Pair SE 0.033 (6.9 SE).
- 3, Magnum over Juggernaut, +0.032: before the part Juggernaut leads 0.350 to 0.267. Part/bonus net -0.116 (Enduring Speed -0.19, Trophy Collector +0.08) flips it. Pair SE 0.043, so close. The part is right per vdata.
- 5, Cultist Sacrifice Enhanced over Burst Fire, +0.212: the Enhanced term is 0.663 of its 0.688 (0.418 a round times 1.585). Its hero-item term is -0.080 a round. Pair SE 0.061.
- 9, Heroic Aura over Spirit Resilience, +0.122: onHero +0.445, roundsLeft -0.825, versus +0.502 (Heroic Aura: Silver +0.197, Holliday +0.202, Seven -0.188, Shiv +0.040; Resilience: Silver -0.226, Holliday -0.117, Seven +0.067, Shiv +0.026). Without the enemy terms Resilience leads 2.177 to 1.797. Over Toxic Bullets +0.614: onHero +0.585.
- 12, Dispel Magic over Rapid Recharge, +0.128: onHero -0.169, roundsLeft +0.267 (Dispel's item-round .446/.406/.382/.284/.192 against .410/.332/.296/.198/.080), versus +0.030. The item-round term decides. Pair SE 0.018 (7 SE). Spirit Rend's main score is 1.291 (highest onHero of the three); the part/bonus net -0.267 drops it; without the net Dispel still leads by 0.053.
- 14, Witchmail over Vortex Web Enhanced, +0.009: onHero -0.111, roundsLeft +0.079, versus +0.042. Without the enemy terms Vortex leads 0.698 to 0.666. Pair SE 0.080, so close.
- 20, Plated Armor is taken. The close mark comes from pair SE 0.073 against a margin of 0.045. 0.5.17's flat 0.0386 tie did not mark it.

## Other calls on the same eight

| # | User wants | Pick model | 0.5.17 | Rule call |
|---|---|---|---|---|
| 2 | Burst Fire | Burst Fire, yes | re-roll, no | Radiant Regeneration, no |
| 3 | Juggernaut, not close | Juggernaut p 0.95, yes | Juggernaut, no tie, yes | Juggernaut, yes |
| 4 | re-roll, or Spirit/Weapon Shielding | re-roll, yes | Weapon Shielding, accepted | Weapon Shielding, accepted |
| 5 | re-roll | Cultist; no re-roll; no | Cultist, no | Cultist, no |
| 9 | Spirit Resilience or Toxic | Toxic Bullets, yes | Heroic Aura, no | Spirit Resilience, yes |
| 12 | Spirit Rend or Rapid Recharge | Spirit Rend, yes | Dispel Magic, no | Dispel Magic, no |
| 14 | Vortex Web only | Vortex Web, yes | Witchmail close with Vortex, no | Witchmail, no |
| 20 | Plated Armor only | Plated Armor, yes | Plated Armor, no tie, yes | Arctic Blast, no |

Pick model 7 of 8. 0.5.17 2 of 8 plus draft 4 accepted. Rule call 2 of 8 plus draft 4 accepted.

## Draft 5's re-roll

Blocked three ways: win gain +0.03; pick gap -0.085 against keep value 0.232 (round 4, set 2); `GOOD_SIGNS` (Cultist's sign is ++). Removing the ++ rule alone would not re-roll: the pick gap is the binding block. Players back the card: Enhanced Cultist Sacrifice kept 55 of 95 on any hero, 2 of 3 on Infernus, p 0.84. This is the user's judgement against every measured signal.

User, Dec 16 after this research: "I've changed my mind; taking enhanced cultists sacrifice is fine, though a reroll would also be acceptable there". Draft 5 is therefore accepted as called (take Cultist Sacrifice or re-roll), and 7 faulted drafts remain: 2, 3, 9, 12, 14, 20 and the alternatives of 4.

## Draft 9 and owned items

Infernus owned Extra Spirit and Titanic Magazine. `winScore(t, hero, card, round, enemies)` takes no owned items. The pick table has three owned inputs: `table.owned` (350 `o<owned id>|<card>` pair terms), the count of owned items in the card's slot, and the rule rows (synergy, upgrade, dup, pair, fit, bonus). In draft 9 the only owned pair term is Extra Spirit, -0.08 on both Spirit Resilience and Toxic Bullets, so it does not choose between them.

## Win table fields

step, tie (0.0335), cuts [0.1019, 0.1915, 0.337, 0.4837], reach [374360, 374360, 374360, 263630, 154353], items, itemRound, enhanced, hero, rank, heroVec, itemVec (`data/win-table.json`; `src/draft/core/win-table.ts:100`).

## The 12 unfaulted drafts

- 1 Infernus r4 s3, 1 left, log 0254 #12: take Spirit Burn (0.60), Crushing Fists 0.18, Refresher 0.23. User re-rolled.
- 6 Infernus r4 s3, 0 left, #13: take Juggernaut (0.81), Lightning Scroll 0.42, Glass Cannon 0.11. User took it.
- 7 Infernus r1 s1, 1 left, #14: take Extra Spirit (1.22), Spirit Strike 0.92, Extra Stamina 0.91. User took it.
- 8 Infernus r1 s2, 1 left, #15: take Titanic Magazine (1.72), Spirit Shielding 1.33, Cold Front 1.30. User took it.
- 10 Infernus r2 s1, 1 left, #17: take Spirit Shredder (1.10), Spirit Sap 0.59, Weakening Headshot 0.79. User took it.
- 11 Infernus r2 s3, 1 left, #19: re-roll (Lifestrike 0.67, Fury Trance 0.72, Tesla Bullets 0.92). User re-rolled.
- 13 Kelvin r3 s3, 0 left, match 153470921: take Escalating Exposure (1.35), Silencer 0.69, Phantom Strike 0.82. Player kept it.
- 15 Kelvin r2 s1, 1 left, 153752259: take Enduring Speed (1.01), close with Battle Vest 0.95, Weapon Shielding 0.90. Player re-rolled.
- 16 Kelvin r3 s2, 1 left, 153008346: take Rapid Recharge (0.74), Silence Wave 0.40, Tankbuster 0.68. Player kept it.
- 17 Kelvin r1 s1, 1 left, 154689288: take Extra Regen (1.10), close with Extra Charge 1.04, Extended Magazine 0.63. Player kept Extra Charge.
- 18 Kelvin r2 s2, 1 left, 153008346: take Torment Pulse (1.52), Hunter's Aura 1.37, Stamina Mastery 0.60. Player kept it.
- 19 Kelvin r2 s3, 1 left, 154704607: take Greater Expansion (1.59), Dispel Magic 1.16, Sharpshooter 0.79. Player kept Sharpshooter.
- 4 (accepted with alternatives): re-roll, or take Spirit Shielding or Weapon Shielding.

## Named-calls entry format

`{name, said, reads: {hero, enemies, cards:[{name, enhanced, bonus?}], round, choice, rerolls, owned, ownedEnhanced, seq?}, accept: string[]}`, top-level `seeds` [1..10]. `namedResults` replays `replayCall(reads, {seed})` per seed and passes only when every seed's `call` string is in `accept` ("take X", "re-roll"). The close mark is never compared, so "X only, not close with Y" needs a change to `scripts/train/named.ts` (lines 26-37).

## Kinds of error

1. Hero-item term overrating a card: draft 2 (+0.268), draft 9 partly (+0.445). Fits the earlier finding that the free hero-item part is about 20% too large.
2. The rank-8 enemy term swinging the call: draft 9 (+0.50, four times the margin), draft 14 (+0.042 against 0.009).
3. The part/bonus net: draft 3 (-0.116 flips Juggernaut), draft 12 (Spirit Rend -0.267 from an unread bonus valued at the tier average).
4. Item-round term of a generic defensive item: draft 12 (Dispel Magic +0.267).
5. Close mark too wide: drafts 3, 14, 20 (pair SEs 0.043 to 0.080).
6. Re-roll: draft 5, against the pick gap, the win gain and the ++ sign together.
7. Owned items ignored: draft 9.

No gun-against-defence class pattern. Common thread: the pick model agrees with the user in 7 of 8, the win value in 1 (draft 20, take only).

## Reads

None of the 8 is a wrong card read. Draft 12's Spirit Rend bonus name was not read; draft 20 has 10 owned items where 11 are expected (does not affect the call). Unverified: whether the owned lists in the mod 0.4.0 log were read in full.

## Earlier conclusions these contradict

- "Count B less P on held cards": draft 3 is a regression it caused.
- "Kept-card agreement and pick share are no longer the score of the call": the pick model is right in 7 of 8.
- The enemy term is small on average (+0.001): decisive in drafts 9 and 14.
- Close margins from bootstrap SE: the user rejects the close marks in 3, 14 and 20.
