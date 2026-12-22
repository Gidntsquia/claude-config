# The names and imbue scripts' polling: what it is for, what it costs, how to cut it

Answers: why the item-name script polls 33 times a second, what depends on its timing, how to cut the names and imbue scripts' polling without losing a bonus read, how to measure their cost, which checks cover the two .js files.

Researched Dec 16 2026, 8:06 PM ET, from `src/`, `extracted/`, `logs/console-*.log` and the Code-Notes. No game run.

## What each script is for

- Names (`src/names/sb_helper_names.js`) writes to the topmost panel (`top(ctx)`): `sbh_names`, a `|` list of the last 80 names (:37-54), read by the draft script for slot naming (`draft-screen.ts:252,260,279,309`); `sbh_tip`, the tooltip's name now (:56-62), read by `watchBonusTip` and `askBonus` (`bonus-tooltip.ts:19,78`); and while `sbh_ask` is '1' it sets the tooltip's opacity to 0 (:63-74). One `SBH name` line per new name. Over all logs the tooltip route named 19 slots, against 2,052 by class and 178 by pick.
- Imbue (`src/imbue/sb_helper_imbue.js`) reads `sbh_imbue` (written at `draft-screen.ts:161`), colours the suggested option (:56-77) and writes `SBH picker` and `SBH imbue` (`picker:true`) per open.
- The contexts share no variables; they talk only through attributes on the topmost panel (Code-Notes-src.md:9). Nothing tells the names script whether a draft is open.

## What depends on the names script's timing

`askBonus` sets `sbh_ask` (`bonus-tooltip.ts:89`) and sends the mouseover on the next draft tick (:90-93), because the names script keeps the tooltip unseen only while the attribute is set (Code-Notes-src.md:212). So a names tick must land inside one draft tick (0.05 s busy) and must copy the name to `sbh_tip` before `ASK.waitMs` 400 ms runs out (`src/draft/core/bonus-value.ts:80`: `{waitMs:400, gapMs:60, tries:6}`). Measured read time: min 114, median 140, max 329 ms (`bonus-no-hover-0520.md:30`); the tightest pick on record came 137 ms after the card landed. No written reason exists for 0.03 s, 0.2 s or 0.1 s themselves.

The fast rate is needed only while a draft is open or `sbh_ask` is set. `sbh_names` matters across the match but only needs each tooltip caught once.

## Where the scripts run

- C++ creates all four layouts; none is included by another layout, except the static `<CitadelHudQuickbuyEntry id="QuickbuyNext" />` (`hud_quickbuy.xml:29`). Tooltips belong to `TooltipManager` (`hud.xml:374`). Both popups start with class `Hidden`.
- `SBH name` lines over all logs: tooltip under the HUD 1,249, tooltip under the main-menu dashboard 124, quickbuy entry 10, sell popup 0; 27 `SBH picker`. So the names script also polls 33 times a second in main-menu tooltips, writing to a root no mod script reads.
- Unverified: how many instances run at once and whether tooltip and picker panels are reused or made per show; the lines carry no instance field.

## Signals

Classes: `CitadelTooltipModDetails.TooltipVisible`; `PopupActivatedAbilitiesSelection.Hidden`. Events: none. `CitadelQuickbuyItemsChanged` and `CitadelItemDraftOptionEnableTooltip` were registered in the probes and never fired; `CitadelShowModTooltip` was never registered; no tooltip, quickbuy, sell or imbue-popup event has been seen firing. Nothing can wake a stopped loop.

## Cost per tick in panel calls

- Names, tooltip closed (33 a second): `paneltype`, `BHasClass`, `top(ctx)` (d+1 `GetParent`, d the depth, at least 2, unmeasured), `GetAttributeString('sbh_ask')`, `$.Schedule`: 4+d calls. Open, same name: plus `FindChildTraverse('ModName')` and `.text`; an empty `ModName` adds a whole-subtree search for `modNameToPurchase`, an id the tooltip lacks. At d=4 about 270 to 330 calls a second from one tooltip.
- Names, quickbuy and sell (every 0.2 s each): `paneltype`, up to 2 `FindChildTraverse`, `.text`.
- Imbue (every 0.1 s): closed, `BHasClass('Hidden')` and `$.Schedule`; open, about 9+d calls.
- Fixed for a panel's life: `top(ctx)`, `paneltype`, the name label panels, `SignatureSlotMenu` and `abilitiesContainer`. `sbh_imbue` changes only per hero.

## Approaches, ranked

Names:

1. Read `top(ctx)`, `paneltype` and the label panels once at load; re-find a label only when it comes back null. Removes about 60% of a closed tick; no timing change.
2. Two speeds: 0.03 s while the topmost panel carries a draft-open attribute set by the draft script, or `sbh_ask` is '1'; 0.2 s otherwise. 3 to 6 times fewer calls outside drafts. Risk: a buy-phase tooltip shorter than 0.2 s goes unnamed (19 slots ever came by this route).
3. In a dashboard root: only the `sbh_names` work, at the slow rate.

Imbue: read the lookups once; read `sbh_imbue` and the menu once per open; 0.25 s while `Hidden`, 0.1 s while open.

## Measuring

No baseline exists. In a match: one low-rate perf line per script (ticks, ms, max ms, from). Without the game: each file is an IIFE reading `$`; a `node:test` can set `globalThis.$` to a fake whose panels count `GetParent` and `FindChildTraverse`, import the script and step its ticks. It would be the first such test; the count before the change is the baseline.

## What must keep working

- The hide while `sbh_ask` is set, one draft tick before the mouseover; names accepted only through `bonusFromTip`.
- `Mod-Confirmed-In-Game.md`: "Naming your items 21 of 21", the `Imbue:` suggestion, "the suggested ability was highlighted", the bonus item read without moving the mouse in 139 ms. The sell popup has no confirmed row and 0 logged names.
- `SBH imbue` keeps `item`, `bar`, `picker` (`scripts/report/analyse.ts:149-155`); nothing reads `SBH name`; a new line kind goes in `DIAG_KINDS` (`analyse.ts:41`) for the report to count it.

## Checks on the two files

oxlint, prettier, tells and jscpd cover them; tsc and knip do not; no test does. esbuild bundles each with `panel_walk.js` as an IIFE (`scripts/build/bundle-mod.ts:29-44`); the refuse list checks them (`scripts/build/main.ts:73-78`, :141).
