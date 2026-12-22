# Re-roll box: why "Best card now" matches no card's hover total (0.5.13)

Answers: Why does the re-roll hover box's best-now number differ from every card's hover total? Which scale each number is on, today's logged drafts, what tests miss it, ways to make them equal.

Checked 2026-12-12, 8:57 PM ET, by the researcher (file reads and a scratch script over the game's console.log).

## Cause

Two different scorers, not rounding or units.

- "Best card now" is `best: round2(poolBest)` (`src/draft/core.ts:1673`), with `poolBest = max(pool.get(p))` (`core.ts:1598`). Each card's `pool` value is rules 8's re-roll scale: `ro.score - synergy - counter - upgrade + bonus - lack + win` (`core.ts:1546`), raised for an enhanced card that beats another (`core.ts:1592`). Unit: 0.5.8 points.
- `expected` is `odds.expected` from `freshDraw`, `rerollOdds`, `exactDeal` on that same scale (`core.ts:1620-1636`, `src/draft/draw.ts:153-179`).
- A card's hover total is `plate.score` = the fitted utility from `rankCall` (`core.ts:953-975`); `bucketRows` rows sum to it in cents (`core.ts:1179-1199`).
- `rankCall` copies `best` and `expected` unchanged from the 0.5.8 call; `main.ts:886` draws `rerollLines(shown.call)`; `rerollLines` (`core.ts:728-740`) heads the box "Re-roll points" but writes "Best card now", so it reads as the best card's score.
- On re-roll drafts the cards' model scores sit near -2 and the pool values near +2.
- Two smaller points: `poolBest` is the max over the three cards and need not belong to the card with the highest plate score (`core.ts:1597-1603`); with no fitted table it still would not equal the 0.5.8 plate score, because the pool leaves out synergy, counter and upgrade.

## Today's match

The 0.5.13 match (started 8:33 PM ET) is in `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log`, not yet in `logs/`. The re-roll box was hovered in drafts 5, 10 and 16.

| Draft | Cards (model score) | best | expected | gain |
| --- | --- | --- | --- | --- |
| 5 | Spirit Snatch -2.01, Berserker -1.88, Cultist Sacrifice -2.06 | 2.07 | 2.58 | 0.51 |
| 10 | Inhibitor -1.65, Vampiric Burst -2.16, Silencer -1.74 | 2.10 | 2.90 | 0.80 |
| 16 | Crippling Headshot -2.01, Capacitor -2.98, Crushing Fists -2.53 | 1.83 | 2.83 | 0.99 |

Draft 10 is the user's "2.1 something". Drafts with no re-roll call differ too (draft 2: 2.51 against a top card of 1.89; draft 14: 3.64 against -0.48). Every card's rows sum to its own logged score.

## What checks it today

Nothing. `src/draft/__tests__/v0513.test.ts:51-79, 166-169` checks six lines, best + gain = expected, and nulls. `scripts/boxes-page.ts:93-110` prints the box beside the logged values and compares neither with the card totals. `scripts/train/yardstick.ts` does not read `best`, `expected` or `rerollLines`.

## Ways to fix it (take, tie and re-roll calls unchanged in all)

- A. Model units. "Best now" = the top plate's `score` (equal to its box total by construction). "After re-roll" = the expected best model score over re-rolled sets. Inputs 48 and 49 depend on the whole set, so each deal goes through `cardsOf10` + `scoreSet`: either a set scorer at `exactDeal`'s leaf (`draw.ts:160-165`; `engineMs` already reaches 975 ms in today's log) or a seeded Monte Carlo like `HOLD_DEALS` = 600. The model gain can come out negative on a re-roll call, because the call itself still comes from 0.5.8 points.
- B. Drop the "Best card now" and "Expected best" lines; show gain, hold value and better-card share, labelled as re-roll points. Cheap; no number left to compare with the cards.
- C. Keep 0.5.8 points and add the card's re-roll-scale value to its own box. Breaks the practice of never mixing the two scales in one box (`core.ts:1151`, `plans/research/reroll-hover-0513.md`).
- D. Rescale 0.5.8 gain into model units with a fitted factor. No defined mapping; would mislead.

Researcher's recommendation: A with a seeded Monte Carlo and a test that the box's best line equals the top plate's cents, if engine time allows; otherwise B. Either way add that assertion to `v0513.test.ts` and `boxes-page.ts`.
