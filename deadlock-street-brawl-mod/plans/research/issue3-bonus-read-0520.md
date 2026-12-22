# Issue 3, the bonus item read, and the Dec 16 match on 0.5.20

Answers: what GitHub issue 3 asks, why bonus item names go unread, which fix ranks first, what resolved means, which calls the user followed in his 0.5.20 match, tick times in that match.

Researched 2026-12-16, 6:28-6:33 PM ET.

## The issue

- The repo has one issue, open or closed: #3 "Read every bonus item before the full release", open, label `enhancement`, opened Dec 16 5:05 PM ET, no comments.
- Its own test: "Every bonus card of a logged match carries its bonus item's name in the `SBH draft` line, checked over several matches in the game."

## Where the name is read

- Only in `src/draft/panorama/bonus-tooltip.ts`. The card is checked for classes `hasBonus1` / `hasBonus2`; the picture is `find(card,'BonusItemN')`, of which only the class `isActiveItem` is read.
- The name comes from the HUD attribute `sbh_tip` (`hudAttr(ATTR.tip)`, `hud.ts:11`), filled two ways: (a) `watchBonusTip` (:17-33), when the user hovers a card with `hasBonus1` and `hoverStyle`; (b) `askBonus` / `askStep` (:62-99), which dispatches `onmouseover` on the picture, reads the tooltip, then dispatches `onmouseout`.
- `bonusFromTip` (`bonus-value.ts:73`) accepts a name only when it is draftable, not one of the three cards and not owned.
- The ask does not start: while an ask runs, within 450 ms of the last one (60 ms after a read), before all cards are revealed, while any tooltip is open, with no target left (6 tries per picture, `bonusTarget`), or when `BonusItemN` is not found.
- It ends with no name on `new set`, `event refused`, `no tooltip` or `tooltip named X` after 400 ms, or `closed` (`draft-screen.ts:367`). `bonusRead` (:101-108) then logs `name:''`. Callers: `draft-screen.ts:199, 237, 303, 315`.
- With no name, `bonusPart` (`card-value.ts`, Code-Notes-src.md:56) uses the average win value of the part tier's free draftable items.

## How often the name is read

By version, over `logs/console-*.log` plus the game's log: 0.4.0 0/10, 0.5.1 0/8, 0.5.5 1/1, 0.5.6 4/4, 0.5.8 8/14, 0.5.11 1/1, 0.5.12 7/7, 0.5.13 3/4, 0.5.14 2/3, 0.5.15 2/2, 0.5.20 0/0. Since 0.5.5: 27 of 35.

Ask outcomes in the logs: read 28, `no tooltip` 2, `tooltip named X` 3 (Superior Duration, Spirit Burn, Superior Cooldown), `closed` 1. Every failed ask was `"try":1`: no picture got a second try although `ASK_TRIES` is 6. The other 2 unread cards had no ask logged.

## Game files

- `#BonusItem1` / `#BonusItem2` are `<Image class="BonusItem" hittest="false">` (`extracted/panorama/layout/citadel_item_draft_option.xml:34-37`): no src, item name or tooltip in the layout; the CSS only places them.
- `src/draft/panorama/api.d.ts` types no image getter; Valve's Panorama typings (ModDota `panels.d.ts`) give ImagePanel only SetImage, SetScaling, SetImageFromPanel. The packed data has no picture-to-item map.
- The bonus is not fixed by game data: one item of the used-up part's tier, dealt per card.

## Approaches, ranked

1. Fix the retries of the existing ask. All 6 failed asks stopped at try 1, and 3 failed on a tooltip naming another item, most likely the user's own hover. Retry after `tooltip named X` and `no tooltip`, and ask again once the user's tooltip closes. Uses only the dispatch already proven safe: no `SetFocus`, no purchase event. Code: the try counting and gating in `askBonus` / `askStep` (`bonus-tooltip.ts:62-99`), `bonusTarget` (`bonus-value.ts:80`), one `bonusask` line per retry, Code-Notes-src.md.
2. Read the image source: no getter exists; likely dead.
3. Panel attributes and classes: tried, gave nothing.
4. Derive from game data: impossible, the bonus is random.
5. Fallback: list the possible items.

Unverified: why the failed asks never retried (the pick within 450 ms, the open-tooltip gate at :81, or a changed key). The lines after each failed ask in logs 09-1357 (drafts 12, 49, 68), 12-1125 (d16), 12-2033 (d17), 12-2347 (d10) were not read.

Unverified: whether a rejected "tooltip named X" was the real bonus wrongly rejected because it equals one of the three cards, or a stale tooltip from the user's hover.

## Why failed asks got no second try (second research round, 6:51 PM ET)

This replaces the two unverified lines above and approach 1's wording: the retry itself works. Draft 16 of `logs/console-2026-12-12-1125.log` (0.5.12) failed on try 1 and read "Opening Rounds" on try 2.

Every failure ended with the user's pick. After a card goes `selected` / `dismiss`, `seen.spentKey = key` (`draft-screen.ts:212-214`) makes `step()` skip `showSet` (`:366`), and an ask in flight ends `closed` (`:367`). Before the pick, a second try was held back by:

| Log, draft | Outcome of try 1 | Pick after | What held the retry |
| --- | --- | --- | --- |
| 09-1357 (0.5.8), 12 | `no tooltip` | 441 ms | the 450 ms gap after a failure (`bonus-tooltip.ts:48, 81`) |
| 09-1357, 49 | `closed`, never sent | 78 ms | the pick itself |
| 09-1357, 68 | `tooltip named Superior Duration` | 716 ms | the user's own tooltip stayed open on card 1 (`tipNow`, `:81`) |
| 12-2033 (0.5.13), 17 | `tooltip named Spirit Burn` | 289 ms | the 450 ms gap |
| 12-2347 (0.5.14), 10 | `tooltip named Superior Cooldown` | 124 ms | the 450 ms gap |

Three unread bonus cards had no ask at all, all in 09-1357: draft 8 (the user hovered cards from 63 ms after the last reveal until the pick 4.5 s later: the open-tooltip gate); draft 42 (card 3 still in `reveal` at the pick, 1,715 ms: the all-cards-revealed gate, `!revealed.every(Boolean)` at `:81`); draft 58 (the reveal gate, then the open-tooltip gate; the bonus card itself had been revealed about 880 ms before the other gate lifted).

All 3 rejected names were the card under the user's cursor, one of the set's three cards; `bonusFromTip` (`bonus-value.ts:73-78`) was right to reject them. A bonus comes from the used-up part's lower tier, so it cannot be the card's own name.

`bonusTarget` (`bonus-value.ts:80-89`) does not block a retry. Tests today: `rule.test.ts:82` and `:90` cover `bonusFromTip` and `bonusTarget`; nothing covers the gating in `askBonus` / `askStep`.

The smallest change, three parts, none dispatching while the user's tooltip is open:
- (a) In `askEnd`, the gap after `no tooltip` and `tooltip named X` is the 60 ms used after a read. Would have allowed a retry in drafts 12, 17 and 10.
- (b) In `askBonus`, gate on the target card's own `revealed[slot-1]`, not on all three: `bonusTarget` takes `revealed` and skips unrevealed cards. Would have opened about 600 ms in draft 58.
- (c) In `askStep`, a rejected tooltip that names one of the set's cards ends the ask without spending a try.
- The gating becomes a pure "may ask" predicate and the try refund in `bonus-value.ts`, with tests.

What stays unread with `tipNow` kept: a set where the user's cursor sits on a card from the reveal to the pick (drafts 68 and 8: 2 of the 8 unread since 0.5.5).

## What resolved can mean

- From tests and logs alone: unit tests of `bonusTarget` and the retry gating (a failed ask leaves a try and is asked again; a rejected tooltip counts as a try, not an end); `npm run golden -- --diff` unchanged; `npm run check`.
- Only matches the user plays meet the issue's own test. Bonus cards are about 10% of sets, so 2 to 3 matches.

## Practices that apply

Accept a name only through `bonusFromTip`; keep the tier-average fallback; one copy of logic (the candidate list exists in both `card-value.ts` and `bonus-value.ts`); the reason goes in Code-Notes-src.md in the same change; keep every `SBH` line (`npm run report` reads `bonusask`); 1,698 bytes of vpk room before any size work.

## The Dec 16 match on 0.5.20

- Log: `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log`, 6:16 to 6:27 PM ET, not yet copied to `logs/`. Start line: version 0.5.20, built 2026-12-16 17:44 ET.
- Solomon, rounds 1 to 3, 10 drafts (draft 8 re-rolled into 9), 0 bonus cards.
- The user followed 8 of 10 calls. Not followed: draft 6 (R2 set 3; Hollow Point, Superior Cooldown, Tankbuster), call "take Superior Cooldown", he took Tankbuster; draft 8 (R3 set 2; Armor Piercer, Radiant Regeneration, Counterspell), call "take Radiant Regeneration", he re-rolled.
- No `SBH fail` lines, no `?` cards; every draft has a call and a plate line.
- `SBH perf`: round 1 avg 8.95 ms, max 794 ms; round 2 avg 50.2 ms over 122 steps, max 873 ms.
- Known and old: `sb_helper.css` keyframe parse warnings and "missing animation: SbhFadeIn/SbhTagGroove" (in logs since Dec 8); `SBH state` once read " <!plural: variable rerolls not found> Remaining" before the HUD filled; 14 of 30 plate entries are `on:false` when logged.
