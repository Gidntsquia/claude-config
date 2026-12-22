# Re-roll rules tested on fresh draft 8 of the 0.5.19 page

Answers: which re-roll rule makes the mod re-roll a set with no good card (Infernus round 5 set 1, Magic Carpet), what each rule costs in named calls, page drafts, re-roll rate, agreement with players and re-rolls past a good card, does the good-sign block matter, what was tried before.

Researched Dec 16, 2026, 4:48 PM ET. Rules were computed after the fact from the `Call` fields (gap, keep, signs, scores, expected, best); "shipped" reproduced `call.reroll` on every set (0 mismatches). Held-out named entries were not run.

## Draft 8

Infernus, round 5, set 1, 1 re-roll left. pickGap +0.148 at seed 0, +0.118 to +0.225 on seeds 1 to 10; keepValue 0.421 (`keepValue`, `src/draft/core/call.ts:73-77`). Best win-value card and take are both Magic Carpet, 0.33, sign `+`; Spellslinger 0.24 `+` is behind the band; Glass Cannon 0.00 `-`. The re-roll is stopped by `pick.gap > pick.keep` being false at `call.ts:104`. `GOOD_SIGNS` did not act: no card on the set is `++` or `+++`. The user re-rolled this set in his own log (console-2026-12-08-0254.log draft 28).

## Re-roll rates today

- 1,000 Test sets (`report/calls-proof.md`, "Re-roll agreement"): shipped 9.0% re-roll, players 18.5%, agreement 79.1%; never re-rolling agrees 81.5%.
- 1,000 fold-0 Fit sets, seed 14, rerun: shipped 9.6%, players 20.2%, agreement 76.8%. This sample is not the stored `build/loop-score/reroll-sample.json` (the rows have changed).
- The user's 408 logged choices with every card scored: shipped 7.6%, user 17.9%, agreement 83.8%.

## The "102 logged drafts" line

It counts logged draft lines (23 logs, 1,281 win calls, 843 with a re-roll left) where `c.take && c.gap > c.keep` (`scripts/train/calls-proof.ts:125-131`). Under the shipped rule such a take can only come from the `GOOD_SIGNS` block, so the 102 are the sets where the block stopped a re-roll. Draft 8 is not one of them.

## Rules compared

Named = the 19 visible calls under seeds 1 to 10. Page = the 20 drafts of the 0.5.19 page.

| Rule | Draft 8 re-rolls | Draft 19 | Named misses | Other 18 page drafts changed | Fit-sample re-roll rate | Fit-sample agreement | Logs re-roll rate | Logs agreement with the user | Logged calls changed |
|---|---|---|---|---|---|---|---|---|---|
| shipped | no | take Cloak | 0 | 0 | 9.6% | 76.8% | 7.6% | 83.8% | 0 |
| (i) no good-sign block | no | re-roll | 0 | 0 | 27.2% | 76.0% | 17.6% | 87.5% | 41 |
| (ii) block on the take's sign | no | take | 0 | 0 | 11.4% | 77.8% | 8.3% | 84.6% | 3 |
| (iii) block only on `+++` | no | take | 0 | 0 | 22.9% | 75.5% | 14.7% | 86.0% | 29 |
| (iv) block only when the take is good and is the best | no | take | 0 | 0 | 14.7% | 77.3% | 9.8% | 85.5% | 9 |
| (v1) shipped, or re-roll when no card is `++`/`+++` and pickGap > 0 | yes, all 11 seeds | take | 0 | 0 | 11.0% | 76.0% | 9.1% | 83.8% | 6 |
| (v2) shipped, or re-roll when no card is good and the expected best win value is above the best now | yes | take | 0 | 1 (draft 11 becomes a re-roll) | 17.7% | 71.1% | 17.2% | 77.7% | 39 |

(v4), v1 with both tests, and (v5), the keep value dropped whenever the best card is not good, give v1's numbers except v4's sample rate of 10.7% and agreement of 76.3%.

## Re-roll calls past a good card

Re-roll calls made while a `++`/`+++` card is on the table (Fit sample / logs): shipped 0 / 0; (i) 176 / 41; (ii) 18 / 3; (iii) 133 / 29; (iv) 51 / 9; v1, v2, v4, v5 0 / 0. On the page only (i) changes a call where a good card sits: draft 19, Cloak `+++`, where the user accepts either. In the sample players re-rolled 84 of the 176 sets the block stops (48%) and 157 of the 805 sets that have a good card (19.5%).

## Ranking

Rules (i) to (iv) do not touch draft 8, because it has no good card.

1. v1 (= v5): fixes 8; 0 named misses; 0 other page changes; 0 re-rolls past a good card; sample agreement -0.8 points (14 added re-rolls, players re-rolled 3 of them); logs agreement unchanged (6 calls flip, the user re-rolled 3 of those, draft 8 among them). Code only in `call.ts`, no new data. Its new number is 0, the threshold set 3 already uses.
2. v4: the same, at -0.5 points of sample agreement.
3. v2: fixes 8, flips draft 11, costs 5.7 points of agreement.

Under v1 drafts 9, 14, 17 and 19 stay inside what the user accepts (Spiritual Overflow, Greater Expansion, Superior Cooldown, Cloak of Opportunity).

## What v1 costs

On sets with no good card the shipped call already re-rolls 96 of 195 sample sets (49%) while players re-roll 45 (23%). v1 adds re-rolls in the one slice where the call already re-rolls twice as often as players. Dropping the keep value there has no data derivation: the keep value is real option value, and the earlier argument for dropping it (`no-good-card-signal-0517.md`, R3b) rested on a kept-share measure that does not hold on the sign-based slice. v1 or v4 is a structural choice, not a measured one.

## Earlier practices that apply

- Decide on gap less keep value, with a margin only for a cost outside the model (`reroll-threshold-test-0517.md`).
- Re-roll agreement rewards re-rolling less without limit: report it as a guard, never as the target.
- Never pick a cut-off on the named sets; R3b's cut was squeezed between 0.22 and 0.24 by one set.
- Tried and lost: theta sweeps (0, 0.137, 0.25); margins of 0.1 to 0.2 with no source; win-value-only re-roll rules (36% rate); the kept-share table (23,904 bytes, does not fit the vpk).
- `take-rules-13-named-0518.md` kept the `++` block because removing it re-rolled F18 past a kept Torment Pulse.
- Keep a change only at 2 or more paired SE; replay the logged drafts and list the flips; run `golden --diff` and `yardstick -- --update` after any change under `src/draft`.

Note: this pass gave the vpk's room as 3,228 bytes; `loop-supply-0519.md` measured the built file at 1,859 bytes under the cap.
