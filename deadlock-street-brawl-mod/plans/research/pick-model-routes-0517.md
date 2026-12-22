# The older pick model as a route to the user's named calls (0.5.17)

Answers: why 0.5.16 called a re-roll on the Kelvin round-4 set, can the pick model and the win value be combined to get every named call, what each combination costs in re-roll rate, bad calls and agreement, what bringing the pick model back needs.

Researcher pass of 2026-12-16, 10:00 to 10:14 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-m/` (`m.mts`, `e.mts`, `out-floor.txt`, `out-eval.txt`, `out-eval2.txt`, `out-tune.txt`). Sets with a tier spread over one left out. No round-win check was run on any form here.

## Ground facts

- There is no tag `mod-v0.5.16`; 0.5.16 is commit d3e8eeb, the parent of 1bb72cc. `data/fit-table.json` is unchanged since, so today's file is the one 0.5.16 shipped (54 weights plus enemy and owned pair terms; 80,029 bytes).
- The rebuild of the 0.5.16 call gives the stored call on all 453 logged choices in `data/calls-before.json`.
- The litmus set has five calls. L1 Infernus round 3: take Rapid Recharge Enhanced. L2 Kelvin round 2: take Rapid Recharge or Superior Cooldown. L3 Kelvin round 4: re-roll. L4 Solomon round 2 set 3, no token: Spirit Burn. L5 Solomon draft 1 (round 1, [Extra Spirit, Mystic Expansion, Mystic Burst], one re-roll left; `logs/console-2026-12-09-1357.log`): he rejected "take Mystic Burst" and took Mystic Expansion, so right means anything but Mystic Burst. No form takes Mystic Expansion.

## Why 0.5.16 called each set as it did

- L1, Toxic Bullets Enhanced (utility 5.538 against Rapid Recharge Enhanced 4.651): the rule's `enhanced` number, `pop` and Toxic's card term.
- L2, Rapid Recharge: utilities -1.705 / 1.292 / 1.941; expected best of a redeal 0.339.
- L3, re-roll: utilities -1.502 / -1.292 / -2.017; expected best of a redeal -0.425, gap +0.867 against the 0.25 margin. What makes the cards poor: `pop`, the rule's pick-rate number (0.04 / 0.06 / 0.04); `winLift` (Toxic Bullets -0.883, Spirit Snatch -0.518); card terms (Healing Nova -0.695).

## The pick model is computable today

From committed files: `ruleCall` then `fitCardsOf` then `scoreSet`; a redeal needs one `adviseDraft` plus 600 `ruleCall`s. About 100 to 300 ms a set in node with the win-value redeal included. In-game time not measured.

## Forms and the litmus set

- V5b, base win value + lambda times ln(pick probability): no lambda gets both L1 and L3 (L1 breaks above about 0.22; L3 needs about 0.36).
- 2A: the 0.5.16 pick model decides re-roll against take (re-roll when the expected best of 600 redealt sets less the best held utility exceeds theta); the base win value picks the card. All five right, for any theta from -1.60 to 0.867.
- 2B, the reverse: L1, L3 and L5 wrong.
- 2C: 2A's re-roll test, card picked by base + lambda times ln p. All five right for lambda below 0.30 (checked at 0.1 and 0.2). A lambda chosen on Tune by take agreement climbs to 1.6 and breaks L1, so 0.1 to 0.2 is a choice, not a measurement.
- A floor on the pick probability alone does not separate sets players re-roll (AUC 0.528). The pick gap does (AUC 0.699; base win-value gain 0.674). Thresholds on the gap from 2,000 Fit sets: 0.137 gives the players' re-roll rate (form QD); 0.25 is 0.5.16's own margin, chosen by the agreement loop on Fit sets (commit dd68f5c).

## Cost, 1,000-set sample

Players re-roll 21.1%, round 4 28.4%.

| Form | Re-roll | Round 4 | Re-roll agreement | Whole action | Kind iii | Kind iv |
| --- | --- | --- | --- | --- | --- | --- |
| 0.5.17 | 36.4 | 31.8 | 65.7 | 45.4 | 8 | 119 |
| 0.5.16 | 16.3 | 13.7 | 77.0 | 58.7 | 0 | 21 |
| 2A | 16.3 | 13.7 | 77.0 | 50.8 | 9 | 21 |
| 2C lambda 0.2 | 16.3 | 13.7 | 77.0 | 55.4 | 2 | 21 |
| QD 0.137 | 19.4 | 16.6 | 76.5 | 51.1 | 9 | 28 |
| QD 0.137, 2C card | 19.4 | 16.6 | 76.5 | 55.6 | 2 | 28 |

## Take agreement, 15,163 Tune sets

0.5.17 60.85%; base win value 60.65%; base + 0.1 ln p 66.04%; + 0.2 ln p 68.01%; + 0.4 69.27%; 0.5.16 pick model 70.01%.

## The user's 453 logged choices

| Form | Kind iii | Kind iv | Changed from 0.5.17 | Changed from 0.5.16 | Matches his action |
| --- | --- | --- | --- | --- | --- |
| 0.5.17 | 7 | 30 | 0 | 193 | 288 |
| 0.5.16 | 0 | 2 | 193 | 0 | 329 |
| 2A | 8 | 2 | 115 | 127 | 297 |
| 2C lambda 0.1 | 3 | 2 | 135 | 85 | 314 |
| 2C lambda 0.2 | 1 | 2 | 149 | 65 | 330 |
| QD 0.137, 2C card | 1 | 3 | 147 | 78 | 332 |

Caveat: the kinds and the agreement figures are measured against high-elo kept choices, and the pick model was fitted on those choices in the Fit window, so its good grades are partly circular. Tune agreement is outside its fit window.

## What shipping a pick-model form needs

- `data/fit-table.json` (80,029 bytes) packed again, as 0.5.16 did (`git show d3e8eeb:src/draft/panorama/bundled-data.ts`); vpk room is 123,632 bytes, leaving about 44,000 if it packs near its JSON size (not measured).
- Code to return from d3e8eeb: the `fittedCall` and pick-side `redealt` path in `call.ts`, `hero-grades.ts` (65 lines) with its test, the `fitted` export in `bundled-data.ts`, the packing in `scripts/build/bundle-data.ts`, the `types.ts` Extras field. `fit-table.ts`, `ruleCall` and `adviseDraft` are still at HEAD.
- The pick model was fitted with the phantom low-card sets in (`scripts/train/fit-tables.ts:92-98` has no tier filter) and only on kept sets, so comparing its utilities across sets for a re-roll is not what its fit pins down. How much a refit with the filter (`npm run qualifying`) moves it: not run.

## Answer A

Two forms get all five named calls with no number tuned on them: 2A and 2C. Researcher's recommendation: 2C with theta 0.25 and lambda 0.2; 2A if a second weight is unwanted.

## Answer B

2C at lambda 0.2: re-roll rate 16.3% (players 21.1%), round 4 13.7% against 28.4%; kinds iii and iv 2 and 21 on the sample, 1 and 2 on the logs; 149 logged calls change from 0.5.17 and 65 from 0.5.16; about 80 KB of vpk room; round-win effect unmeasured.

## Answer C

Every win-value-only form fails L3, because the win table rates Healing Nova and Toxic Bullets on Kelvin no worse than an average redeal. The re-roll test of 2A and 2C rests on an imitation model. Not measured: a round-win quantity that justifies that test.
