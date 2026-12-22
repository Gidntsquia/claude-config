# Win-based yardsticks for an item pick

Answers: which yardsticks judge a pick by its effect on winning, how noisy each is on the replay data, is the random card offer a clean experiment, does kept-card win lift survive a player fixed effect, are Street Brawl round results available, how big is the public match pool, how do other win-seeking advisors validate.

Researched Dec 15, 11:14 to 11:17 PM ET. Scratch scripts: `/tmp/claude-1000/s/831614529206/scratchpad/winlift.mts`, `/tmp/claude-1000/s/831614529206/scratchpad/itt.mts`.

## Data on disk

- Qualifying players, sets with a kept card, all four windows: 2,274 matches, 77,655 sets, 5,985 players; kept-set win rate 52.3%.
- Per card (343 keys, plain and Enhanced): offered median 189 (10th percentile 26); kept median 106 (21); 56 cards under 30 keeps.
- Plain cards (172): offered median 1,301, kept median 209, keep share 31.0%. Enhanced (171): offered median 91, kept median 60, keep share 79.4%.
- Hero-card pairs (12,079): offered median 5, kept median 2; 95.8% have under 30 keeps.

## Kept-card win lift is player skill

Cross-fitted on 5 match folds, match-cluster SE: the win-rate gap between sets where the player kept the card with the highest "won when kept minus won when passed" lift and sets where he did not.

- Card level, no shrinkage: +0.77 points (SE 0.36). With a player fixed effect: +0.20 (SE 0.23).
- Shrunk, hero-card and round-card variants: nothing beyond 2 SE once the player effect is removed.
- Per card (205 cards with 30+ kept and 30+ passed): lifts spread with SD 6.68; noise alone predicts 6.39 to 7.83. The true spread between cards is 0 to about 2 points.
- Median per-card lift SE 6.6 points: about 13 points detectable for a median card, 5.4 for the best-sampled tenth. Hero-card terms cannot be measured.
- For the whole call: about 0.5 win points detectable.

## The offer as an experiment

- The game deals cards at random given hero, round, enemies and rarity, so "offered against not offered" is a clean experiment (17Lands' drawn against not drawn). Dividing by the keep share (0.35) gives the effect of keeping.
- Across 170 plain cards the gaps spread with SD 2.64 against 2.14 noise. Per-card SE 5.6 points at the median (about 1.8 at ten times the data).

## Outcomes nearer than the match result

- Nothing on disk holds per-player combat stats; `fetch.ts:219` fetches match metadata and keeps only items.
- deadlock-api `/v1/matches/{id}/metadata` (Street Brawl match 149746408, 11:15 PM ET): `street_brawl_rounds` [{round_duration_s, winning_team}], `damage_matrix`; per player kills, deaths, net worth, and `stats` snapshots at 180/360/540/720 s and match end (damage, healing, damage taken, mitigated).
- Bulk: `/v1/matches/metadata?game_mode=street_brawl&include_info=true&extra_match_columns=street_brawl_rounds,team_score&match_ids=...` returns the round winners for many matches. A pull for the 2,274 match ids is about 23 calls.
- Each draft in round r can then be scored against round r's result: about 4.3 outcomes a match in place of 1.

## deadlock-api analytics for Street Brawl

- `/v1/analytics/item-stats?game_mode=street_brawl&hero_id=10`, last 7 days: 172 items, median 3,227 matches per hero-item (376 to 43,504). `min_average_badge` is refused for the mode (400).
- Buckets and filters: enemy hero, game time, net worth, `enhanced_items`, include and exclude item ids. "Owns A against not", never "offered and passed".
- `item-flow-stats`: per round, wins, losses and `adjusted_win_rate` (re-weighted to net worth at buy; "still observational"). Hero 10: 83,847 matches.
- `item-permutation-stats`: pair win counts (5,754 pairs).
- `item-wpa-stats`: normal mode only.

## The public pool

- 49,540 to 78,518 Street Brawl matches per UTC day, Dec 6 to Dec 15; 165k to 215k players a day; no rank (`/v1/analytics/game-stats`, 11:16 PM ET). `drafts-yardstick.md:26`'s "about 7,000 a day" is out of date.

## The 0.5.8 win measures

- `scoring-0-5-8.md:14-29`: M1, M3, M5, M6 on 957,434 held-out player rows of 119,690 matches. All rank scores by win rate when owned, the confounded measure; shrunk win rate alone "beat" every model.
- The script `scripts/heldout.ts` was deleted in 4187966 (`git show 4187966^:scripts/heldout.ts` recovers it). `build/train/picks.jsonl.gz` (5.98M rows, no offers) is on disk.

## The yardsticks

1. Kept against passed lift with player and hero fixed effects. On disk. Whole-call SE 0.23.
2. The random offer as an instrument. On disk. Unbiased; per-card SE 5.6 points.
3. Win rate when owned (public stats). Huge sample, confounded by skill and choice.
4. Win probability added. Needs a round-state win model and a metadata pull.
5. Next-round result. Needs the bulk pull; SE falls by up to half; favours immediate power over scaling.
6. A whole-build win model with the pick as a counterfactual. Validated only by prediction, which does not show cause.
7. Off-policy evaluation with the shipped logit as the propensity model. On disk; same confounding as 1 without a player term.
8. Winner-weighted imitation (Firestone's pick-rate impact).
9. Simulated duels: no simulator exists.

Recommended by the pass: 2 plus 1 with a player fixed effect, as final reads. Neither can score loop candidates: a candidate changes 1 to 5% of calls and true card effects are 1 to 2 points.

## How others validate

- No item or card advisor found publishes a measured win gain for players who follow it.
- 17Lands: GIH WR and IWD, "a nudge". Firestone: no validation published. deadlock-api WPA: like-with-like intervals, no check of the advice. LoLTheory: adjusts for gold, skill and matchup; names the Mejai's and one-trick biases.
- Dota item recommenders (Looi et al. 2019; Dallmann et al. 2022, arXiv 2201.08724): accuracy against real purchases, which is imitation.
- JueWuDraft (arXiv 2012.10171), The Art of Drafting (arXiv 1806.10130): win rate as scored by their own win network, which is circular.
- OpenAI Five (arXiv 1912.06680): items followed a scripted schedule; proven by results in a simulator.
