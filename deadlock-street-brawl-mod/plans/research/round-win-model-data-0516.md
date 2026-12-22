# Data and model form for a Street Brawl round-win model

Answers: does the deadlock-api data lake hold Street Brawl matches with items and round winners, how to read it cheaply, how to rebuild the items owned at each round start, how to flag Enhanced, which model form fits in the mod, how JueWuDraft trained and used its win predictor, which repo pieces a round-win model reuses.

Researched Dec 15, 11:34 to 11:37 PM ET. Scripts: `/tmp/claude-1000/s/831614529206/scratchpad/verify/code/` (`lake.py`, `lake2.py`, `lake3.py`, `rounds.py`, `rounds2.py`). No tracked file changed.

## The lake holds Street Brawl

- File probed: `https://data.deadlock-api.com/v1/tables/match_player/g3/base/part-153/20261212T182400Z-dd6c401ff6fc-0.parquet` (299,066,928 bytes, 195,787 rows, Dec 12 9:30 AM to 1:11 PM ET).
- 34,044 Street Brawl rows in 4,267 matches. `game_mode` is the string `StreetBrawl`. Every such row has `street_brawl_rounds.winning_team` (3 to 5 rounds, average 4.12); 34,039 have `items.*` (average 23.5 entries).
- One row group, no statistics on `game_mode`: a reader cannot skip other modes. Columns are flat, quoted as `"items.item_id"`.
- Needed columns (match_id, start_time, game_mode, team, hero_id, won, account_id, street_brawl_rounds.*, items.*): 26,951,638 compressed bytes, 9.2% of the file; a query over HTTP range reads took 1.5 to 2.0 s with `uv run --with duckdb`.

## Download cost for about 1M matches

- Lake: about 6.3 kB per Street Brawl match. All 221 base files since Nov 26 are 87.05 GB; their needed columns about 8.0 GB, about 8 min (estimate from one file). 125 residual/delta files (34.4 GB) merge through the DuckLake catalog `v1/catalog/2315.ducklake`.
- Bulk metadata API: about 169 GB, about 8 h, inside the shared 65,000 MB an hour budget.
- No download limit or terms stated for the lake; deadlock-api.com says it "provides free access to all data, including hourly database dumps".
- Machine: 651 GB free, 4 cores, 11 GB RAM. Process one file at a time.

## Items owned at each round start

- Rule: per player, sort shop-item buys by `game_time_s` and split where two buys are more than 30 s apart; cluster k is the buys for round k. Owned at the start of round r = clusters 1 to r, less items with an earlier `sold_time_s`.
- In 150 of 160 players (93.8%) clusters equal rounds. The rest need the nearest-start rule (repo precedent: `read-match.ts` `PURCHASE_GAP_S`, `roundsOf`).
- Between-round gap: median 48 s (36.2 to 54.0). Clock time alone places only 70% of buys safely; use the clusters.
- Ability upgrades are `items[]` entries whose `item_id` is not in `vendor/app/public/data/items.json` (250 ids). Enhanced is `upgrade_info >>> 16 == 3` only after keeping shop ids: 12.7% of shop entries in the probe, 12.8% in the lake file.

## Repo pieces to reuse

- L2 penalty in `logitLoss`, `scripts/train/fit.ts:46`; conditional logit `fitX`, `scripts/train/fit-pairs.ts:32`; L-BFGS `minimize`, `scripts/train/lbfgs.ts:78`; `fitRecipe`, `scripts/train/fit-tables.ts:88` (`L2 = 16`).
- `data/fit-table.json`: 80,029 bytes, `{made, facts, table}`; `table` has `ids`[172], `w`/`mean`/`sd`[54], `card`[682], `hero`{44}, `enemy`{27}, `owned`{24}.
- `callFor` `src/draft/core/call.ts:88`; fitted cards :91; `scoreSet(m, r.hero, cards)` :93 (`fit-table.ts:77`, returns `{u, p}`); `fittedCall` :94; `redealt` :106 returns `Odds {best, expected, chance, deals}` or null.
- `build/train/drafts.jsonl.gz`: 1,844 matches, 127,809 sets each with its round `r` (r1 6,317, r2 38,247, r3 37,764, r4 28,451, r5 17,030); only the match-level `win`. Round winners join by match id `m` from the lake (partitions 145 to 150). The join was not run.

## JueWuDraft's predictor (arXiv 2012.10171)

- Trained on 30M AI matches and 30M human matches, 95 heroes; input is the 10 picked heroes; a 3-layer network; 10-fold cross-validation on accuracy, AUC and F1. Over logistic regression: +16.8% accuracy on the AI set, +8.6% on the human set.
- The search uses the predictor's value, mapped as (p - 0.5) × 2, at the end of the last round; for best-of-N the value sums the current and later rounds' win rates. In best of 5 it beat the version without long-term value 52.8% (AI) and 52.5% (human).

## Recommended data route

The lake through DuckDB httpfs, every Street Brawl match from the Nov 30 patch to Dec 15 (about 1M). Split by match id as the repo does: Fit below 149,643,942 (about 400k; the date of that id is an estimate), Tune from there to Dec 10, Held-out after Dec 10 (about 250k to 390k), read once. Drop the replay matches from Fit. `account_id` stays in `build/`.

## Recommended model form

1. Additive team-difference logit: P(team 0 wins round r) = sigmoid(sum of team 0 terms - sum of team 1 terms), with hero-by-round, hero-item and item-round terms plus the duel-damage input, L2, fitted by `minimize`. About 8.5k cells, 8 to 17 kB. Recommended.
2. Factorization machine, rank 8 or less: adds hero-against-enemy-item terms. Tried only if its held-out log-loss beats (1) by 2 paired SE.
3. A small network distilled into a table: ships the same table as (1).

Hero × item × round (38k cells) does not fit the 56,132 bytes left. `loop:score --guard` fails a fit table over 40,000 bytes.

Skill control: a player fixed effect fitted offline in `build/`; shipped item terms must keep their sign under it. The round score before round r is a state control. Unverified: whether `player_rank_*` is filled for Street Brawl rows.

## Practices to cite

- `sim-learned-model-0516.md` "Checks, and when to stop".
- `win-yardsticks-0516.md` "Kept-card win lift is player skill", "The offer as an experiment".
- `sim-own-model-0516.md` "Checks, and when to stop".
- `sim-battlegrounds-and-similar-0516.md` "Failures the authors report, and their guards".
- `call-anatomy-0516.md` (where a new scorer plugs in; packed data).
- AGENTS.md `loop:score --guard`.
