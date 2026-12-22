# Grading draft calls by how bad a miss is (0.5.17)

Answers: how to grade a draft call so a close pick costs little and a totally wrong item or a re-roll past a good item costs most, how often the shipped call and each re-roll variant make each kind of miss, how often strong players do, what causes the bad kinds.

Researcher pass of 2026-12-16, 9:47 to 9:51 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-l/` (`r.mts`, `g.mts`, `cells.json`, `out-g4.txt` the final run). Asked for after the user said: "We're treating each "misjudge" too harshly; often, two item picks are fine, or perhaps one is only slightly worse than another. A selection that is close to the best pick is much better than a selection of the totally wrong item, or a reroll call when a good item is available."

Candidates here are the variants of `reroll-rule-test-0517.md` (token value, rounds weighted, both, both with margins 0.1 / 0.15 / 0.2); the V1 to V6 candidates of `candidate-calls-compared-0517.md` were not graded.

## Definitions

- Kept share (KS): the share of offers of a card on a hero that high-elo players kept, Fit replay sets only, leave-one-out; a cell counts with 20 or more offers; a thin Enhanced cell falls back to the item's Enhanced kept share across heroes.
- Honest SE: rounds left times 0.037.
- Kinds: (i) same as the player; (ii) a different card that is close (kept share within 1.5 times, or model gap under one honest SE); (iii) a clearly worse card (kept share under 15% while a card of 35% or more was on the table); (iv) re-roll while a good card was on the table (kept share 35% or more, or an Enhanced card kept at 50% or more); (v) re-roll where the player also re-rolled or no good card was on the table; (vi) take where the player re-rolled, split by whether the taken card is good; other: a different covered card, neither close nor bad.
- Logged drafts: 453 unique choices from `logs/console-*.log`.

## References for "a good item"

- Kept share: 2,247 hero-card pairs with 20 or more offers, covering 71.2% of offers. Rank correlation with the raw Tune owner round-win difference 0.657, with the model's round-3 score 0.661.
- The user's own takes: no per-pair coverage (1 pair offered 20 or more times). His taken card is the best-kept card in 176 of 235 covered sets (74.9%); high-elo players 61.0%; the shipped top card 383 of 600 (sample) and 153 of 235 (logs).
- Owner round-win difference (Tune, same hero and round): full coverage, but correlates 0.74 with the model, so it is not independent of it.
- Plate letter: ranked by the model's own score, so not independent. Mean kept share by letter: S 0.438, A 0.311, B 0.172, C 0.078, D 0.037.

## How often two cards are both fine

Fit sets with two or more covered cards (34,035): the top two kept shares are within 1.5 times of each other in 38.5% of sets; one card dominates (twice the next or more) in 42.5%. About the same in every round.

## Kinds per candidate, 1,000-set sample

| Candidate | i | ii | iii | iv | v | vi good | vi other | other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 338 | 83 | 8 | 119 | 245 | 45 | 50 | 112 |
| token value | 382 | 101 | 10 | 85 | 170 | 51 | 65 | 136 |
| rounds weighted | 351 | 86 | 8 | 107 | 218 | 49 | 59 | 122 |
| both | 389 | 104 | 10 | 81 | 154 | 53 | 71 | 138 |
| both, margin 0.1 | 402 | 104 | 10 | 73 | 140 | 55 | 76 | 140 |
| both, margin 0.15 | 425 | 111 | 11 | 53 | 99 | 61 | 91 | 149 |
| both, margin 0.2 | 435 | 120 | 11 | 39 | 66 | 71 | 101 | 157 |

The order of candidates is the same under cut-offs 10/30/1.3 and 20/40/2 (shipped: iii 5, iv 148; iii 6, iv 101).

## Kinds per candidate, the user's logged drafts (453)

| Candidate | i | ii | iii | iv | v | vi good | vi other | other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shipped | 225 | 29 | 7 | 30 | 110 | 8 | 11 | 33 |
| token value | 249 | 36 | 7 | 17 | 76 | 10 | 15 | 43 |
| rounds weighted | 229 | 30 | 7 | 26 | 101 | 8 | 12 | 40 |
| both | 252 | 37 | 7 | 16 | 69 | 11 | 17 | 44 |
| both, margin 0.1 | 254 | 38 | 7 | 16 | 65 | 12 | 17 | 44 |
| both, margin 0.15 | 260 | 39 | 7 | 10 | 46 | 16 | 27 | 48 |
| both, margin 0.2 | 263 | 39 | 8 | 8 | 34 | 17 | 36 | 48 |

## Strong players as the base rate

Sample: players kept a kind-iii card in 1.2% of sets and re-rolled past a good card in 10.4%. All Fit sets: 2.2% of keeps are kind iii; 47.2% of re-rolls (8.0% of all sets) pass a good card. The user's logs: 7 and 29.

## Regret numbers

- (A) kept-share regret, clamped (a re-roll costs max(0, best now less the usual redealt best)): shipped 0.0454 (SE 0.0032) on the sample, every candidate 0.0462 to 0.0486; logs 0.0521 shipped, 0.0513 to 0.0567. Covers about 81% of takes. It does not separate the candidates.
- (B) round-win regret on takes: shipped 0.0073 (SE 0.0007) rising to 0.0099 at margin 0.2. Full coverage, but not independent of the model.

## Where kind iv comes from (shipped, sample)

By round: 13.8 / 15.9 / 10.3 / 10.9 / 6.1%. By set: 3.9 / 12.3 / 12.9%. Top card Enhanced 25.4% (34 of 134) against plain 9.8%; on the logs 17.9% against 4.3%. Thin cell 15.7% against 11.7%. Duel value zero 14.0% against 10.5%.

Top-scored cards most often of kind iii (all windows, 979 cases): Dynamo Frenzy 25, Vindicta Frenzy 22, Kelvin Torment Pulse 21, Vindicta Juggernaut 15, Graves Magic Carpet 14, Bebop Heroic Aura 13, Bebop Escalating Resilience 13, Bebop Frenzy 13, Lash Hunter's Aura 12, Ivy Crippling Headshot 12.

## The named sets under the grades

- Example 3: shipped re-roll is kind iv (Rapid Recharge Enhanced kept share 0.78); token-value variants take it.
- Example 7: shipped re-roll is kind iv (Kelvin Rapid Recharge 0.79, Superior Cooldown 0.46); margins 0.1 and up take Rapid Recharge.
- Example 9: the grades do not catch it. All three Kelvin cells have under 20 Fit offers, and on all-window counts (Toxic Bullets 1 of 28, Healing Nova 5 of 17, Spirit Snatch 2 of 20) no card reaches 35%, so no good card was on the table by this measure.
- Solomon: Spirit Burn, kind i.

## Answer A: the graded measure

Per set, G = KS_best less KS_taken for a take; for a re-roll, G = max(0, KS_best less R(round, set)), R being the Fit mean best kept share of the redealt sets players got (0.44 to 0.48). A near-tie costs about 0; a re-roll past a 0.79 card costs about 0.33. Report beside G the counts of kinds iii and iv. G alone does not separate candidates; the counts do, in the same order under all three cut-off sets.

## Answer B: size and cause

The shipped call makes a bad-kind call on 12.7% of sample sets, nearly all kind iv; players re-roll past a good card on 10.4%. The largest single cause is an Enhanced top card (2.6 times the rate; 3.5 times on the logs).

## Answer C: the trade

Sample, against shipped: token value removes 32 bad-kind calls and adds 15 takes of a not-good card where the player re-rolled; both: 36 and 21; both + 0.1: 44 and 26; + 0.15: 63 and 41; + 0.2: 77 and 51. Logs, kinds iii + iv: shipped 37, token value 24, both + 0.1 23, both + 0.2 16.

## Answer D: practices

No published advisor grades misses by regret; the closest is drafting-research (`picks_off`, `internal_residual`, `norm_delta`; https://github.com/ttew-bu/drafting-research). Draftsim notes humans disagree with each other mid-pack, so exact agreement has a ceiling (https://draftsim.com/draftsim-bot-drafting-paper/).

## Not verified

- Which windows the 1,000-set sample comes from: not counted.
- The older rule call's grades as a reference: `take` in `replayRule` not decoded.
