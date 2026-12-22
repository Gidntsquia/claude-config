# Why the Dec 15 agreement loop raised the numbers so little

Answers: why did the agreement loop gain so little, how was its 5.32 score made up, Y1 by release from 0.5.8 to 0.5.16 on the same sets, what is inside noise, which research practices the loop skipped, did the new-window fetch finish, which logged drafts changed.

Researched Dec 15, 11:02 to 11:03 PM ET.

## Y1 by release

Frozen Test is 12,038 sets of 368 matches, the same sets from 0.5.8 on. Fresh Test is 6,181 sets of 156 matches.

| Release | Frozen Y1 (SE) | Fresh Y1 (SE) | Gain over previous | Gain over 0.5.8 |
| --- | --- | --- | --- | --- |
| 0.5.8 rule call | 58.76 (about 0.45, not stored) | not measured | n/a | 0 |
| 0.5.9 first fit | 69.59 | 70.61 (derived) | +10.82 (paired SE 0.44) | +10.82 |
| 0.5.10 logit | 70.34 (0.42) | 71.43 (0.62) | +0.75 frozen (0.23), +0.83 fresh (0.40) | +11.58 |
| 0.5.11 to 0.5.15 | 70.34 | 71.43 | 0, same calls | +11.58 |
| 0.5.16 loop | 70.67 (0.41) | 70.99 (0.63) | +0.33 frozen, -0.44 fresh (paired SE 0.29) | +11.91 frozen |

- New Test, 52 matches: 70.36 to 70.67, SE 0.88.
- Real gains: 0.5.9 (about 25 SE) and 0.5.10 (3.2 SE frozen, 2.1 SE fresh). Everything since 0.5.10 (Dec 11) is inside noise.
- The loop's 70.51 to 70.73 is 5-fold on Fit, not held out, and does not compare with Test.
- Until Dec 10 a tie at 2 decimals counted as a hit; now Y1 is the first card only.
- Frozen Test was read every release and used for ship choices, so it is slightly optimistic.
- Sources: `plans/archive/EVAL-2026-12-10-0-5-9-fitted-scorer.md:17`, `EVAL-2026-12-11-0-5-10-higher-hit-rate.md:13`, `plans/research/yardstick-why.md:31`, `data/yardstick.json`, `report/calls-proof.md`.

## Baselines and the ceiling

- Frozen Test: random 34.71; plain rule call 58.76; per-card fit 68.22.
- The 76.9 ceiling: 570 groups with the same hero and the same three cards seen at least twice (1,171 sets, Dec 10 data); taking each group's majority card in hindsight hits 76.9%. It is in-sample (inflated by groups of two), ignores round, Enhanced and owned items, and was never recomputed. A second method (pair agreement) gives 70 to 80%.
- Unverified: Y1 of always taking the highest-tier card (no file has it; `grep -rn -i "highest.tier" plans/research plans/archive` finds only `call-fix-evidence.md:34`, a slice of 465 sets at 53.5%).

## How the 5.32 was made up

- Rule: reference score, plus dY when |dY| is at least 2 paired SE, plus dR when |dR| is at least 2 SE, counted 1:1 (`scripts/train/loop-score.ts:25,184,196`).
- 5.32 = Y1 0.22 (4%) + re-roll 1.70 + 1.90 + 1.50 (96%).
- `Target: 5` stands in the Dec 15 plan with no source; the headroom research had proposed frozen 71.0 and fresh 72.0, about +0.7 Y1 (`agreement-loop-headroom.md:47`).
- The loop ran 6:06 to 6:38 PM ET, 0.54 h of 4 h.

## Re-roll agreement

- Test, 1,000 sets: 66.1% (mod says re-roll on 35.2%) to 76.8% (18.7%, SE 1.3). Never re-rolling: 78.5%. Players re-rolled 21.5%.
- Loop sample, sets the player re-rolled (205): 59.51 to 39.51. Sets where he took a card (795): 77.23 to 88.81. Overall 73.60 to 78.70; never re-rolling 79.5.

## The 12 candidates

- 9 changed the model, 3 changed a re-roll threshold.
- Model changes: 5 shrinkage tweaks (r1-c1, r1-c2, r2-c2, r3-c2, r4-c1), 4 inputs or model form (r1-c3, r2-c3, r3-c3, r4-c2).
- dY against its floor: r1-c1 -0.10/0.13; r1-c2 +0.15/0.12; r1-c3 +0.22/0.14 (kept); r2-c2 -0.06/0.12; r2-c3 -0.11/0.13; r3-c2 +0.06/0.16; r3-c3 -0.10/0.13; r4-c1 +0.02/0.13; r4-c2 -0.03/0.09. 2 of 9 cleared the Y1 floor.

## Causes, ranked

1. Re-roll points counted 1:1 with Y1 points and Target 5 could not be reached on Y1 alone, so 5.10 of 5.32 came from re-roll; the loop passed in 32 minutes with 3.5 h unused.
2. The re-roll gain is mostly calling re-roll less; agreement where the player re-rolled fell 20 points, and the end state is still below never re-rolling.
3. The gains tried were the size of the floor: floors 0.09 to 0.16, predicted gains 0.05 to 0.2; on Test (SE 0.41 to 0.63) +0.22 cannot be seen.
4. The candidates were small tweaks to one linear logit; 5 of 9 retuned L2 near a grid already searched (2 to 16 gave 69.15 to 69.73).
5. The fit was held to 1,337 old-window matches by the plan, while the research measured about +0.3 Y1 per doubling of matches.

Against these: 3 keeps in 12 is the expected keep rate, and the stop was the Target, not a lack of ideas.

## Practices the loop did not follow

- The score was meant to be cross-validated log-likelihood with Y1 as a guard (`agreement-loop-design.md:48`); the loop scored Y1 and printed log loss as "not scored".
- Re-roll agreement was meant as a "not lower" guard (`agreement-loop-metric.md:54`); it became an equal term. The 0.5 to 2 times rate band was too wide to stop silence winning.
- The research target was +0.7 Y1; the Target became 5 mixed points, so the stop rules never came into play.
- The refit with new-window data was excluded by the plan; the purchase-time label tie-break (about 9% more labelled sets, about +0.1) was never tried.
- Enhanced is still miscalibrated beyond 2 SE (predicted 75.8, kept 79.1) and was never targeted.
- New Test at 300 or more matches as the untouched final check is available now and has not been read.

Followed: paired 5-fold inside Fit, 2 SE keep floor, slices before each round, an idea log, one change per candidate, Test read once at the end, score scripts locked by the guard.

## The fetch

- Finished: last log line "21:51 ET done: 413 matches in build/train/drafts-new.jsonl.gz"; 455 of 2,000 demos worked through.
- The file: 413 matches from Dec 10 5:15 PM ET to Dec 15 2:32 PM ET, 2,394 qualifying player-matches, 20,550 sets, 16,208 with a kept card. None fitted on. The loop report's new-matches line used 52 of them.
- `npm run calls:proof` now stops until `data/calls-before.json` is remade (`plans/WORKER_NOTES.md:37` of Dec 15).

## His 177 logged drafts

- 28 missed before, 31 after: 12 misses became follows, 15 follows became misses.
- 14 of the 15 new misses are drafts where he re-rolled, the old call said re-roll and the new one says take: 0.5.8 D2, D9, D15, D32, D41, D59, D69, D71; 0.5.11 D3; 0.5.12 D2, D7; 0.5.14 D3, D6; 0.5.15 D5. The 15th is 0.5.13 D8 (he took Weapon Shielding; call went take to re-roll).
- Of the 12 new follows: 8 went re-roll to take where he took, 2 went take to re-roll where he re-rolled, 2 are tie changes.

## What he has said about the calls

- Dec 9: "The choices that the advisor suggested made sense except for draft 1 and draft 8; I'm not sure why Greater expansion was valued over spirit burn when spirit burn is a 6.4k vs a 3.2k and its one of the strongest items in the game in general".
- Dec 9: "We shouldn't break ties ... I wanted the 0.5.8 system augmented with top player data instead of using all data, which should strictly improve it".
- Dec 10: "This looks good ... I expect that we'll need to pull in more matches".
- Dec 11: "It looks like trees are the best in every category"; "Let's stick with Logit. It's close enough and seemingly more space efficient".
- Dec 15: "improve the decisions--check my latest game logs".
- No EVAL exists yet for the loop or 0.5.16.
