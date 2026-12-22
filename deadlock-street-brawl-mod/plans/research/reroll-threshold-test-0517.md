# Is any re-roll threshold backed by evidence, and what replaces a pinned one (0.5.17)

Answers: does the 0.25 / 0.05 re-roll threshold give better advice than other values, what re-roll rule has no hand-set number, the value of keeping the re-roll by round and set, how each rule does on the named calls.

Researcher pass of 2026-12-16, 11:23 to 11:34 AM ET. Scratch `/tmp/claude-1000/s/975846445388/scratchpad/group-r/` (`r.mts`, `a.mjs`, `out-a.txt`, `main.json`, `fit.json`, `tune.json`). In every rule the card taken is the one with the highest base win value. Gap d = expected best pick-model utility over 600 redealt sets less the best held utility.

## No measured set has two re-rolls left

0 of 6,000 Fit and Tune sets, 0 of the 1,000-set sample and 0 of the 453 logged choices (129 with none left, 324 with one). `rowsOf` (`scripts/train/sets.ts:91`) computes the count as 1 less the re-rolls used. The 0.05 branch never fired on anything measured.

## The rules on one table

Sample: re-roll rate / round 4 / re-roll agreement / whole action / kind iii / kind iv (players 21.1%, round 4 28.4%). Logs: kind iii / kind iv / matches his action of 453.

| Rule | Sample | Logs | Named calls, 10 seeds |
|---|---|---|---|
| theta 0 | 23.7 / 24.2 / 75.6 / 50.9 / 8 / 38 | 8 / 4 / 303 | all right |
| theta 0.137 | 19.4 / 16.6 / 76.5 / 51.1 / 9 / 28 | 8 / 3 / 299 | all right |
| theta 0.25 | 16.3 / 13.7 / 77.0 / 50.8 / 9 / 21 | 8 / 2 / 297 | all right |
| keep value | 20.6 / 17.1 / 76.7 / 51.3 / 8 / 29 | 8 / 2 / 306 | all right |

Example 9 (Kelvin round 4, set 2) has gap +0.867 to +0.965 against a keep value of 0.204; the take examples have gaps of -1.75 to -1.29.

## The keep value

A recursion on the gap d of real Fit sets with a re-roll left: on set 3 the threshold is 0; on set 2 it is K3 = the mean of max(0, d) over the round's set-3 sets; on set 1 it is K2 = the mean of max(d, K3) over the round's set-2 sets. Pick-model units, SE in brackets, from 2,000 Fit sets:

| Round | Set 2 (K3) | Set 1 (K2) | Sets behind it (set 3 / set 2) |
|---|---|---|---|
| 1 | 0.114 (0.040) | 0.162 (0.030) | 65 / 29 |
| 2 | 0.098 (0.018) | 0.199 (0.015) | 249 / 309 |
| 3 | 0.136 (0.019) | 0.214 (0.011) | 238 / 369 |
| 4 | 0.204 (0.035) | 0.286 (0.017) | 158 / 206 |
| 5 | 0.274 (0.054) | 0.347 (0.019) | 111 / 140 |

## The gap holds up on real re-rolls

1,092 real re-rolls with the redealt set on record: predicted gap -0.053, realised +0.047, slope of realised on predicted 0.995; no bucket falls short of its prediction. One pick unit is about 0.15 win-value logits. This shows the deal model is right in pick units; it cannot show that a utility gap across two sets is value.

## Sweep of theta from -0.5 to 0.6 (4,000 Tune sets, repeated on 2,000 Fit sets)

- Re-roll agreement (62.7% to 78.6%) and kinds iii + iv (117.8 to 25.5 per 1,000) only improve as theta rises: they reward re-rolling less without limit and cannot pick a number. That is why the agreement loop landed on 0.25.
- The win model's own value of the call is flat from -0.2 to 0.1 and loses from 0.2 upward at 2.5 SE or more a step.
- Realised win gain of players' own re-rolls, net of the token value, turns positive between -0.4 and -0.1 (selection-biased).
- Theta 0 against 0.25, paired on Tune: re-roll agreement -3.33 points (SE 0.44); kinds iii + iv +1.45 points (0.19); win-model value +0.0021 a set (0.0008).

## Answers

- A: no specific threshold gives measurably better advice than its neighbours. No measure with a best point puts it near 0.25.
- B: the keep value is the best-supported form with no fitted constant: re-roll when the gap exceeds the value of keeping the re-roll for the round's later sets. Against theta 0 on Tune: re-roll agreement +2.05 points (SE 0.28), kinds iii + iv -0.73 points (0.13), same win-model value. Against 0.25: win-model value +0.0023 (0.0007), 7.3 more bad-kind calls per 1,000 (1.3), nearly all kind iv. Re-roll rate 21.8% on Fit and Tune (players 20.8%).
- C: decide on gap less keep value with no extra margin; a margin is warranted only for a cost outside the model.

## Not verified

Round-win check of these rules; a keep value for two re-rolls left (no data; the right value is the second token's marginal value, smaller); set-1 values rest on set-2 and set-3 sets because set-1 sets are thin; the win-model value favours rules near the win-value call and is not independent evidence.
