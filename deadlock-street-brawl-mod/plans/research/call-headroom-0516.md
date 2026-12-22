# How much room is left in the call (0.5.16)

Answers: is the 76.9 ceiling real, how often do high-elo players agree with each other on the same set, learning curve on today's recipe, matches on disk not fitted on, lowest Y1 slices, top-two rate, vpk room, unused replay inputs, which ways of raising Y1 are worth their cost.

Researched Dec 15, 11:02 to 11:05 PM ET. Scripts: `/tmp/claude-1000/s/831614529206/scratchpad/lc.mts` and `/tmp/claude-1000/s/831614529206/scratchpad/noise.ts` (scratch, may be gone).

## The 76.9 ceiling is not a bound

- It is the hindsight majority card over 570 groups (1,171 sets) of the same hero offered the same three cards at least twice, Dec 10 data (`fitted-scorer.md:41-42`, `agreement-loop-headroom.md:9-11`).
- Most groups hold 2 sets, and for a pair the figure works out to (1 + agreement) / 2. Re-run on today's Fit groups: hindsight 75.8 while pairwise agreement is 51.3. A small-sample artifact.

## Player-to-player agreement

- All windows on disk, 77,655 kept sets: 1,500 groups of the same hero and the same three cards (3,199 sets); in 720 of them players kept different cards.
- Two players agree 53.2% of the time. Predicting a set from the majority of the other sets in its group hits 54.6%. With round added to the group (621 groups): 58.4%.
- Fit only, 1,190 repeated sets: pairwise agreement 51.3; the shipped recipe's out-of-fold Y1 on those sets is 64.0. A call that sees only hero and cards is capped near 71.6 there (sqrt of 0.513).

## Learning curve, today's recipe

- Dec 10, 0.5.9 logit: 68.0 / 68.5 / 68.7 at 25 / 50 / 100% of Fit, about +0.3 per doubling (`next-0510.md:19-30`).
- Dec 15, today's recipe (L2 16, pair scale 1), test fold 0 (9,096 sets), random match subsets of the other 1,069 matches: 25% = 70.10, 50% = 70.69, 100% = 70.65 (unpaired SE about 0.5). 50% to 100% gained 0.0. Fit times 7, 8, 34 s.

## Matches on disk

- Total: 2,413 matches, 82,888 qualifying sets with a kept card.
- Fit: 1,337 matches, 45,019 sets, Nov 30 10:44 AM to Dec 6 5:25 AM ET. Before the patch: 139 matches, 5,233 sets.
- Frozen Test: 368 matches, 12,019 sets. Fresh: 156 matches, 6,167 sets.
- New Test: 413 matches, 14,450 sets, Dec 10 5:15 PM to Dec 15 2:32 PM ET.
- Not fitted on: 1,076 matches, 37,869 sets. The shipped table and `calls:proof` saw 52 of the 413 new matches; 361 are unscored.
- No fetch is running; it stopped at its 9:51 PM ET deadline.

## Lowest slices of the shipped call

5-fold out-of-fold on Fit, Y1 70.73 (`plans/loop/round-4/cand-3/out/slices.md`).

- By margin between the top two cards: 0 to 0.1 is 47.74 (n 2,365); 0.1 to 0.3 is 48.63 (4,495); 0.3 to 0.5 is 52.58 (4,161); 0.5 to 1 is 62.50 (8,871).
- Kept card tier 3: 66.46 (19,947). Ivy 65.99, Rat King 66.01, Victor 66.11, Nurse Harrow 66.18. Round 3: 69.21 (13,473).
- "Every card below zero": 61.19 on Frozen Test (n 2,881) (`report/calls-proof.md:47`).
- The kept card is the call's first or second card in 92.69% of fold-0 sets, against Y1 70.65. Gap by slice: margin under 0.3 is 39.2 points; 0.3 to 0.5 is 35.5; 0.5 to 1 is 29.5; all-negative 28.5; kept tier 3 is 24.5; round 3 is 23.1.

## Model size

- `data/fit-table.json` 80,029 bytes; packed 72,756. Built vpk 7,501,054; 56,132 bytes left under the 7,557,186 cap.
- Arrays: 54 direct inputs; `card` 682 numbers; `hero` 21,560 over 44 heroes; `enemy` 734; `owned` 756. Read as [index, value] pairs that is about 341 card, 10,780 hero-card, 367 enemy and 378 owned terms (the pairing is a reading of the format, not checked against the pack code).

## Inputs the fit does not use

- Match: t, dur, win. Player: ally heroes, badge, games, wins, all 12 players' item histories. Set: t0/t1 and min (game minute), rare[], kt, s. No souls or net worth.
- `choice` and `ownedEnhanced` are fit inputs since d2e12e4.
- Probed with no gain: ally-hero pairs +0.02 (SE 0.10); owned items of the card's tier +0.04 (SE 0.11).
- The mod reads hero, enemies, cards, round, choice, re-rolls, owned slots and sequence at draft time (`src/draft/panorama/hud.ts:52-152`). Unverified: whether the game exposes allies, the game clock or enemy items to the draft screen (no probe run; needs the game).

## Larger models tried

- LightGBM: 70.50 against 69.56 on the Fit holdout, 71.41 against 71.43 on fresh, so about 0 out of sample (`calls-all-data-review.md:66`).
- Per-hero and per-category fixes: ruled out (`calls-all-data-review.md:84`). Interactions: +0.11 (SE 0.14). Pair scale 0 to 1: within noise.
- Context rows: +1.4, the last real gain.
- The 0.5.9 GRU sequence model (821 kB) was replaced by the logit.

## Is the call near its limit

Mostly yes. Reachable estimate: about 71.5 to 72.5 Fit out-of-fold, against 70.7 now. The 6.2 points to 76.9 split as:

- more data: 0 to 0.5;
- a richer model on the same inputs: 0 to 0.3;
- new inputs: 0 to 0.5, unproven;
- noise no model can remove: about 4.5 to 5.5.

About 25% of sets have a top-two margin under 0.5, and there Y1 is 48 to 53%: the misses are near coin flips. Per-set log loss (stored in `build/loop-score/<commit>.json`) shows progress that Y1 cannot.

## Approaches, ranked by gain per cost

1. Refit with the 413 new matches on disk: about 300 to fit, the newest 100 or so plus fresh held back. No fetch, about 9 min refit plus 2 to 6 min feature cache. Expected +0 to 0.5; it follows the play after Dec 10 and cuts the New Test SE from 0.88 to about 0.45.
2. Close-call handling (tie margin, showing coin flips as such): no Y1 gain; either-card rose 73.9 to 75.5 at tie 0.3.
3. The re-roll call: agreement 78.70 against never re-rolling, 39.5% on sets the player re-rolled; 10 of the user's 31 not-followed drafts are re-roll calls. Y1 cannot see it.
4. Game minute as an input: under +0.3 expected, and needs a clock read in the game (unverified).
5. More fetch: about 104 matches an hour, about 13 h to double Fit, 0 to 0.3 per doubling.
6. Trees, interactions, more per-hero terms: measured about 0; trees take 25 to 40 kB of the 56 kB left. Ruled out.
7. Full pick-order or sequence target: ruled out at 2,400 matches.

## Practices that carry over

- Never fit on Test unless the windows are redefined on purpose; choose on the paired 5-fold Fit score (floor 0.1 to 0.3); report frozen, fresh and New Test separately with a 2 SE bar.
- Re-roll agreement on 1,000 fixed sets; replay the user's 177 drafts; add to the rule system rather than replace it.
- Ruled out as targets or gates: the 76.9 ceiling, golden and the quick yardstick as loop gates.
