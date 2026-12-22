# Draft open and close events seen in this game (extracted files, probe logs)

Answers: which event fires when the Street Brawl draft opens and closes, CitadelOpenItemDraft, CitadelExitItemDraft, CitadelItemDraftEnterState states, what crashed, which classes the draft panel toggles, how to try an event safely.

Researched Dec 16 2026, 7:55 PM ET, from `extracted/`, `logs/console-*.log`, `logs/PROBE2-match-0115.md` and `git show 92e46ef:RESULT.md`. No game run; the events were last seen firing in the Dec 7 game build.

## The draft panel

- Layout `extracted/panorama/layout/citadel_item_draft_panel.xml`, root `<CitadelItemDraftPanel>` (:7); the HUD places it as `<CitadelItemDraftPanel id="ItemDraft" />` (`hud.xml:242`). It is a permanent HUD child, `visibility: collapse` by default (`styles/hud.css:222-229`); the game's C++ shows it.
- The mod's script context is created at HUD load, about 80 s before the first draft (`logs/console-2026-12-07-0115.log:283` against the open at 1:15:06 AM ET), so the script's load or an `onload` cannot signal an open.
- `ctx.visible` is one property read. No `Game`, `GameUI`, `Players`, `Entities`, `GameEvents` or `CustomNetTables` global exists (`logs/PROBE2-match-0115.md:166-167`); the game ships no draft script. Any state read needs a timer.

## Events that fired

Registered with `$.RegisterForUnhandledEvent` in the probe builds and seen firing (over all logs: EnterState 40+, Open 30+, Exit 66 lines, `grep 'SBP2 event\.' logs/console-*.log`):

- `CitadelOpenItemDraft`: at every draft open in the 11:06 AM ET Dec 7 match (12 picks, no crash, `logs/console-2026-12-07-1127.log`), within 20 ms of `CitadelItemDraftEnterState`.
- `CitadelItemDraftEnterState(n)`: 0 at a match's first open, 4 at later opens, 2 and 3 as cards are dealt, 5 after the last pick. The first open's panel read `visible=true` 160 ms after the event (`0115.log:4586-4597`).
- `CitadelExitItemDraft`: about 1 s after `EnterState(5)`; the panel reads `visible=false` 40 to 500 ms later (`1127.log:6991,7004,7008`). It also fires with no draft open: twice at match start (`0115.log:3969,3996`) and 2 to 3 times near match end (`1127.log:45069-45071,49701,49709`).
- `ItemDraftRoundChanged` cannot be registered ("not a valid event type", `PROBE2-match-0115.md:93,99`).

## What crashed

`CitadelPurchaseModItem` (v8 reads an unfilled second argument slot on a card pick, Dec 7 12:52 AM and 1:15 AM ET); `CitadelShopModIconClickedInPurchasePanel` has the same hole in its argument builder; `RegisterEventHandler('Activated', card)` was on the stack before a crash; `SetFocus`. The Open, Exit and EnterState argument builders fill every slot ("fired many times with no harm", `git show 92e46ef:RESULT.md` :55-99).

## Classes and other signals

- Root classes: `NoDraftsAvailable.Waiting` at open, `ShowLogo` at the first set, none while cards show, `Finish.NoDraftsAvailable` with `visible=false` after close (`0115.log:4597,5279,5299`; `1127.log:7008`). `Waiting` and `Finish` carry a 1 s opacity transition (`styles/citadel_item_draft_panel.css:15-32`).
- Global class `gItemDraftOpen` (`hud.css:231`; `hud.xml:321`); the draft layout's own `GlobalClassListener` takes only `gPVE gStreetBrawl`.
- `PanelStyleChanged`, `StyleClassesChanged`, `PropertyTransitionEnd`, `PanelLoaded`, `onvisible`, `RegisterEventHandler`: 0 uses in `extracted/panorama`. A class read is no cheaper than `ctx.visible` and still needs a timer.

## Approaches, ranked

1. `$.RegisterForUnhandledEvent` on `CitadelOpenItemDraft` and `CitadelExitItemDraft` (and `CitadelItemDraftEnterState` for its number), each event followed by a `visible(ctx)` check because Exit fires spuriously, with a slow `visible(ctx)` safety timer. The only signal seen at every open and close.
2. The same `ctx.visible` read at a longer interval (1 s): no risk, up to 1 s late.
3. `gItemDraftOpen` or root classes: no gain over `visible`.
4. Panel change or transition events: no evidence in this game.

A timer cannot go entirely: `hiddenTick` runs `pipTrack` while ability points are owed after the draft closes (`src/draft/main.ts:20-25`).

## What the next match's console.log must show for approach 1

An event line at each open, then `visible=true` within about 0.2 s; an Exit line after `EnterState(5)`, then `visible=false` within 0.5 s; no safety-timer line saying it found the draft open before any event; no crash through the picks and re-rolls.

## Practices from the probes

- One log line per registration (with the handle) and per firing (name, argument, `visible`), as `SBP2 event.<name>` did (`git show 92e46ef:src/scripts/sb_probe.js` :1196-1226).
- Each `$.Register*` call in try/catch, the throw logged.
- The build's `refuse` list of crash names stays (`scripts/build/main.ts:71-78`).
- A fallback beside the event, as `pollHover` backs the plate mouse events (Code-Notes-src.md:309).
- No probe script in a release: the event line is a permanent `SBH` line, which is product logging under AGENTS.md.
- `$.RegisterForUnhandledEvent` is not yet declared in `src/draft/panorama/api.d.ts` (:27-34).
