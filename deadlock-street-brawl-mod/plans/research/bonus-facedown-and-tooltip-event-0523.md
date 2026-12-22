# Reading the bonus on a face-down card, and the tooltip event's crash risk

Answers: can the bonus name be read before its card turns, what state every logged bonus ask started in, what gates the bonus tooltip, is listening to CitadelShowModTooltip safe, which events with an item-token argument crash a script listener.

Probed Dec 17, 2026, 7:37-7:39 PM ET.

## A face-down read has never been tried

38 distinct `SBH bonusask` lines across `logs/console-*.log` and `plans/ev18/console-052*.log`: 31 read, 2 `no tooltip`, 3 `tooltip named X`, 2 `closed`.

- No ask ever started on a `hidden` card or within 100 ms of a reveal start.
- 0.5.5-0.5.15: 30 asks, all after the `reveal` class had gone, most 400-450 ms after the reveal start.
- 0.5.22: 2 started 54 and 63 ms after the reveal class went (read in 118 and 116 ms); 1 started 525 ms into the reveal and read in 132 ms. That is the earliest read on record.
- Both `no tooltip` results had the player's cursor on a card (`logs/console-2026-12-09-1357.log:6510-6521`, `logs/console-2026-12-12-1125.log:49700-49757`), so neither shows a gate tied to the reveal.
- All 7 asks with the draft state logged started in `CitadelItemDraftEnterState` 3.
- No main item name has been read from a tooltip on a face-down card either; the face-down main name comes from the `ItemName` label.

## What may gate the tooltip (neither proven)

- A face-down card is `visibility: collapse` (`extracted/panorama/styles/citadel_item_draft_panel.css:216-220`, `.anticipation` :228-232); `.reveal` plays 0.4 s (:234-241). The bonus picture is present and can be found, with no layout.
- The pictures are `<Image id="BonusItemN" class="BonusItem" hittest="false">` with no handler in the layout (`extracted/panorama/layout/citadel_item_draft_option.xml:34-39`): the mouseover action is set from C++.
- The game has an event `CitadelItemDraftOptionEnableTooltip` (no arguments); registered in the Dec 7 probe, never seen firing.

## A staged ask that settles it in one match

Try a bonus picture in up to three stages and stop at the first read:

1. Face down: once the set's names are known and the card has `hasBonusN` with `hidden` or `anticipation` (345-1,672 ms before its reveal in the logs).
2. At the reveal start (`reveal` seen).
3. Today's rule, reveal start + 400 ms.

Fields that settle it, on the `SBH bonusaskstart` / `SBH bonusask` lines: `stage` (facedown, reveal, shown), `cls` (card classes at the send), `sinceReveal` (ms, negative before), `state` and `sinceState` (last EnterState argument and its age), `width` (the picture's `actuallayoutwidth`), `cursorOnCard`.

Risks:

- A failed face-down try spends 1 of the 6 `ASK.tries` (`bonus-value.ts:80,114`) unless it ends as a refund.
- The names script hides a tooltip only while `sbh_ask` is set and for 0.3 s after when the name matches; a tooltip that opens after the ask ends, or anchors at a corner for a collapsed card, is not covered. `onmouseout` must always be sent at the end.
- `askNext`'s `shown.key` gate and `bonusTarget`'s `revealed` gate (`draft-screen.ts:290`, `bonus-value.ts:111`) block stages 1 and 2 today.

## CitadelShowModTooltip: shown unsafe

Current `client.dll`: 61,019,800 bytes, Dec 12, 2026 5:15 AM ET, ClientVersion 6913. Read with `objdump -d -M intel`.

- `CitadelShowModTooltip` is `CUIEvent<1,CUtlStringToken,CPlayerSlot>`; its argument builder at `client.dll+0x1b425b0` makes 3 slots, fills the panel and the player slot, and never writes the item-token slot.
- `CitadelPurchaseModItem` is `CUIEvent<1,CUtlStringToken>`; its builder (now `client.dll+0x1cc7e00`) makes 2 slots, fills the panel and leaves the token at 0. This is the defect behind the Dec 7 crashes (`v8.dll+0x409821`, `push [r10]` with r10 = 0; `git show 92e46ef:RESULT.md`:55-99).
- The fault is inside V8 while arguments are pushed, before the handler's first line: no try/catch or log line in the handler can run, and the item id would not arrive even without a crash.
- No event with a `CUtlStringToken` argument has ever been listened to without a crash.
- It is also the shop's own tooltip event, so a shop hover may fire it.
- Not checked: the three variants (`...FromPreview`, `...FromSearch`, `...FromSignoutData`); the Panorama dispatch path itself.

Listened to safely with `$.RegisterForUnhandledEvent`: `CitadelItemDraftEnterState`, `CitadelOpenItemDraft`, `CitadelExitItemDraft` (fired); `CitadelItemDraftReroll`, `CitadelItemDraftSkip`, `CitadelItemDraftOptionEnableTooltip`, `CitadelQuickbuyItemsChanged`, `CitadelHeroSelected` (registered, not seen firing).

The strings hold `UnregisterForUnhandledEvent`; its script signature is not read from the binary.
