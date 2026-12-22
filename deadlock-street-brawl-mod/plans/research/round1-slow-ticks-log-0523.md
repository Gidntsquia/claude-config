# Round-1 slow ticks in the 0.5.22 match log

Answers: where the 112 slow ticks of round 1 fall in the 0.5.22 match, what the log rules out as their cause, round 1 beside 0.5.21 and 0.5.20, why "ticks of 8 ms or more" misses the estimate's slices, which log fields are missing to place a slow tick.

Source: `plans/ev18/console-0522.log`, `plans/ev18/console-0521.log`, `logs/console-2026-12-16-1827.log`; read Dec 17, 2026, 7:05-7:12 PM ET. The console clock is ET.

## The perf lines of the 0.5.22 match

Fields as logged: t, round, steps, avgMs, maxMs, over8ms, hiddenTicks, hiddenMs, hiddenS, waitTicks.

| Line | Window | steps | avgMs | maxMs | over8ms |
| --- | --- | --- | --- | --- | --- |
| "Round 1" (before the cards, 18:47:50-18:47:57) | 7 s | 49 | 1.92 | 52 | 2 |
| "ROUND 1" (18:47:57-18:52:23, 43.7 s visible) | | 697 | 2.96 | 46 | 112 |
| "ROUND 2" (12.1 s visible) | | 196 | 1.04 | 10 | 1 |
| "ROUND 3" (25.4 s visible) | | 418 | 1.00 | 17 | 1 |

- Lines 4790, 5281, 5528, 5943. Round 4 has no perf line: a session's last round is never logged, so its 4 drafts are missing from the 116.
- The 52 ms tick is in the pre-cards window, not in ROUND 1 (whose longest is 46).
- The tick rate is the same in every round (15.9 to 16.5 a second). Round 1's 697 steps come from its length (the user sat 7 s on draft 3 and 17.1 s on draft 4), and length does not explain the 112.
- Round 1 slow ticks: 2.56 a second; if the other ticks took 1 ms, the 112 averaged about 13 ms each (inferred).

## Round 1's drafts

engineMs / aheadMs / wallMs / slices / ms; all opened by `CitadelItemDraftEnterState`.

- Draft 1, 18:48:04, re-roll left: 6 / 117 / 18 / 1 / 626
- Draft 2, 18:48:10, re-roll left: 50 / 717 / 134 / 1 / 1254
- Draft 3, 18:48:13, re-roll left: 10 / 754 / 25 / 1 / 1221
- Draft 3 redraw, 18:48:20, rerolls 0: 26 / none / 37 / 1 / 8228
- Draft 4, 18:48:22, no re-roll left: 3 / 14 / 18 / 1 / 640

aheadMs sums: round 1 1,602; round 2 351 (150, 107, 94); round 3 427 (207, 112, 108); round 4 499 (248, 124, 125, 2). Lines 4811, 4884, 4930, 4962, 4969.

The user re-rolled once in round 1 (draft 3 became draft 4); no `SBH reroll` line was written for it.

## What the log rules out

- The pill walk: all 4 `SBH pips` lines of the draft have `slices` 0 and walk.walked 0. It did no work in this match, nor in 0.5.21.
- Bonus asks: none in round 1 (the 3 pairs are in rounds 2 and 4).
- Redraws: 1 line in round 1.
- The round's length: same tick rate as later rounds.
- Hovering: 0.5.21's round 1 had 1 hover and 30 slow ticks; its round 2 had 5 hovers and 4.

## What the log cannot say

None of the 112 can be placed in time; the log gives one total per round. Hidden ticks are not counted (`tick()` returns from the hidden branch before `perf.slow++`, `src/draft/main.ts:61-81`), so all 112 fall in 18:47:57-18:48:40.

## The count misses the estimate's slices

The ahead estimate's slices run from their own `$.Schedule(0, go)` (`src/draft/panorama/sliced.ts:12-28`) outside `tick()`, so they reach none of steps, maxMs, over8ms. At 10 ms a slice, round 1 held about 160 of them (aheadMs / 10; inferred, the slice count of ahead jobs is not logged) against about 35 and 43 in rounds 2 and 3. Those frames are the likeliest thing felt as the cards came out, and the counter does not see them.

## Round 1 in three builds

| Build | "ROUND 1" steps | avgMs | maxMs | over8ms | visible s | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| 0.5.22 | 697 | 2.96 | 46 | 112 | 43.7 | above |
| 0.5.21 | 267 | 4.78 | 232 | 30 | 20.9 | later rounds 4, 12, 6; new-set engineMs 458, 492, 375 |
| 0.5.20 | 759 | 8.95 | 794 | 8 | 58.1 | pill walk 22,139 panels in 724 ms; ROUND 2 over8ms 8, maxMs 873 |

Round 1 was the heaviest round in 0.5.21 too.

## Fields a log would need

1. A line per slow tick: t, ms, draft, phase (pre-cards, names known, revealed, picked, idle), ms split by part (reads, ahead, advise, drawPlates, layout, pollHover, watchPips, bonus ask), gap since the previous tick.
2. A line per ahead or landing job: kind, draft, start, end, slices, workMs, longest slice, restarts, how it ended (done, replaced, closed).
3. A frame-gap measure: the longest gap between scheduled callbacks, or a count of gaps over 33 ms.
4. An `SBH perf` line for the last round.
5. An `SBH reroll` line for every re-roll.
