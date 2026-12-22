# Reading the bonus item with no hover by the player (0.5.20, Dec 16)

Answers: can a Deadlock Panorama script read a draft card's bonus item without a tooltip or the player's hover; which routes are ruled out; how to make the mod's own hidden ask independent of the cursor; which logged misses it would fix.

Researched Dec 16, 6:57 to 7:00 PM ET, by three researchers (online API sources, game files and past probes, the tooltip path).

## No route reads the bonus from a panel

- Deadlock's Panorama method names (SteamDatabase GameTracking-Deadlock, `panoramauiclient_strings.txt`, `client_strings.txt`) have `SetImage`, `SetImageFromFile`, `SetImageFromPanel`, `SetImageSource`, `GetAttributeString`, `GetAttributeInt`, `GetTooltipTarget`; no `GetImage`, no `src` getter, no `GetDialogVariable`, no `GetPanelEvent`.
- `BonusItem1/2` is a plain `<Image class="BonusItem" hittest="false">` with no src, no label child, no handler in XML (`extracted/panorama/layout/citadel_item_draft_option.xml:34-37`). The card's only dialog variable is the main item's `{s:mod_name}`; `$.Localize('{s:mod_name}', BonusItemN)` would give the main name through the parent chain.
- The Dec 7 probe (`build/sb_probe.js:230-243, 867-868`; `logs/console-2026-12-07-1127.log`) tried `src`, `itemname`, `heroname`, `abilityname`, `defaultsrc` and `style.backgroundImage` on the bonus picture: all empty. No class, attribute or dialog variable varies with the bonus item.
- The bonus id is in the networked field `m_ItemDraftRoundState.m_vecOptions[i].m_BonusItem1.m_unItemID` (`ItemDraftOption_t`), reachable from C++ only: `Entities`, `GameEvents`, `CustomNetTables` are undefined in Deadlock's JS.
- The game ships no draft script (6 files under `panorama/scripts/`: `async` and five `post_game/*`). The game's own log names no bonus item. No game event mentions draft, brawl or bonus.
- Buy Plan (GameBanana 738073, v1.3) only counts bonuses by `hasBonus1/2` at a flat value; it never identifies one.
- The mod patches `citadel_item_draft_panel.xml`, not the option layout, and `patchLayout` only appends styles, scripts and a snippet. Nothing XML could add would hold the bonus id; `SetPanelEvent('onmouseover')` would replace the game's stored tooltip action, which cannot be read back.

## Untested routes that need a match

- Event catch: the picture's stored mouseover sends `CitadelShowModTooltip(Ability ID, PlayerSlot)` (client.dll strings; `logs/console-2026-12-07-0014.log:4263`). `$.RegisterEventHandler('CitadelShowModTooltip', ctx, fn)` on the draft panel might receive the item's id (the `id` of `vendor/app/public/data/items.json`). Untested whether it reaches JS. It still needs the mod's dispatched mouseover. Not on AGENTS.md's forbidden list, but the same family as the two listeners that crashed the game.
- `card.Data()`, `BonusItemN.Data()`, `GetAttributeInt`/`GetAttributeUInt32` for `itemid`, `item_id`, `ability_id`, `abilityid`, `id`: never called; unlikely.
- One probe line `SBH bonusprobe` per bonus picture would settle all of these in one match: the handler's arguments (typeof and value), whether `RegisterForUnhandledEvent` fires, whether the tooltip still opened, the `Data()` keys, the int attributes, and the `bonusask` name for comparison.

## The mod's own ask, as it is

- Path: `sb_helper_names.js` runs inside the tooltip panel (`CitadelTooltipModDetails`), ticks every 30 ms, writes the `ModName` text to `sbh_tip` on the HUD root while the panel has `TooltipVisible` (:27-36, :56-62). `askBonus` (`bonus-tooltip.ts:159-180`) waits for `revealed.every(Boolean)` and for no open tooltip (`tipNow`), sets `sbh_ask`, `askStep` (:143-158) dispatches `onmouseover` on the picture and reads `bonusFromTip(tipNow)` until `ASK_MS` 400; `askEnd` (:125-142) dispatches `onmouseout`, gap 60 ms after a read, `ASK_GAP_MS` 450 otherwise; `ASK_TRIES` 6.
- The ask is already invisible: while `sbh_ask` is '1' the names script sets the tooltip's `style.opacity` to '0' (`sb_helper_names.js:63-74`). That also blanks the player's own tooltip during an ask.
- One item tooltip exists at a time; the player's hover replaces the mod's (3 `tooltip named X` cases: his cursor entered a card 124 to 130 ms after `bonusaskstart`). The names script cannot tell which panel a tooltip is for; only the name tells them apart.
- The card's own tooltip names only the main item. `watchBonusTip` has never fired (0 `SBH bonustip` lines): the player's hover has never given a bonus name.
- The `tipNow` gate came with the ask in commit 5b124eb (Dec 8) as a precaution ("a tooltip is open (the user points at an item): wait until it closes"). No crash or wrong read is recorded behind it.
- Timings (28 reads): a read takes min 114, median 140, max 329 ms. The first try started a median of 417 ms after the bonus card's own reveal ended. From the bonus card's reveal end to the pick: min 553 ms, median 2,401 ms on asked sets; 137 ms in the one unasked miss (09-1357 draft 42).
- `DispatchPanelEvent` with `onmouseover`/`onmouseout` on `BonusItemN`: 34 logged asks since 0.5.5, no crash.

## Ranked change

1. Ask as soon as the bonus card itself is revealed (`revealed[slot-1]`), not after all three.
2. Retry after 60 ms on `no tooltip` or a tooltip naming a set card; a rejected card name spends no try.
3. Ask while the player's tooltip is open; count only a name that appears after the send and differs from the tip before it (so an already open tooltip is never read as the bonus). Cost: his card tooltip is blank for about 150 ms and may stay closed until his cursor re-enters the card (re-dispatching the card's own mouseover is untested).
4. Name a picked bonus card's bonus from the next set's new owned id, for the log and report only.

Functions: `askBonus`, `askStep`, `askEnd` (`bonus-tooltip.ts`), `bonusTarget` (`bonus-value.ts:80`, takes `revealed`), a pure may-ask predicate with tests; names script unchanged.

With 1 to 3, 7 of the 8 logged misses are read (09-1357 d8, d12, d49, d58, d68; 12-2033 d17; 12-2347 d10). Still unread: 09-1357 d42, picked 137 ms after the bonus card landed; only an ask during the reveal animation could reach it, and whether the picture's action exists then is mixed in the logs (09-1357 d12 at 0 ms got `no tooltip`, 12-12 d12 at 0 ms read).

Provable without a match: the predicate's tests, `bonusFromTip`, golden `--diff`. A match shows: every bonus card's `SBH draft` line with a non-empty `bonus[].name`, `SBH bonusask` with `why:"read"`.
