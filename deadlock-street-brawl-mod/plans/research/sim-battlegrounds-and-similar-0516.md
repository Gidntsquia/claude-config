# The Hearthstone Battlegrounds bot and other simulator-trained advisers

Answers: which Hearthstone Battlegrounds bot was trained on a simulator, how AutoTavern / TavernAgent was built and validated, what carries over to Deadlock Street Brawl, which projects used a learned outcome model as the fight step, how simulator-trained advisers go wrong.

Researched Dec 15, 11:22 to 11:26 PM ET. Probe outputs in `/tmp/claude-1000/s/831614529206/scratchpad` (`gh.txt`, `of5.html`, `jd.html`, `fs.json`). AutoTavern's figures are its authors' own; nobody else has checked them.

## The bot: AutoTavern / TavernAgent

- "Build, Don't Play: Self-Improving LLM Research Agents Develop a Hearthstone Battlegrounds AI That Rivals Top Players", Changlian Ma and Limin Wang (Nanjing University / Shanghai AI Lab), arXiv 2610.33845, Oct 24, 2026. Code: github.com/MCG-NJU/AutoTavern. https://arxiv.org/html/2610.33845
- Weaker candidates: an MCTS Battlegrounds assistant (Central Michigan Univ., 2022; search summary only); Bob's Buddy and Firestone (combat only); Elimelech 2019 (RL simulator without heroes).
- Not checked: BGKnowHow, HSReplay Tier7, Reddit and Hacker News threads, YouTube dev logs.

## How it was built

- Simulated: the whole game for all 8 players, shop phase and combat.
- Engine: TavernGym, new, Rust with Python bindings, about 63k lines (27k card scripts), all 978 game objects of patch 36.6.3; card table generated from the game's data files. Firestone and Bob's Buddy were not reused.
- Speed: 190 to 280 full 8-player games a second per core; 52k to 76k late-game combats a second (13 to 19 µs each).
- Checks: 375 mechanic verification records, 220 rule decisions, a unit test per mechanic, fuzzing, exact legal-action mask; real combats and shop steps replayed in the simulator; 184 fixes from live games.
- Learning: PPO from scratch, 18M-parameter entity transformer, staged from simplified rules to full content; about 310M decisions (570k games) a stage.
- Opponents: not self-play. Seven seats built from top-player statistics and recorded games, recalibrated to live opponents; the largest single gain (first-place rate 20.9% to 27.2%).
- Compute: about 20 days, eight H200 GPUs, 128 CPU cores, about 19,900 GPU-hours, about 100M LLM output tokens; six LLM agents and one human (418 messages).

## Result

- Ladder rating from about 6,000 to 14,007 over 392 logged games, about 15,000 at cut-off (reported as top 100 on the server).
- Last 20 games: placement 1.60 with 80% firsts against 2.34 and 59% for the ten highest-rated humans (placements estimated from rating changes).
- 96 of 388 games had client failures; average placement over all logged games 3.22.
- Unlike humans: its hero strengths correlate weakly with human ratings (r = 0.13), it does best on heroes people rate weak, late boards 2 to 8 times top humans'.
- Not an adviser: it decides every move, a human presses the key.

## Failures the authors report, and their guards

- Search over copied games leaked future randomness (+23.6 points that vanished on reseeding). Guard: reseed.
- An exam matched live results only because two errors cancelled. Guard: replay live games in the simulator.
- Winner's curse picking the best snapshot. Guard: re-check on unseen seeds.
- Version TA-10 doubled its exam score and fell from 8,968 to 7,658 on the ladder.
- Encoder drift between controller and simulator. Guard: bit-level comparison.
- Staleness: patches applied as data overlays; the study covered one patch.

## Bob's Buddy and Firestone

- Bob's Buddy: Monte Carlo of the next combat only, 10,000 runs; outcomes it gave 0% to occur 0.005% of the time over about 7M turns (May 2020). https://articles.hsreplay.net/2020/05/08/more-on-bobs-buddy/
- Firestone: npm `@firestone-hs/simulate-bgs-battle` v2.1.3, "All rights reserved". Unverified: whether its source is public (the listed GitHub URL returned 404).
- Both simulate only the fight: fixed rules plus random targeting, no player decisions.

## Similar projects

- TFTMuZeroAgent (TFT Set 4 simulator): no results against humans or simulator accuracy reported. https://github.com/silverlight6/TFTMuZeroAgent
- Super Auto Pets: sapai, super-ml-pets, sap-agent; no win rate against humans found.
- Slay the Spire: sts_lightspeed (about 1M playouts in 5 s on 16 threads); sts-ironclad-agent (claims about 50% Heart wins at Ascension 20, in the simulator only); sts-rl-agent; Bottled AI (scripted, plays the real game).
- Metamon (Pokémon): uses the real Showdown server; offline RL on about 5.3M human trajectories plus 20M self-play; 90th to 99th percentile against humans. https://arxiv.org/abs/2504.04395
- PokéChamp: minimax language agent (rating not fetched).
- Hearthstone deckbuilding, Deep Surrogate Assisted MAP-Elites (arXiv 2112.03534): a learned surrogate stands in for played games.
- Total War: a combat-outcome network trained on simulated battles, right more than 90% of the time on about 6,000 match-ups.
- Unverified (budget): VGC-Bench, The Bazaar, Backpack Battles, Balatro, Underlords, Auto Chess, Mechabellum, Storybook Brawl, Legends of Runeterra, Marvel Snap, Gwent, tactics.tools.

## Real-time team games

- OpenAI Five (Dota 2, arXiv 1912.06680): real engine, 10 months, thousands of GPUs, 17 of 117 heroes. Item purchases and ability builds were hand-scripted, not learned.
- LoL Sim (https://lolsim.io/), league-sim: builds against a target dummy, no crowd control, movement or dodging. No LoL tool found that checks simulated build value against match win rates.
- Unverified (not searched): Riot's internal agents, Overwatch, SMITE, Heroes of the Storm, Deadlock fight simulators.

## Why it worked there

- Battlegrounds combat is automatic with random targets, fully given by card text, and takes microseconds. A Street Brawl round is a real-time 4v4 fight decided by aim, movement and ability use.
- Effort: about 28 lines per game object in Battlegrounds. The researcher's inference: that cost does not carry to Deadlock, whose fight would need a physics and behaviour model, not effect scripts.

## What carries over to Street Brawl

- Carries: exact simulation of the deal (the repo has it in `card-deal.ts`), search over the five-round draft, opponent models from top-player statistics, held-out-seed exams with re-check gates, replaying real logged drafts to find divergences.
- Does not carry: the exact fight.

## Three routes to an adviser that knows more than experts

1. Exact simulation plus RL or search: AutoTavern. Needs an automatic, rule-complete fight.
2. Outcome or replay data at scale with the real game as simulator: Metamon, OpenAI Five.
3. A learned value model standing in for the part that cannot be simulated: JueWuDraft, Total War, the Hearthstone surrogate.

## The hybrid precedent: JueWuDraft

- Honor of Kings, Tencent, arXiv 2012.10171: simulates the draft exactly with MCTS over picks; because match results cannot be simulated, a win-rate predictor trained on real matches is the terminal reward. Handles best-of-N.
- Limits its authors name: the predictor ignores the gap between AI and human play; one predictor cannot model a particular team's style.
- Unverified: how JueWuDraft validated the predictor.

## The pass's conclusion

Keep the exact draft simulator and use a model learned from match outcomes as the fight step (route 3, the JueWuDraft pattern), with AutoTavern's guards: held-out-seed gates, a replay check against live logs, opponents calibrated to real play.
