# Headroom for high-elo agreement: ceiling, what was tried, what a loop should try first

Answers: how high can Y1 go, which ways of raising it were tried and what each gained, how much vpk room a bigger model has, which game and replay inputs the fit does not use, what target and first directions a loop should take.

Researched Dec 15, 5:15 PM ET.

## Ceiling

- `yardstick-why.md:16-20`: 70 to 80%, from 169 same-hero same-cards groups that agree 61.5% of the time.
- `fitted-scorer.md:41-42`: 76.9%, the hindsight majority card in 570 groups seen twice or more. A call that does not know the player tops out near 75 to 80%.
- Both were measured on the Dec 9-10 sets and not recomputed on today's. Today's Y1 is 70.3 frozen and 71.4 fresh, so about 5 to 7 points to the 76.9 figure, part of which is player noise.

## Tried or sized

- Per hero-card logit against the 0.5.8 rule: 63.8 against 58.8. Shipped.
- Context rows, tier x round, tier x re-rolls, same-slot owned count: +1.4, to 69.6. Shipped.
- LightGBM or trees: holdout 70.50 against 69.56, fresh 71.41 against 71.43. About 0 out of sample. Ruled out (`calls-all-data-review.md`, "Data limits", "B").
- Pair terms at scale 0 to 1: all within noise. Shipped at 1; shrinking is worth 0 to 0.3.
- Per-hero or per-category fixes on top of hero-card terms: ruled out.
- Ally-hero pairs: +0.02 (SE 0.10). Ruled out.
- Owned items of the card's tier: +0.04 (SE 0.11). Ruled out.
- More data: about +0.3 per doubling of matches (`next-0510.md`, "Learning curve"). Open; 52 new matches so far.
- L2: 2, 4, 8, 16 gave 69.15, 69.44, 69.59, 69.73; 16 is the edge of the grid.
- Round or timing: only tier x round and tier x re-rolls shipped. Round 3 is the low slice at 67.9. No timing input probed.
- Enhanced and tier terms: the two earlier reports point opposite ways. Not supported.
- Purchase-time tie-break on the kept label: about 9% more labelled sets. Untried as a fit change.
- Wider tie: raises either-card only.

## Size room

- Cap 7,557,186 bytes (`scripts/build/main.ts:122-124`); the vpk is 7,509,011, so 48,175 bytes are left.
- `data/fit-table.json` table is 86,903 bytes of JSON; its compressed share of the vpk was not measured.
- 200 trees of 15 leaves were sized at 25 to 40 kB (`next-0510.md`, "ML approach").

## Inputs not used by the fit

- In the game (`src/draft/core/types.ts:15-25`): choice, ownedEnhanced, seq and the bonus reads reach the fit only through rule rows. Allies, game time and souls are not read at all.
- In replays (`read-match.ts:122-157`, `sets.ts:68-99`): match t, dur, win; player team, won, badge, games, wins; set t0, t1, s, z, credit, kt. No souls or net worth.

## Approaches beyond the logit

- Boosted ranking overfits at 1,300 matches. The logit already is the listwise softmax. Per-player pooling cannot ship (no network, no history). Empirical-Bayes shrinkage per hero is worth perhaps 0 to 0.3. Published neural pickers needed about 100,000 drafts (DraftFM, arXiv 2608.19568).
- Recommended: stay with the logit, tune shrinkage and data.

## Target and first directions

- Target: frozen Y1 71.0 and fresh 72.0, about +0.7 each. Nothing measured supports more than 72 to 73.
- Order by gain per effort:
  1. L2 grid past 16 (32, 64) and separate L2 for pair, hero-card and card terms: 0 to 0.3.
  2. Refit with the new window once it has 300 matches: +0.3 per doubling.
  3. choice, ownedEnhanced and game minute (t0) as direct fit inputs: untried, likely under 0.3.
  4. Purchase-time label tie-break in the training sets: about 0.1.
  5. Small trees on the logit's residual, only with a fresh check each round.
