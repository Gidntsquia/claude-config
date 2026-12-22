# Simulating Street Brawl with our own combat model

Answers: can we write our own cheap Street Brawl fight simulator from the game files, how machine-readable are item and ability effects, what real fight data can check a simulator, what did SimulationCraft, Bob's Buddy and other simulators achieve, how fast and how costly would it be.

Researched Dec 15, 11:20 to 11:23 PM ET. Scripts: `/tmp/claude-1000/s/831614529206/scratchpad/sim/` (`v.mjs`, `w.mjs`, `m.mjs`, `bench.mjs`); saved match metadata `/tmp/claude-1000/s/831614529206/scratchpad/sim/api/m.json`. No tracked file changed.

## What the game files hold

- `extracted/vdata/scripts/abilities.vdata`: 850 top-level blocks, 251 `upgrade_*`. An item effect is numbers plus the name of a C++ class; the behaviour (trigger, stacking) is not in the file.
- Items: 109 top-level classes, 222 nested `_class` names, 208 of them `modifier_*`. Non-items: 401 top-level classes, 538 nested, 475 `modifier_*`. Together 669 distinct modifier classes, 14 shared.
- Examples: `upgrade_clip_size` (`BonusClipSizePercent=30`, `BaseAttackDamagePercent=8`, `modifier_intrinsic_base`: the property list is the whole effect); `upgrade_spirit_burn` (`DamageThreshold=500` over 5 s, `ExplosionDamage=50`, `DPS=24`, heal penalties -70); `upgrade_slowing_tech` (`SlowPercent=12`, `SlowDuration=2`, `modifier_slowing_tech_proc`); `upgrade_vampire` (`BulletLifestealPercent=15`, `BonusHealth=90`); `upgrade_sprint_booster` (`BonusSprintSpeed=2.0m`).
- Heroes: 68 hero blocks (unreleased included), 265 distinct signature abilities, 261 found, 257 classes, 7,199 property keys. By property name: damage 202, slow 112, heal 87, stun 28, silence or disarm 13, summon 13.
- Street Brawl overrides: `m_strStreetBrawlValue` 45 times, `m_strStreetBrawlBonus` 22, `m_flStreetBrawlStatScale` 12.
- Unverified: internal names of Slowing Hex and Knockdown (searches returned only hero abilities).

## Round rules (`generic_data.vdata:1987-2270`)

- Respawn 25/25/30/30/30 s; overtime increase 25/25/25/25/30; round length 3 min each; objective health 1800/3200/4600/6000/7400 (`m_nTier2BonusHealth` 4000, `m_nComebackBonusHealth` 1200); score to win 3; `m_flScoringTime` 6; trooper timer 18/18/15/15/15; buy grace 60 s; ultimate unlocks round 1.
- A round is decided by an objective with health and by respawns, not a team wipe. Real rounds in match 154580163 lasted 259, 111, 80 and 169 s.
- Unverified: map name, arena geometry, the meaning of `m_flScoringTime`. `extracted/` holds no map files; the wiki page was not fetched (budget).

## Real fight data a simulator can be checked against

`https://api.deadlock-api.com/v1/matches/154580163/metadata` (200, 397,903 bytes, `game_mode` 4):

- `street_brawl_rounds`: duration and winning team per round.
- `damage_matrix`: per dealer, per source (60 to 75 per player), per target, cumulative at 180/360/540/720/824 s (fixed times, not round ends). `source_details`: 258 names (weapon, crits, each ability, items, crowd-control entries).
- `match_paths`: x, y, health, `combat_type`, `move_type` per player each second. `death_details`: killer, positions, `time_to_kill_s`.
- `players[].stats` every 180 s: damage, damage taken, healing, shots hit and missed, crits, mitigated, `weapon_power`, `tech_power`, `max_health`. Item buys with `game_time_s`.
- `ability_stats` empty; `average_badge` 0.

## The bar a simulator must clear

- `vendor/app/public/data/analytics/brawl/1.json`: 172 item rows, median 4,828 matches; win-rate SE 0.72 points against a 1.7-point spread, so rates are about 85% reliable (and confounded).
- A simulator's item ranking would need a correlation of about 0.30 with real win rates inside one hero-tier group to show at p<0.05; pooled, about 0.023.
- Reference points (`scoring-0-5-8.md`, M6 Spearman): pick count 0.379, shrunk win rate 0.637.

## Similar projects

1. Bob's Buddy (Hearthstone Battlegrounds): combat only, no player choices; 10,000 sims per board; terminal failure rate 0.005% over about 7M turns. https://articles.hsreplay.net/2020/05/08/more-on-bobs-buddy/
2. SimulationCraft / Raidbots (WoW): scripted rotation against a dummy, gives DPS; staged error targets 1%, 0.2%, 0.05%; "less accurate around patches". https://support.raidbots.com/article/55-smart-sim
3. AskMrRobot (WoW): 953k simulated against 961k logged (0.8%); one user found about 25% off. https://forums.askmrrobot.com/t/simulation-accuracy-amr-matches-real-combat-logs/261
4. tacticians-academy teamfight-simulator (TFT): positions and pathfinding, values timed by hand, placeholders, no validation. https://github.com/tacticians-academy/teamfight-simulator
5. sts_lightspeed (Slay the Spire): C++, 1M random playouts in 5 s on 16 threads.
6. Doron Singer's Slay the Spire card-pick models: the best offline model (55.8%) played worst (12 wins, 23 losses); all lost to a hand-made tier list. https://dev.to/doronsinger/part-3-good-models-finish-last-2n6a
7. pkmn engine (Pokémon): about 2M updates a second. https://www.smogon.com/forums/posts/11168077/
8. Metamon (Pokémon Showdown): offline RL from human replays. https://arxiv.org/abs/2504.04395
9. Foul Play (Pokémon): poke-engine with MCTS. https://pmariglia.github.io/posts/foul-play
10. SabberStone / MetaStone (Hearthstone): "Evolving the Hearthstone Meta" (arXiv 1907.01623); no comparison with the real ladder found.
11. AAIA'18 challenge: deck win rates from simulated bot games.
12. LeagueSim (LoL, Kha'Zix): max damage against a dummy.
13. J4NN0 league-of-legends-fight-tactics: 1v1 spell-sequence time-to-kill search. https://github.com/J4NN0/league-of-legends-fight-tactics
14. TTIR (Dota, LoL): Transformer on match data, no simulator. https://arxiv.org/abs/2007.15236
15. Deadlock tools (Mutex build calculator, optimizer.gg, known calculators): none simulates fights.
16. Jaffe 2012: "AI play is not currently predictive of human play". EA "Winning Isn't Everything" (arXiv 1903.10545): over-skilled agents take "alien" styles.
17. NMMO simulation-driven balancing (arXiv 2503.18748): no validation against players stated.

Only Bob's Buddy and SimulationCraft have a measured match to the real game; both model fights with no player choices or a fixed rotation against a dummy.

Unverified: a "6,000 games per second" Pokémon VGC figure (search summary only); the AIIDE paper "Searching for Balanced 2D Brawler Games" (ojs.aaai.org refused the fetch); the full text of "Evolving the Hearthstone Meta" (PDF did not parse).

## Simulators that drift

- DeepMind, specification gaming: agents exploit simulator bugs. https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/
- Guards in use: Bob's Buddy compares predictions with real outcomes daily; Raidbots sets error targets and re-sims top candidates.

## Cost

- Published speeds are for turn-based sims only. A measured toy (Node, 8 units, 50 ms ticks, nearest target, 4-ability loop, no items): 4,050 fights a second on one core.
- 44 heroes × 173 items × 5 rounds = 38,060 cells; 200 contexts × 100 fights each is 761M fights, about 53 core-hours at that speed, about 22 core-days if ten times slower.

## Can we write it, layer by layer

- Stats and gun damage: yes (numbers in vdata).
- Spirit abilities with scaling: partly (numbers yes; shapes, hit rates, timing are behaviour across 257 classes).
- Item passives and procs: partly (18 stat-only items are plain numbers; 155 point to 208 modifier classes whose triggers are in C++).
- Actives and crowd control: partly (when used and whether it lands is player behaviour).
- Movement and positioning: no (no map on disk).
- Player behaviour: no.
- Round structure: yes for the numbers; the objective fight is not modelled.

## Levels of simulator

1. Closed-form duel (time to kill from DPS and effective health). Days. Says which stat or gun item raises damage or survival; nothing on procs, teams or winning.
2. 1v1 timeline duel with scripted rotations. Weeks; adds threshold procs, cooldowns, lifesteal timing. Comparable to SimulationCraft: about 1% damage error, on damage and not on winning.
3. 4v4 abstract team fight without positions. Weeks to months; outcomes depend on scripted targeting.
4. 4v4 with positions and behaviour. Months; needs a map and behaviour; no comparable project predicts human play.

## Checks, and when to stop

1. Damage check: predicted per-source damage shares against the damage matrix of about 200 Street Brawl matches.
2. Ranking check: the sim's item ranking against held-out shrunk win rates per hero-tier group (M6 Spearman, match-cluster bootstrap); as a feature it must raise the fit by more than 2 paired SE.
3. The user's matches last.

Stop when the damage-share correlation is under about 0.5, M6 does not clear 0.379, or the feature adds under 2 SE.

## The pass's conclusion

Our own simulator can reproduce damage. It cannot show which items win a Street Brawl fight: 155 of 173 items are behaviour in C++, there is no map, player behaviour is unmodelled, and rounds are decided by objectives and respawns. The nearest useful thing is a level-1 or level-2 duel model as an input to the existing fit, checked against the API's damage by source.
