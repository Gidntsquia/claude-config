# Replay sets with an impossible low card (example 8, 0.5.17)

Answers: why does example 8 show Extra Regen beside two 6400 items, where the wrong card comes from, how many replay sets have it, does the live mod or the win table have it, how to fix the replay read, which reported numbers it touches.

Researcher pass of 2026-12-16, about 9:09 to 9:13 AM ET. Scratch scripts: `/tmp/claude-1000/s/975846445388/scratchpad/group-a/` (`a.py`, `b.py`, `c.ts`).

## Example 8 as shown and as stored

- Page (`report/examples-0517/index.html`): Kelvin, round 3, match 153752259, 1 re-roll left. Cards: Magic Carpet (A, +, win value +0.92), Extra Regen (C, +, +0.56), Mystic Reverb (A, ++, +1.18), none Enhanced. Call: take Mystic Reverb. The page says the player kept Extra Regen.
- `vendor/app/public/data/items.json`: Magic Carpet and Mystic Reverb are tier 4 (6400), Extra Regen is tier 1 (800).
- Record in `build/train/drafts-new.jsonl.gz`: m 153752259, hero 12, pawn 68, set r 3, rr 1, id 73, choice 3, ticks 36110 to 36361, options [Magic Carpet, 2829638276, Mystic Reverb], rare [F,F,F], ub [2,2,2], kept 2829638276, kt 598. 2829638276 is Extra Regen (`upgrade_endurance`, tier 1, 800).
- The player's purchases show Extra Regen (ub 1) and Boundless Spirit 2519598785 (tier 4) both bought at 598 s, which is the set's close (36361/64 + 29.66 = 597.8 s).
- No demo cache for this match (`find build/train/drafts/demo -name '153752259*'` found nothing; the folder holds 2,000 files). On a cached match of the same kind (149651218, hero 20, round 3, choice 2) the raw API row itself holds the low card, as 16-hex little-endian values that `hexU32` decodes correctly.

## Where the wrong card comes from

- The replay's own option field `m_ItemDraftRoundState__m_vecOptions__m_unItemID`, read as it is in `addRow` (`scripts/train/replays/pair-pawns.ts:90`, `o = row.items.map(hexU32)`).
- The kept card is then credited by `creditSets` (`scripts/train/replays/read-match.ts:50`), which matches the low id in the purchase list.
- Not the id map (items.json and `extracted/vdata/scripts/abilities.vdata` both give `upgrade_endurance` `EModTier_1`), not `hexU32`, not the page script (it draws what the record says).

## What the card most likely was

- A card of the set's tier that carries a lower-tier bonus item; the demo puts the bonus item's id in that option slot. For example 8: most likely Boundless Spirit with Extra Regen as its bonus.
- Evidence in `drafts-new.jsonl.gz`: 2,900 sets have a card 2 or more tiers below the rest. In 1,404 of them the low card was bought at the set's close, and in all 1,404 another item was bought within 3 s, usually of the set's tier (tier 4: 737, tier 3: 789) and not among the three options. A set's own high card was bought at close with the low card only 4 times.
- Examples: [Juggernaut, Mystic Reverb, Suppressor] gave Suppressor plus Leech; [Spirit Burn, Debuff Reducer, Diviner's Kevlar] gave Debuff Reducer plus Transcendent Cooldown.
- The low card is never a component of another card in its own set (0 of 13,062 in `drafts.jsonl.gz`).

## The deal rule

- Every set in `data/draw-rules.json` is a (normal, rare) pair of adjacent tiers. Round 1: (1,2) (2,3) (3,4). Round 2: (2,3) (3,4) (3,4). Round 3: (2,3) (3,4) (4,5). Round 4: (3,4) (3,4) (4,5). Round 5: (4,5) three times.
- `redraws` draws each card from its own tier's pool (`src/draft/core/card-deal.ts:122-140`); `scripts/build/deal-rules.ts:31-38` reads each set as `m_eNormalModTier` and `m_eRareModTier`.
- Tier 1 beside tier 4 cannot be dealt in any round.

## How many sets

Sets with a tier spread over 1, among non-empty sets whose ids are all in items.json:

| File | Sets | Odd | Share | Low card credited as kept |
| --- | --- | --- | --- | --- |
| `drafts.jsonl.gz` | 127,809 | 13,062 | 10.2% | 6,715 |
| `drafts-fresh.jsonl.gz` | 11,154 | 1,215 | 10.9% | 581 |
| `drafts-new.jsonl.gz` | 28,429 | 2,900 | 10.2% | 1,458 |

- The odd cards are tier 1 or 2 (tier 3: 198, 19, 42). Most common: Extra Spirit (495/60/121), Sprint Boots, Monster Rounds, Mystic Burst, High-Velocity Rounds, Extra Regen (363/45/104), Extra Stamina, Extra Health, Spirit Strike, Close Quarters.
- Separately 14,743, 1,362 and 3,294 sets (about 11.5%) hold an id not in items.json; not examined, left out of the counts.

## The live mod and the win table do not have it

- Live read: 481 unique `SBH draft` sets across all `logs/console-*.log` (parsed with `parseLog`): 0 with a tier spread over 1, 0 unread names. A 10% rate would have shown about 48. The game's card panel shows the main item.
- Round-win fit: `grep -E "items\.json|item_tier|shopable" scripts/train/rounds/*` matches nothing; the fit reads purchases from the lake, not draft options. A bonus item is a real purchase there. `data/win-table.json` is not affected.
- Affected: the replay drafts wherever used: kept labels, Test sets, the drafts behind the win-model slope, and the Kelvin examples 6 to 10 on the examples page.

## Ways to fix the read

1. A map fix: does not apply, the map is right.
2. Find the main item: another demo field (untested; schema at `GET /v1/matches/demo/schema`), or in `read-match.ts` the set-tier purchase bought within 3 s of the close (held in 1,404 of 1,404).
3. Drop or mark sets that fail the deal rule.
4. A check in `drafts:read` that counts impossible sets and stops above a threshold.

Researcher's recommendation: rewrite the low card to the same-tier purchase at close when there is one, drop the rest, and count both in `drafts:read`. The purchase evidence settles 48% of these sets; dropping alone loses the label on about 10% of sets.

## Effect on reported numbers

- About 10% of replay sets show a phantom low card; in about 5% of all sets the kept label names that phantom card when the player took an absent tier-3 or tier-4 item.
- Touches Y1, re-roll agreement in `loop:score`, the yardstick, `calls:proof`, and the win-model slope where it uses replay drafts. A 5% share of wrong labels can move agreement by up to about 5 points. The actual change was not recomputed; only a rerun of `yardstick:full`, `calls:proof` and `win:report` after the fix gives it.

## Earlier practices

- Still apply: keep raw demo rows in `build/train/drafts/demo` and re-derive with `drafts:read` without refetching; a purchase-time check on the kept card (found missing in `yardstick-why.md`, the same flaw that credits the bonus card here); read the kept card against the set's close; join ids on class name against vdata.
- No longer apply after 0.5.17: the pick-share and pooled-rate fixes and the 0.5.8 scorer comparisons in `yardstick-why.md`; the 40,000-byte guard now covers `win-table.json`.

## Follow-up pass: the bonus reading confirmed (9:14 to 9:17 AM ET)

Scratch: `/tmp/claude-1000/s/975846445388/scratchpad/group-g/` (`schema.json`, `g1.py` to `g6.py`).

- Demo schema (`GET https://api.deadlock-api.com/v1/matches/demo/schema`, 200): the pawn table `CCitadelPlayerPawn` has one item-id column per option (`m_ItemDraftRoundState__m_vecOptions__m_unItemID`, with `m_nUpgradeBits`, `m_nAbilityLevel`, `m_bHasBeenDrafted`, `m_bRare`, `m_eType`); `fetch.ts:22` selects all but `m_eType`. A separate table `ItemDraftOption_t` has three: `m_Item__m_unItemID`, `m_BonusItem1__m_unItemID`, `m_BonusItem2__m_unItemID`.
- The cached rows hold no other column naming the bought item, and `rare`, `ub`, `al` do not mark the low card (1,845 caches, 113,232 rows, 13,090 with a low card).
- The "11.5% missing ids" are not missing items: all 481,924 non-zero option ids are in items.json. Those sets have an option slot of 0 (drafts-new: 3,132 with one zero slot, 162 with two). In 974 of the 3,294 no shown card was credited and the player bought an unshown set-tier item within 3 s of the close, so a zero slot also hides a real card.
- Example 8: Kelvin never owned Improved Spirit. He bought Extra Spirit (tier 1) at 37 s; its sold time is 598 s. Purchases from 590 to 606 s: Cold Front 591, Superior Duration 594, Extra Regen 598, Boundless Spirit 598, unknown id 18921423 at 602. The card was Boundless Spirit: it used up the owned Extra Spirit and gave Extra Regen as its bonus.
- Over all credited low cards, an unshown set-tier item was bought within 3 s of the close in every case (6,715 of 6,715; 581 of 581; 1,458 of 1,458), and an owned part of that item, of the low card's tier, was removed at the close in 6,687, 578 and 1,454 of them (99.6%).
- Where the low card was not credited (drafts / fresh / new): a high card kept 4,838 / 487 / 1,119; re-roll 1,349 / 126 / 278; nothing credited 128 / 19 / 39; other 32 / 2 / 6. In high-kept sets the kept label is already right; only the set's third card is wrong.

### The reading

The slot shows the bonus item that replaces a used-up owned part of the card's main item; the main item is not stored in that pawn column.

### Rule that recovers the true cards

- Rule 1, for a credited low card: replace it with the set-tier purchase within 3 s of the close that is not among the options and has as a part an owned item of the low card's tier removed at the close. Holds in 6,687 of 13,062, 578 of 1,215 and 1,454 of 2,900 low-card sets.
- Rule 2, for the rest: take the one set-tier shop item, not shown and not owned, with an owned part of the low card's tier, when exactly one candidate remains. Checked on credited sets: it named the bought item in 2,328 of 2,333.
- Together they recover about 66% (drafts, 8,672), 61% (fresh, 747) and 67% (new, 1,932) of low-card sets; the rest are dropped or marked.

### The live call ignores the bonus item

- The mod's `SBH draft` line carries `cards[i].bonus` (names from the item tooltip) and `SBH pick` the bonus names (`src/draft/panorama/draft-screen.ts:131-142, 199, 237`). The card name read is the main item.
- The 0.5.17 win call gives the bonus no value: `src/draft/core/call.ts:85` scores only `{id: pl.itemId, enhanced}`; Code-Notes-src says "the win value reads neither" the bonus nor the imbue. The bonus still shapes the rule call (`rule.ts:79-99`), which stands only with no win table.
- It also ignores the owned part P that the card uses up.
- Ways to count it: (1) add winScore(B) less winScore(P) from the same table, with the average over items of P's tier while B's name is unread, as `bonusAdjust` already does; (2) ignore it; (3) show it without counting it. Researcher's recommendation: (1), because the table is additive over held items and fitted on purchases where B is a real buy and P a sale. Not checked: the size of B less P on logged drafts.

### Not verified in the follow-up

- Whether `ItemDraftOption_t` rows are filled in a real demo, and what `m_eType` holds: needs a demo query selecting those columns; not sent.

## Not verified in the first pass (since settled above except the last)

- Whether the demo holds the main item's id in another column: no call made (`GET https://api.deadlock-api.com/v1/matches/demo/schema`), budget.
- What the 11.5% of option ids missing from items.json are: no call made, budget.
- Whether Kelvin owned Improved Spirit before round 3 (would confirm the bonus mechanic for example 8): no call made, budget.
