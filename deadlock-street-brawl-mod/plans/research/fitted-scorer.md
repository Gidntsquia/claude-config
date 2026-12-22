# Fitted scorer (research of 2026-12-10, about 10:54 to 11:00 ET)

Probe scripts: `/tmp/claude-1000/s/445630520069/scratchpad/fit/p.mts` and `q.mts` (tsx, importing the repo's `rowsOf`, `splitMatches`, `keptCard`, `callAs`). Fit only for fitting, Test only for scoring, ties at 2 decimals count as hits.

## Data shape
- One line of `build/train/drafts.jsonl.gz` is one match: `{m, t, dur, win, tickRate, tickAssumed, offset, players[]}`.
- A player: `{acc, hero, team, won, badge, games, wins, earlier, marks, high, qual, pawn, out, rounds, items[[t,id,?,bits]], sets[]}`.
- A set: `{r, rr, id, o[3], rare[3], ub[3], t0, t1, s, z, choice, round, credit, kept, kt, rer}`.
- Through `rowsOf` plus `keptCard`: 31,068 Fit sets and 12,038 Test sets with a known kept card (860 Fit and 368 Test matches; first Test match 149643942).

## Coverage
- Test sets whose three cards each have N+ Fit offers on the hero (counted as `scripts/train/qualifying.ts:127-145`): 531 at 50+ (319 hero-cards), 43 at 100+ (30 hero-cards), 0 at 200+.

## Room in the mod
- About 149,322 bytes left under the 1,048,576 cap (`scripts/build.ts:131-134`; last vpk 7,407,864 bytes).
- `data/model.json` is 821,589 bytes: a one-layer GRU per hero, int8 weights in base64, run at draft time by `nextChances` (`src/draft/model.ts:144`, imported at `src/draft/core.ts:12`).
- One float per hero-card (10,528 keys) or a linear logit fits in about 150 KB.

## Scorer hook
- `export type Scorer = (reads: Reads) => Call | null;` at `scripts/train/yardstick.ts:226`.
- `Reads` (`src/draft/core.ts:528`): hero, enemies, cards, round, choice, rerolls, owned, ownedEnhanced, seq. It does not carry 0.5.8's per-row values.
- A scorer can call `callAs(reads, 8)`; each `Plate` (`core.ts:543`) has numbers `score`, `enhancedBonus`, `bonus`, `fit`; the other rows are strings in `rows`. Using 0.5.8's rows as inputs needs `core.ts` to expose them as numbers.

## Offline Python
- Unverified: the uv cache holds torch, sklearn and lightgbm (`~/.cache/uv/archive-v0`, `wheels-v6`), no xgboost; system `python3` has no sklearn; `uv run --offline` was not tried. `train-qual.py` is launched from `scripts/train/qualifying.ts:291`; `npm run train` uses `uv run --with torch --with numpy` (`package.json:28`).

## Approaches, ranked
1. Conditional logit over the three cards, one strength per hero-card, L2 shrinkage toward 0, backoff to a hero-free card strength when the hero-card has few offers. No hand weights, one float per hero-card, trivial in Panorama JS. Recommended.
2. Fit picks over offers alone. Nearly as good, noisy at low offer counts, no backoff.
3. Approach 1 plus context: round, re-rolls, an owned-item term, 0.5.8's rows as covariates. The likely next gain; not probed.
4. Gradient-boosted ranker. Heavier to ship, likely to overfit on 31k Fit sets over 10.5k hero-cards.
5. Pairwise kept-A-over-B counts per hero. A less efficient estimate of approach 1.

## Probes: Y1 on Test
| Scorer | all 12,038 | 531 at 50+ | 43 at 100+ |
|---|---|---|---|
| 0.5.8 (`callAs(reads, 8)`) | 58.8 | 58.9 | 44.2 |
| Fit picks over offers on the hero | 62.4 (61.1 without the tie rule) | 61.0 | 62.8 |
| Conditional logit per hero-card (200 gradient steps, L2 0.5, no context) | 63.8 | 61.8 | 60.5 |

## Ceiling
- 570 groups of the same hero and the same three cards (unordered) appear at least twice (1,171 sets, Fit and Test). In 267 of them players kept different cards. Always taking the group's majority card hits 76.9% in hindsight, so a player-independent Y1 tops out near 75 to 80%.
