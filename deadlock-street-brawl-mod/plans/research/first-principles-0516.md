# Valuing items and ability points from the game's own numbers

Answers: which item, hero and ability numbers are on disk, what Enhanced changes, Street Brawl gold and ability point rules, how many items are more than stats, public Deadlock damage calculators and formulas, which first-principles approaches exist and where each fails, ability order from numbers.

Researched Dec 15, 11:03 to 11:17 PM ET.

## Game data on disk

- `extracted/vdata/scripts/`: `abilities.vdata` (8,260,734 bytes: every hero ability, weapon and item, 251 `upgrade_*` blocks), `heroes.vdata` (1,567,428), `generic_data.vdata` (47,868). No separate items file.
- `vendor/app/public/data/`: `items.json` (250 items: cost, tier, slot, `is_active_item`, tooltip sections, `properties` with numbers), `abilities.json` (231 abilities, 176 with T1 to T3 upgrade deltas), `heroes.json` (44 heroes with starting stats and level-ups).
- The app's engine has no DPS, effective-health or damage formula; `kit.ts` gives each stat a hand-set relevance weight.
- `scripts/build/vdata-text.ts` and `kv3/` read KV3; no build script reads item stats today.

## Examples of what the fields hold

- Greater Expansion (tier 3, 3,200): range +30%, radius +30%, spirit resist 10; Street Brawl overrides 25/25/16/16 (`m_strStreetBrawlValue`).
- Spirit Burn (tier 4, 6,400): proc numbers only (threshold 500 damage in 5 s, 24 DPS, 50 explosion, -70% heal, 20 s immunity).
- Solomon: health 740 in vdata (780 in the JSON); weapon 26 damage, 0.5 s cycle, clip 8, reload 3.0 s, falloff 787 to 1800 units, crit 1.65; +0.42 damage and +40 health a level.
- Spirit scaling is in vdata only (`m_subclassScaleFunction`, `m_flStatScale`, `m_flStreetBrawlStatScale`); `abilities.json` dropped it.

## Street Brawl rules in the files

- `generic_data.vdata:1987-2070`: gold per round 5600/7400/9400/11600/14600; ability points per round 6/6/5/5/10 (pills cost 1/2/5; 32 points buy all 12); 1 re-roll a round; 3-minute rounds; score to win 3; ultimate from round 1. 4v4, 3 sets of 3 cards a round.
- Tier costs: 800, 1600, 3200, 6400.
- deadlock.wiki/Street_Brawl (11:15 PM ET): ability and item range and radius -10%, base healing times 2.

## What Enhanced does

- Most likely the item plus its own `m_vecPropertyUpgrades` stat deltas: 179 of 251 item blocks carry them (Extended Magazine clip +30%). deadlock.wiki Module:Enhanced renders "base value plus get_property_upgrade" (11:17 PM ET).
- `items.json` does not carry these deltas; the mod values Enhanced as a fitted constant.

## Items that are more than stats

- 173 draftable items: tier 1 23, tier 2 43, tier 3 46, tier 4 44, tier 5 17.
- 18 are stat-only; 155 (90%) have a passive, active or conditional section; 50 are actives.
- By keyword (overlapping): movement or stamina 54, slow 22, stun or immobilize 13, silence or disarm 12, anti-heal 6.

## Public calculators

- Deadlock Data Explorer, `https://deadlock-numbers.vercel.app` (source `github.com/mattiapearl/deadlock-numbers`, no licence): gun DPS, burst, sustained damage, TTK for heroes and signature abilities; no item procs, no effective HP.
- `sh0drun/deadlock-build-calculator` (no licence): DPS from hero stats plus item bonuses.
- `ktarrant/deadlock_calculator` (GPL-3.0): reads the wiki's ability card data.
- Unverified: alayton's build calculator named by PC Gamer (WebFetch of the article was cut off before the name).

## Formulas

- Resists stack multiplicatively; shred combines the same way and is subtracted; no cap (`https://deadlock.wiki/Bullet_Resist`, 11:16 PM ET).
- DPS = shots per second times bullet damage times bullets per shot (`https://deadlock.wiki/Damage_per_second`).
- Spirit damage = base + spirit power times scale.
- Unverified: lifesteal, cooldown-reduction stacking, fire-rate bonus and headshot formulas (WebFetch `https://deadlock.wiki/Damage` returned links only; `https://deadlock.wiki/Damage_resistance` returned 404).

## Combat stats for calibration

- Replays as read today: draft sets and purchases only.
- deadlock-api `/v1/matches/metadata` can include per-player damage, damage taken, healing, mitigated damage, shots hit, crits, kills, deaths, net worth and a damage matrix. Not probed for Street Brawl in this pass.

## Approaches

1. Closed-form combat model (gun DPS, spirit burst per cooldown, effective HP, sustain; score = enemy time-to-kill against own survival). Inputs on disk; blind to 90% of items' effects and to aim and position.
2. Duel or team-fight simulator. Needs every proc and ability scripted plus behaviour.
3. Item stat features as inputs to the existing logit, in place of one constant per card. Generalises across items and Enhanced copies; fails where effects are not stats.
4. Gold efficiency. Misses actives and passives; in Street Brawl it reduces to stat value per tier.
5. Hybrid: the stat model as a prior, corrected by match results.

The pass recommended 3 built with 1's deltas as features: about 2 kB shipped (6 small features times 173 items times 2), a few multiply-adds per card in the game.

## Can it find what top players miss

- Only along the dimensions the model captures.
- AlphaStar found build orders professionals had not tried, but learned from outcomes, not stats.
- SimulationCraft is trusted for gear choice, has no published error against real logs, and guides warn it misleads on movement-heavy fights.
- LoL gold efficiency misjudges items with actives.
- Agreement with top players cannot validate an "overlooked" pick; only outcomes can, and item win rates spread about 1.7 points.

## Ability orders

- Today: the most common full 12-point high-elo order per hero (`data/ability-orders.json`, built by `scripts/train/ability-orders.ts`, played by `orderPlan` in `src/draft/core/pip-plan.ts:60`).
- `ability-order-0513.md`: win-rate-based orders are noise or match-length bias.
- From numbers: greedy value per pill cost, or a search over round bundles (12 pills, 5 rounds). Most upgrades are utility (Setup Bishop: move distance, slow, pieces), so a damage-only value misranks.
- Validation: compare by round prefix on replays that followed one order or the other (about 2,640 full Solomon orders in `qual-meta`).
