# Review of every log, EVAL quote and replay set: where the calls miss

Answers: Across all the user's logs which calls did he not follow and why, what has he said about the calls, where is Y1 lowest by slice, which cards are over or under called, does following the call go with winning, which new inputs help, what the data rules out, how to prove a call change before a match.

Researched 2026-12-15, 2:56 to 3:08 PM ET, read-only scratch scripts in `/tmp/claude-1000/s/856034938810/scratchpad/all-data/` (`sets.mts`, `an.mjs`, `cal.mjs`, `logs2.mts`, `fit9b.mts`). The shipped call reproduces `data/yardstick.json` exactly (frozen 70.3, n 12,038; fresh 71.4, n 6,181).

## The user's logs

`logs/` holds 21 console logs plus the live 0.5.15 copy; five have no SBH lines and several are copies. After removing duplicates 422 drafts remain. Of the 177 drafts from builds 0.5.5 and later, replayed with each build's own rules: 146 followed, 31 not (17.5%, SE 2.9).

| Build | Drafts | Followed | Not |
| --- | --- | --- | --- |
| 0.5.5 | 9 | 4 | 5 |
| 0.5.6 | 18 | 13 | 5 |
| 0.5.8 | 78 | 64 | 14 |
| 0.5.11 | 14 | 10 | 4 |
| 0.5.12 | 18 | 17 | 1 |
| 0.5.13 | 18 | 18 | 0 |
| 0.5.14 | 11 | 11 | 0 |
| 0.5.15 | 11 | 9 | 2 |

Today's call misses 28 of the 177. Caution: the replay calls 0.5.14 D11 followed, while the logged call was a re-roll and he kept Lightning Scroll.

## The 31 not-followed drafts in three groups

- Call was re-roll, he took a card (10): 0.5.5 D3, D6, D9; 0.5.6 D15; 0.5.8 D48, D57, D58, D67; 0.5.11 D10; 0.5.12 D11. In 6 the card he took was Enhanced. Today's call is still re-roll in 8 of the 10.
- Call was take, he re-rolled (4): 0.5.6 D16; 0.5.8 D37, D51; 0.5.11 D11.
- He took a different card (17): Enhanced over the plain card called (4, today's call agrees with him on all); Solomon round 1 Mystic Expansion (3, today ties); every score negative (0.5.11 D12, 0.5.15 D7); pair terms flipped the rule's order (0.5.15 D3); the model's Enhanced over his plain card (0.5.11 D14); other (6, today agrees or ties on all but 0.5.8 D45).

The one kind still common is "re-roll called, Enhanced or strong card taken". Re-roll calls come only from the rule (`rankCall`, `src/draft/fitted.ts:86`).

## What the user has said about the calls

From the `User said` sections of the 12 EVAL files:

- Dec 9: "The choices that the advisor suggested made sense except for draft 1 and draft 8; I'm not sure why Greater expansion was valued over spirit burn when spirit burn is a 6.4k vs a 3.2k and its one of the strongest items in the game in general"
- Dec 9: "We shouldn't break ties—I want it to be marked a success if there is a tie and one of them is what's picked"
- Dec 9: "I wanted the 0.5.8 system augmented with top player data instead of using all data, which should strictly improve it"
- Dec 10: "I expect that we'll need to pull in more matches"
- Dec 11: "Let's stick with Logit. It's close enough and seemingly more space efficient"
- Dec 8, Dec 15: "I need to see it in game"; "I'll try it later"

## Y1 by slice

Frozen and fresh together, n 18,219, overall 70.7 (binomial SE; match-cluster SE about 1.3 times larger).

- Round: 1 71.4; 2 71.6; 3 67.9 (n 5,402); 4 71.9; 5 72.7.
- Enhanced card in set 82.5; none 68.1.
- Tier spread 2 or more: 67.9 (n 2,256).
- Margin between the top two: under 0.1 45.5; 0.1 to 0.3 50.2; 0.3 to 0.5 52.5; 0.5 to 1 60.0; 1 to 2 75.5; 2 or more 91.1.
- All three utilities negative: 59.1 (n 3,889).
- Heroes with 150 or more sets: 64.1 to 77.9 (Solomon 77.9).

Slices known before the pick and furthest below: margin under 0.5 (about 50%, 24% of sets), all negative, round 3, tier spread 2 or more. Of 5,044 misses in three-card sets, 73.4% were the model's second card; 26.3% had a top-two margin under 0.30.

## Over-called and under-called cards

Over-called most (called% / kept%): Improved Spirit 78/58, Healbane 74/55, Enchanter's Emblem 65/50; all passive. Under-called most: Cursed Relic 9/19, Scourge 18/28, Alchemical Fire 5/14; 12 of 15 active. This is what taking the top card does, not a bias: predicted and kept rates match for actives (22.5/22.7), passives (38.3/38.2), every round, slot and tier. The one miscalibration is Enhanced cards: predicted 75.9, kept 79.1 (SE 0.7).

## Match result

Every set row carries `won` (`scripts/train/sets.ts:34`). Players who kept the model's top card won 53.1% (SE 0.4), others 50.5% (SE 0.7). By player third of agreement: 48.4, 52.2, 56.0. Over-called cards do not win less when kept (correlation +0.155 over 92 cards; each card's lift has SE 4 to 6 points). Confounded by skill and game state; not causal.

## Data limits

Fit: 1,476 matches, 50,252 sets, Nov 29 to Dec 6 (919 of the matches on Dec 4 and 5). 44 heroes. 97.3% of the 11,157 hero-card terms rest on fewer than 30 keeps. Holdout L2 grid: 0.1 67.57, 2 69.29, 8 69.56, 16 69.55. About +0.3 Y1 per doubling of matches. Trees 70.50 on Fit holdout against 69.56, but 71.41 against 71.43 on fresh.

## Unused replay inputs and a test of them

`readMatch` (`scripts/train/drafts.ts:171-228`) keeps ally heroes, badge, games, the full item history of all 12 players, game time and `rare[]`; no souls or net worth. Refit on the older 80% of Fit, scored on the newest 9,281 sets: base 69.56; owned items of the card's tier 69.60 (+0.04, SE 0.11); ally-hero pairs 69.58 (+0.02, SE 0.10); both 69.67 (+0.11, SE 0.14). None beyond noise.

## A. Where the calls are wrong in ways he notices

Re-roll calls on sets holding an Enhanced or strong card, close calls where a pair or tier term flips the order, and sets where every score is negative. These share one cause: the model has no clear favourite, or the re-roll call ignores the model's own scale and its Enhanced term.

## B. Changes the data supports, ranked

1. Show close calls as ties (margin under about 0.3 to 0.5): no Y1 cost, either-card rises.
2. Make the re-roll call on the model's scale with the Enhanced term counted: his most common miss; agreement 71.0 against 68.2 (SE 2.5).
3. Raise the Enhanced term slightly (75.9 against 79.1).
4. Shrink pair terms to 0.5 to 0.75: +0 to 0.3 Y1, flips 0.5.15 D3.
5. Fresher replays: about +0.3 per doubling.

Ruled out: an actives or passives fix; per-hero or per-category fixes; ally-hero pairs and owned-tier inputs; larger models; tier tweaks for all-negative sets.

## C. Is Y1 still the right target

Mostly yes: keep Y1 and either-card, add a calibration check. The result data is too noisy to optimise on.

## D. What can be proven before he plays

1. Choose settings on the Fit holdout (paired match-cluster SE 0.10 to 0.14; detects 0.3 points or more).
2. Check once on frozen and fresh Test with `yardstick:full`; report either-card and the two low slices.
3. Calibration by activation, slot, tier, round and Enhanced stays within 2 SE.
4. Re-roll agreement on at least 1,000 replay sets that have `rer` (SE about 1.4).
5. Replay his 177 own-build drafts: count how many of the 31 misses turn into follows and how many follows break; `npm run golden -- --diff`.
