# Bonus item value in the live call, Toxic Bullets on Kelvin reconciled, replay repair shares (0.5.17)

Answers: how much is a card's bonus item and used-up part worth in the draft call, how often does counting it change the call, is Toxic Bullets bad on Kelvin in round data, which replay sets to repair or drop and how many that costs, what a zero option slot is.

Researcher pass of 2026-12-16, 9:33 to 9:39 AM ET. Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-k/` (`k1.mts`, `k2.py`, `k3.py`, `k4.mts`, `k5.py`, `k6.mts`).

## Bonus cards on the user's logged drafts

- 537 logged sets (483 unique by content). 56 sets (10.4%) have at least one bonus card; 58 bonus cards in all.
- The bonus name was read on 4 of 58, all on rows taken after a re-roll (Infuser twice, Leech, Stamina Mastery); the other 54 read no name.
- Every one of the 58 has an owned part P, taken the way `bonusAdjust` takes it: the highest-tier owned component of the main item.

## Size of bonus less used-up part

B less P summed over the rounds left with `winScore`; B is the named item where read, else the average of the free items of P's tier.

- Mean -0.265, p10 -0.652, median -0.212, p90 -0.089. Only 3 of 58 are positive (Swift Striker +0.033, Disarming Hex +0.199, Focus Lens +0.207). 57 of 58 are larger than the tie (0.0386) in size; the mean is about 6.9 ties.
- In the same sets the gap between the top two cards: mean 0.374, p10 0.017, median 0.218, p90 1.137. So B less P is about the size of the usual top-two gap.
- It is negative because P is a part the player chose, so it scores above its tier's average (Extra Spirit 1.39 in round 1 against a tier average of 0.92).

## Calls that change

- Adding B less P to the held cards changes the 0.5.17 call in 18 of the 56 bonus sets: 8 go from take to re-roll, 10 take a different card. Among them: Escalating Resilience becomes Greater Expansion (Dec 8, draft 57); Transcendent Cooldown becomes Vortex Web (Dec 15, draft 11).
- Counting B less P on the dealt sets too: 23 flips. Counting B alone: 17 flips, pushing toward the upgrade card.

## Why B less P is the consistent net

`scripts/train/rounds/build.ts:90-92`: `until = windowAt(starts, p.isold[i])`; `model.ts` `seatTerms` adds terms only for rounds in [from, until). In `matches.jsonl.gz` a component P owned before its upgrade M ends exactly at M's start round in 5,928,725 of 6,181,187 cases (95.9%), earlier in 2.5%, later in 1.6%. So winScore(M) less winScore(P) plus winScore(B) matches how the table was fitted; B alone double-counts P.

## The re-roll side

`redealt` gives dealt cards no bonus: `redraws` (`src/draft/core/card-deal.ts:122-140`) returns `{id, tier, enhanced}` only. On the 325 logged sets with a re-roll left, 3.2% of dealt cards are main items with an owned part; counting B less P (average B) on them moves the expected best by mean -0.011 (median -0.001, min -0.136). Replay low (bonus) cards per option by round: R1 2.4%, R2 3.1%, R3 4.3%, R4 4.4%, R5 5.2%; a floor, since only bonuses two or more tiers down are counted.

## Toxic Bullets on Kelvin, reconciled

Both earlier figures are right; they measure different things. The 46.77% against 46.73% (`win-model-residuals-0517.md`) pools all rounds, plain and Enhanced together, against all Kelvin rounds without the item. Kelvin's round-win rate climbs from about 40.7% in round 1 to 54% in round 5 and owned rounds sit in rounds 3 to 5, so pooling hides the gap. Matched by round on the same Fit rows the gap is -2.55 (SE 1.00). Per window, plain, round-matched: Fit -2.29 (1.10), Tune -2.84 (1.27), Held -2.76 (1.24).

Figures to cite: round-matched, all windows, SE clustered by player-match, raw (player skill and the rest of the build not controlled):

| Hero, item | Plain | Enhanced |
| --- | --- | --- |
| Kelvin Toxic Bullets | -2.59 (0.69; 5,575 rounds) | -4.96 (1.43; 1,244) |
| Kelvin Rapid Recharge | +0.63 (0.21; 135,833) | +2.66 (0.42; 17,306) |
| Kelvin Superior Cooldown | -0.14 (0.20; 99,067) | +0.51 (0.47; 12,661) |
| Infernus Rapid Recharge | -0.18 (0.12; 256,277) | +1.24 (0.26; 40,581) |

The model's Fit prediction for the Toxic rows (46.72%) already sits about 2.6 points under same-round non-owners, so the model puts the deficit on other terms (players, score, other items). The raw round data sides with the user that it is a poor card on Kelvin.

## Replay repair

- Rule 2 on sets where a high card was kept and the low card is the third card: exactly one candidate in 1,804 of 4,772 (37.8%). Checks there are weak: the candidate is bought later by the same player in 16.3%. On credited sets rule 2 was right 2,328 of 2,333.
- Rule 1, then rule 2, then drop, `drafts.jsonl.gz` (127,809 sets): untouched 78.2%, repaired 6.8% (rule 1 6,398, rule 2 2,300), dropped 3.4%, zero-slot sets 11.5% not covered. Fresh (11,154): 76.9 / 6.7 / 4.2 / 12.2. New (28,429): 78.2 / 6.8 / 3.4 / 11.6.

## Zero option slots

A zero slot hides a real card; it is not a drafted card and not an empty slot (every zero slot in 1,844 demo caches has `drafted` False; rare and Enhanced flags at about the shown-card rates). In zero sets of `drafts.jsonl.gz`: a shown card was kept in 53.8%, the player re-rolled in 20.3%, nothing was credited in 3,822; in 3,600 of those an unshown set-tier item was bought within 3 s of the close. Repair the hidden card from that buy where there is one (24% of zero sets, 2.8% of all sets) and drop the rest. Why the demo writes 0: no cause found.

## Clean Kelvin sets for an example page

`drafts-new.jsonl.gz`, tier check passed, no zero slot, known ids: 251 (R1 26, R2 80, R3 67, R4 49, R5 29); from high-elo players 209 (22 / 67 / 55 / 39 / 26). These can still hold a bonus card one tier down, which the tier check does not catch.

## Answer A: count the bonus and the used-up part

Large enough to change calls (about 7 ties; flips 3.4% of logged calls). Add B less P on held cards and on dealt cards; for an unread B use the tier average.

## Answer B: Toxic Bullets on Kelvin

Cite -2.59 points (SE 0.69, 5,575 rounds, round-matched, raw). Kept 1 of 28 by high-elo players. The Held-out model residual of -1.44 (1.09) is too thin to settle alone.

## Answer C: repair or drop

Rule 1; rule 2 on credited sets only; drop other low-card sets; zero sets repaired from the buy at the close, else dropped. Keeps about 86% of sets and every repair has purchase backing. Example pages from clean sets only.

## Answer D: practices that apply

Fit on Fit, choose on Tune, read Held-out once; keep a change only at 2 paired SE; replay the logged drafts and list each flip; keep the user's named calls as a regression test; `golden --diff` after any change under `src/draft/`; keep raw demo rows and re-derive with `drafts:read`, no refetch; a tier-rule check in `drafts:read` that counts repaired and dropped sets; round-match or cluster any raw rate; the 40,000-byte table cap.

## Not verified

- Whether `ItemDraftOption_t` holds main item and bonus ids in real demos: no demo query sent.
- Whether owned lists in older logged builds were read completely (affects which P is used): no call made.
- How often a bonus one tier down hides in clean replay sets: no call made.
