# A learned simulator from public Street Brawl matches

Answers: can a model trained on public match results predict who wins a Street Brawl round from heroes and items, how to bulk download matches, what a public match row holds, is Enhanced flagged, what skill proxies exist, what effect sizes can be resolved, what makes item answers causal, how others did it.

Researched Dec 15, 11:20 to 11:26 PM ET. Probe files: `/tmp/claude-1000/s/831614529206/scratchpad/lake/manifest.json`, `/tmp/claude-1000/s/831614529206/scratchpad/meta/m.json` (holds account ids; stays in the scratchpad).

## Getting the data

- `/v1/matches/metadata`: up to 10,000 matches per call (`limit`), 1,000 `match_ids`; 26,000 MB a minute and 65,000 MB an hour per IP in compressed MB read, metadata charged 2.7 units per MB; 16 requests at once (openapi).
- Probe of 20 Street Brawl matches with items, stats and rounds: 3.83 MB compressed read, 3.38 MB returned (about 169 kB a match). Scaled linearly: about 126k matches an hour, 1M in about 8 h, about 170 GB of JSON. The scaling is an estimate.
- Public data lake (DuckLake/Parquet): `https://data.deadlock-api.com/v1/manifest.json`. `match_player` has 164 columns including `game_mode`, `street_brawl_rounds.winning_team`, `items.*` with `upgrade_info`, `stats.*`, `account_id`, `won`, `player_rank_*`. About 4.36 GB and 2.77M player rows a day, all modes, split by match id. `/v1/sql` is deprecated.
- Unverified: that Street Brawl rows are in the lake files (no Parquet was queried); any lake download limit.

## What a public row holds

- Hero, team, `won`, net worth, kills, deaths, assists, damage stats, 6 stat snapshots; `items[]` with `game_time_s`, `item_id`, `upgrade_id`, `sold_time_s`, `flags`, `upgrade_info`, `net_worth_at_buy`; per round `winning_team` and `round_duration_s`.
- Enhanced: `upgrade_info >>> 16 == 3` (`dsbh-wiki/Code-Notes-scripts-train.md:138`). Ability upgrades come through the same `items[]`; drop them before counting.
- Missing: the offered cards, re-rolls, rank (`average_badge` 0 or null).
- Unverified: that items owned at each round start can be rebuilt exactly (the gap between rounds was not checked). Fallback: group buy times around the draft windows (median starts 14, 218, 419, 632, 841 s).

## Offers, skill, randomness

- Offered and passed cards exist only in demos. A week of fetching at about 104 matches an hour gives about 17,500 more drafted matches (2,274 to about 19,700); the detectable causal effect per card falls from about 11 to about 3.7 win points. Demo retention was not checked.
- Skill proxies: `/v1/players/rank` (normal-mode badge, current value, 35% of Street Brawl accounts rated); lake `player_rank_*` per ranked match; `/v1/players/hero-stats?game_mode=street_brawl` (hero experience); player fixed effects through `account_id`. No `mmr` path.
- Offers are random given hero, tier, round and bucket; Enhanced 6.25% in rounds 1 to 4, 8.8% in round 5.
- Patches since Nov 26: 11-27, 11-29 (base gun damage +4%, base health +25), 11-30; nothing gameplay since. No item patch to use as an experiment.

## Similar projects

1. Semenov et al. 2017, Dota 2 winner from the draft: Factorization Machines best; accuracy depends on skill level. https://rd.springer.com/chapter/10.1007/978-3-319-52920-2_3 (summary only)
2. TTIR (arXiv 2007.15236): Transformer item recommender; imitates purchases; experts wanted explanations.
3. Dallmann et al. 2022 (arXiv 2201.08724): sequential recommenders on Dota-350k; imitation.
4. DraftRec (arXiv 2204.12750): 280k LoL and 50k Dota matches, picks plus outcome prediction.
5. Ward et al. (arXiv 2009.00655): 48.67% top-1 against human picks.
6. UrzaGPT (arXiv 2508.08382): 66.2% top-1; filtering for high rank made no significant difference.
7. 17Lands, "Using win rate data": names game-length inflation, deck context and average-player skill; no skill correction. https://blog.17lands.com/posts/using-win-rate-data/
8. Draftsim win predictor: neural net on 200k+ Arena matches; no skill term, no held-out metric. https://draftsim.com/win-predictor-methodology-faq/
9. Blizzard Arena balance: a win-probability model from cards drawn, used to tune offer weights; no validation published. https://hearthstone.blizzard.com/en-us/blog/22788308
10. HearthArena: human tier scores with small ML adjustments (third-party write-up).
11. TFTable: plain item delta inflates late items; "Necessity" compares a unit with and without the item. https://tftable.cc/blog/introducing-tftable
12. deadlock-api `adjusted_win_rate`: re-weights to net worth at buy; "still observational".
13. Dota2ProTips: ranks items by high-rank popularity because win rate follows game state.
14. Firestone: win rate drawn, pick rate in 6+ win runs.
15. Dota Plus: popularity per skill bracket.
16. LoR matching win rate: adjusts by each match's expected win rate.
17. Riot win probability dev diary.
18. deadlock.coach: per-hero Street Brawl item stats pages; method not read.

Unverified (budget): OpenAI Five item handling, Slay the Spire advisers, StarCraft II build-order models, Valorant/CS2 economy models, Mobalytics/U.GG/iTero/Blitz method pages, tactics.tools' method, 17Lands IWD debates.

## Does following such an adviser win more

No source found shows it. AlphaStar's play was called unusual by a pro, with no documented adoption; Blizzard uses its model to balance, not advise; this repo's 53.1 against 50.5 is confounded. Not verified: 17Lands changing pro pick orders, HearthArena overlay claims, TFT sites shifting the meta.

## Detectable effect at 2 SE (win points)

Assumes about 15 kept cards per player per match of 173 items, a hero in 8/44 of matches.

| Cell | 100k matches | 500k | 2M |
| --- | --- | --- | --- |
| hero-item | 2.5 | 1.1 | 0.56 |
| hero-item-round | 4.0 | 1.8 | 0.9 |
| hero-item-enemy hero | 8.2 | 3.7 | 1.8 |
| hero-item-enemy-round | | | about 2.9 |

One card against another multiplies by 1.41. A player fixed effect costs at least 1.15 times more (estimate, not measured). The spread to resolve is about 1.7 points within a hero-tier group.

## Is it possible

- Data at scale: yes. Build per round: partly. Enhanced: yes. Skill control: partly. Round outcome: yes.
- Shipping: partly. Hero × item × round is about 38k cells, 38 to 76 kB, over the 56,132 bytes left unless the GRU goes (frees about 820 kB) or the values enter the fit table as an input. Enemy-specific cells (about 335k) need a low-rank or offline form.

## Cause against correlation

- Public data cannot separate "card A wins" from "players who pick A win". Wealth confounding is weak (no shop), skill and win-more confounding remain.
- Available here: the random-offer instrument (replays only), player fixed effects and badge, round outcomes with the prior score as a control. Not available: a patch experiment.

## What it can and cannot resolve

- Hero-item: yes at 500k to 2M matches, as observational lift.
- Hero-item-round: borderline at 2M.
- By enemy hero, enemy and round, or owned-item combination: no.
- Causal per card from replays after a week of fetching: about 3.7 points, above the 1.7-point spread, so no.

## Lessons from others

- Biases named by every source: long-game and late-item inflation, context dependence, average-player data misleading strong players, win rate following game state.
- No source shows an outcome-learned item adviser beating expert habit with measured player wins.

## Checks, and when to stop

1. Held-out round prediction on newer days, split by match: log-loss against a hero-only baseline.
2. Randomised-offer check on the replay matches: does the predicted A-over-B gain match the win difference between players offered A and players offered B, in sign and slope.
3. A patch-change test at the next item patch.

Stop when held-out log-loss gains under 2 paired SE, predicted item effects shrink to about 0 under a player fixed effect, or the offer slope is within 2 SE of 0 or negative.

Practices that apply: fit on old-window Fit only; match-grouped folds; read each Test set once; keep gains of 2 paired SE or more; log-loss as score with Y1 and calibration as guards; add to the rule system, never replace it; replay the user's 177 drafts.

## The pass's conclusion

Buildable offline as one input (a per hero-item(-round) value from a regularised round-outcome logit). Its item answers are observational, situations finer than hero-item-round cannot be measured, and the only clean causal check is the random offer in replays.
