# Candidate fixes to the 0.5.17 draft call, measured the same way

Answers: which fix to the draft call gets the user's named sets right, what each does to the re-roll rate, to agreement with strong players and to round wins, does a pull toward players' picks help winning, how the error of a card score grows with rounds left, what each fix needs to ship.

Researcher pass of 2026-12-16, 9:39 to 9:44 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-j/` (`a.mts`, `b.mts`, `b2.mts`, `n.mts`, `out-a.txt`, `out-b-a.txt`, `out-b-b.txt`, `out-b-c.txt`).

## Candidates

"Base" = shipped scores + the value of keeping the re-roll + rounds weighted by the chance they are played (round 4 0.707, round 5 0.414).

- V0: shipped 0.5.17.
- V1: base, shipped margin (0.077 with one re-roll left).
- V2: base, tie = k times tau for k rounds left, re-roll when the gain after the token value exceeds c times k times tau (c 0.5, 1, 1.5).
- V3: V1 with the free hero-item part scaled by f.
- V4: V3 + V2 margins.
- V5: base + lambda times log(kept share of the card on that hero), kept shares from 43,810 high-elo Fit replay sets, smoothed as (kept + 20 p0) / (offered + 20).
- V6: V4 + V5.

Shared setup: f = 0.9, tau = 0.037 (Tune, cells with 2,000+ rounds, players zeroed). The V0 rebuild matches `replayCall` on 999 of 1,000 sample sets and all 408 logged choices.

## The shrink factor, chosen on Tune

Tune log-loss with players at f 0.6 / 0.7 / 0.8 / 0.9 / 1.0: 0.610805 / 0.608626 / 0.607313 / 0.606845 / 0.607193; minimum at 0.907. f 0.9 is 0.00035 better than f 1 (SE about 0.00003). Players zeroed: minimum 0.882. The free part is about 10% too large on Tune, not the 20% read on Held-out. Not explained: the f 1 loss (0.6072) differs from the table's stored tuneLoss of 0.6084.

## Error of a card score by rounds left (Tune)

Per-round tau: r1 0.054, r2 0.035, r3 0.029, r4 0.042, r5 0.058. A cell's misfit is close to the same in each round (adjacent-round correlation 0.78 or more), so summed error grows nearly linearly in k:

| Rounds left k | SD of summed error | k times mean tau | With round weights |
| --- | --- | --- | --- |
| 2 | 0.097 | 0.100 | 0.074 |
| 3 | 0.118 | 0.129 | 0.075 |
| 4 | 0.145 | 0.164 | 0.106 |
| 5 | 0.178 | 0.218 | 0.144 |

V2's 0.037 k gives 0.074 / 0.111 / 0.148 / 0.185.

## The user's four named sets

| Set | Wanted | V0 | V1 | V2 c1 | V3 | V4 c1 | V5 (all) | V6 (all) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Example 3, Infernus r3 | Rapid Recharge Enhanced | re-roll | take it | take it | take it | take it | take it | take it |
| Example 7, Kelvin r2 | either cooldown card | re-roll | re-roll (0.078 against 0.077) | Rapid Recharge | re-roll | Rapid Recharge | Rapid Recharge | Rapid Recharge |
| Example 9, Kelvin r4 | re-roll | Toxic Bullets | Healing Nova (by 0.001) | Healing Nova | Toxic Bullets | Toxic Bullets | Toxic Bullets | Toxic Bullets |
| Solomon r2, no token | Spirit Burn | Spirit Burn | Spirit Burn | Spirit Burn | Spirit Burn | Spirit Burn | Spirit Burn | Spirit Burn |
| Right | | 1 of 4 | 2 | 3 | 2 | 3 | 3 | 3 |

V2 and V4 at c 0.5 re-roll example 7; at c 1.5 they take Rapid Recharge. No candidate re-rolls example 9.

## Re-roll rate, 1,000-set sample

Players re-roll 21.1% (round 4: 28.4%). Overall / round 4 / re-roll agreement / whole-action agreement:

| Candidate | Overall | Round 4 | Re-roll agreement | Whole action |
| --- | --- | --- | --- | --- |
| V0 | 36.4 | 31.8 | 65.7 | 45.4 |
| V1 | 23.5 | 14.2 | 72.8 | 47.6 |
| V2 c0.5 | 27.3 | 20.4 | 72.0 | 47.8 |
| V2 c1 | 20.7 | 14.2 | 74.6 | 48.7 |
| V2 c1.5 | 14.5 | 11.8 | 76.4 | 48.4 |
| V3 | 23.2 | 13.3 | 72.5 | 46.6 |
| V4 c1 | 19.6 | 13.7 | 74.9 | 48.2 |
| V5 lambda 0.1 | 24.9 | 17.5 | 73.6 | 50.4 |
| V5 lambda 0.4 | 28.4 | 24.2 | 74.3 | 54.2 |
| V6 c1 lambda 0.1 | 20.9 | 17.5 | 76.2 | 51.8 |
| V6 c1 lambda 0.4 | 24.4 | 23.2 | 76.1 | 54.1 |

With a k times tau tie, a tie is shown on 31.4% of sets, against 13.1% now.

## Agreement of the taken card with what high-elo players kept

15,163 Tune-window replay sets (538 matches), SE clustered by match. V0 60.85% (0.41). Paired differences: V1/V2 -0.20 (0.12); V3/V4 -0.72 (0.14); V5 lambda 0.05 / 0.1 / 0.2 / 0.4 +1.62 / +2.75 / +3.99 / +5.49; V6 about the same as V5.

## Win-side measure

912 replay matches joined to the round data. On sets where a candidate's call differs from V0's: round-win share of players who did the candidate's action less those who did V0's. V1 +0.8 points (SE 3.8); V2 c1 -0.5 (3.4); V3 +1.7 (3.5); V4 c1 +0.2 (3.2); V5 lambda 0.05 -3.4 (3.7), 0.1 -1.5 (3.2), 0.2 +0.9 (2.7), 0.4 +0.6 (2.2); V6 c1 lambda 0.4 +1.7 (2.1). No difference reaches 2 SE: the join has too few sets to tell candidates apart on round wins, and it compares players who chose differently, so it is confounded.

## Enhanced sets (one Enhanced card, token left)

Take Enhanced / re-roll / plain; players 59.7 / 28.1 / 12.1. V0 50.7 / 41.1 / 8.1; V1 57.2 / 32.5 / 10.3; V2 c1 59.1 / 29.5 / 11.3; V3 57.8 / 32.6 / 9.6; V4 c1 60.1 / 29.6 / 10.3; V5 lambda 0.1 58.6 / 32.6 / 8.8; V6 c1 lambda 0.1 61.5 / 29.8 / 8.7.

## The user's logged drafts

408 unique logged choices (the earlier 537 counts drafts, not choices; not reproduced). V0: take 286, re-roll 122; matches what he did on 260.

| Candidate | Re-roll to take | Take to re-roll | Take to another card | Of the 15 Enhanced sets fixed | Matches his action |
| --- | --- | --- | --- | --- | --- |
| V1 | 48 | 0 | 4 | 6 | 272 |
| V2 c1 | 62 | 0 | 4 | 6 | 271 |
| V3 | 49 | 0 | 8 | 5 | 273 |
| V4 c1 | 64 | 0 | 8 | 6 | 272 |
| V5 lambda 0.1 | 48 | 1 | 14 | 6 | 279 |
| V5 lambda 0.4 | 53 | 5 | 38 | 7 | 288 |
| V6 c1 lambda 0.2 | 59 | 3 | 21 | 7 | 292 |

## What each needs to ship

- V1: code in `call.ts` (token value) and two round weights in `win-table.ts` or the table facts (about 30 bytes). No refit.
- V2: `call.ts` code plus one number, tau (about 12 bytes); the shipped `tie` is no longer the margin.
- V3 / V4: `termsOf` (`scripts/train/rounds/fit.ts:104`) scales the free part by f and the table is repacked; through the script that is `-- --bootstrap-only` (about 90 minutes). No refit. Table size not measured, expected about the same.
- V5: a second packed table. Kept shares for 9,699 hero-card cells: 170,698 bytes as sparse JSON; dense integers about 76,420 bytes, plain cards only about 38,000. Past the 40,000-byte cap of `win-table.json`, so a separate file; vpk room is 123,632 bytes. Also needs a script that builds it from Fit replay sets.
- V5b (pick probability from `data/fit-table.json`): not computed.

## Answer A: most named sets with a win side no worse

V2 c1, V4 c1 and V5/V6 each get 3 of 4 with no refit. None is measurably better or worse than V0 on round wins. V2 c1 keeps Healing Nova on example 9 and re-rolls 20.7% (players 21.1%); it gives up round-4 re-rolls (14.2% against 28.4%), turns 62 logged re-rolls into takes and fixes 6 of the 15 Enhanced sets. V4 c1 turns example 9 back to Toxic Bullets and costs 0.72 points of take agreement. Researcher's recommendation: V2 c1.

## Answer B: no data-derived candidate re-rolls example 9

The closest is V6 c0.5 lambda 0.4 at +0.008 against 0.037. A log kept-share pull lowers the redealt cards about as much as the cards on screen, so the re-roll gain gets more negative. With the prior of 20 the pull keeps Toxic Bullets on top: Kelvin was offered it 15 times in Fit and kept it once, while across heroes it is kept 644 of 1,988 times. A prior of 2 or 0.5 makes Healing Nova the take, still no re-roll.

## Answer C: the pull toward players' picks shows no win benefit

Agreement rises for certain (+1.6 to +5.5 points, 10 SE or more); round wins on the changed sets move -3.4 to +0.9 points with SE 2 to 4. On this evidence it is imitation with no shown win gain, and it needs a second table.

## Answer D: practices

Factors on Tune (f 0.9 was); Held-out has now been read again by the win-side measure. Keep a change only at 2 paired SE: f 0.9's log-loss gain and V5's agreement gain pass, no win-side difference does. The Bayes decision rule favours shrunk scores (V3) over a c times k times tau margin, which is a significance-test margin; c 1 is defensible only as about one honest SE, which does grow like k. The 40,000-byte cap rules V5 out of `win-table.json`.
