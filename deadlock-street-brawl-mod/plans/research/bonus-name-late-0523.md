# The bonus name read after the call shows (0.5.22 match)

Answers: why a card's bonus name is empty on the first call and fills in later, whether a better source than the hidden tooltip exists, how early the ask can run, which fix stops the call's numbers changing, what the ask costs in ticks.

Probed Dec 17, 2026, 7:26-7:30 PM ET. Source log: `plans/ev18/console-0522.log`.

## What happened in the match

Three asks, all read on try 1, none in round 1:

| Draft | Card, bonus | First line | Redraw | Reveal start to name | First call to changed line |
| --- | --- | --- | --- | --- | --- |
| 6 (round 2) | Greater Expansion, Extra Stamina | scores 1.22 / 1.24 / 0.6, "average of 22 tier 1 items +0.58", re-roll chance 44% | 1.22 / 1.47 / 0.6, "Bonus Extra Stamina +0.80", 20% | 564 ms | 994 ms |
| 7 (round 2) | Stamina Mastery, Mystic Burst | 0.94 / 0.47 / 0.75, +0.57, 87% | 0.94 / 0.47 / 0.97, +0.80, 83% | 568 ms | 1,385 ms |
| 11 (round 4) | Superior Cooldown, Arcane Surge | 0.57, +0.26, 55% | 0.64, +0.34, 51% | 657 ms | 570 ms |

- In none of the three did the take or re-roll call change; the bonus card's score and the re-roll chance did (lines 5364-5424, 5971-5978).
- The average showed on the bonus card's own plate for about 167, 144 and 184 ms (inferred from the tick).
- 0.5.22 shows its first call earlier than 0.5.21, which made the empty-name window longer (0.5.21: 175, 255, 508 ms).

## All logs

57 bonus cards across `logs/console-*.log` and `plans/ev18/console-052*.log` (duplicates removed): read before the first call 0, read later 31, never read 26. Of the 31 late reads, 3 changed the take or re-roll call (0.5.8 d15, 0.5.14 d11, 0.5.21 d16). 0.5.22: 3 later, 0 never.

## Why the ask comes after the call

`askNext` (`src/draft/panorama/draft-screen.ts:288-300`, called from `showSet` :318) waits on three gates:

- `:290` needs `state.draft.shown.key === key`, set only by `showAdvice` after the first call.
- `:309` returns into `ahead()` before the cards land.
- `:310` returns while a job runs with nothing pending.

Then `bonusTarget` (`src/draft/core/bonus-value.ts:108-118`) needs the card `revealed`: reveal start + `REVEAL_MS` 400.

The mod knows a card has a bonus before it knows the name: the class `hasBonus1` / `hasBonus2` is on the card while it is still hidden (first `SBH draft` line carries the empty bonus entry 380 and 788 ms before that card's reveal). Draft 11's name was read in 132 ms while the card still had `reveal`, 525 ms into it.

- unverified: that `BonusItemN` answers a mouseover in the first ms of `reveal` or while hidden. Earlier logs are mixed at 0 ms (`bonus-no-hover-0520.md:43`).

## How one ask runs

One move a draft tick (0.05 s): set `sbh_ask`, dispatch `onmouseover` to `BonusItemN`, read `sbh_tip` until a changed name passes `bonusFromTip` or `ASK.waitMs` 400 passes (`ASK` = waitMs 400, gapMs 60, tries 6; `bonus-value.ts:80`), then `onmouseout`. The names script hides the tooltip while `sbh_ask` is set and for 0.3 s after (`AWAY_TICKS` 10). A read took 116-132 ms here; 28 earlier reads: median 140, max 329.

An unread bonus is scored at the average of its tier's free items (`card-value.ts:44-60`), not at nothing. The numbers change because the real bonus was above that average.

## No better source than the tooltip is proven

Ruled out, with evidence (`bonus-no-hover-0520.md`, `logs/console-2026-12-08-1921.log:8300`, `git show 5fed6d1:src/draft/core.ts`):

- The picture's source: no getter exists; 7 reads all empty.
- Attributes: 31 names with `GetAttributeString` and `GetAttributeInt`, all empty.
- Classes: only `BonusItem` and `isActiveItem`.
- Dialog variables: the card's only one is the main item's `{s:mod_name}` (`extracted/panorama/layout/citadel_item_draft_option.xml:15-40`).
- Game data: the bonus is random per deal (13,651 replay bonus cards; the same item and round came with a median of 18 different bonuses).
- Entity fields and net tables: not reachable from script.
- Draft events: none carries an item.

Unproven:

- `Data()` on `BonusItemN` or the card: never tried, a property read in try/catch, very unlikely to hold an id.
- Catching `CitadelShowModTooltip(CUtlStringToken, CPlayerSlot)`: would give the item id at the dispatch, but it has the same token argument as `CitadelPurchaseModItem`, whose argument builder crashed the game (`git show 92e46ef:RESULT.md`:71-98), and a handler cannot be removed. Not safe to try in a match until the builder in `client.dll` is read.

## Fixes, ranked

1. Ask as soon as the bonus card's reveal starts: no 400 ms wait, no `shown.key` gate, owned list from the ahead reads. In the 3 logged cases the plate came 447-525 ms after the reveal start and a read took 116-132 ms, so the name is there before the plate and the call shows no later.
2. Hold only the bonus card's plate (and the take glow when that card is the take) until the read or 400 ms. Logged cost 144-184 ms on that plate. The fallback when 1 gets no tooltip.
3. Mark the call as waiting on the bonus: it still changes.
4. Tier average for an unread bonus: today's rule.

## Cost

The ask is a few panel calls a tick and 2 events; its redraw is engineMs 3-8 in 1 slice and reuses the cached estimate (the estimate's key leaves out the bonus reads). Round 2 held two asks and logged 1 slow tick. Keep ask moves in ticks that run no estimate slice, and the redraw after the estimate.
