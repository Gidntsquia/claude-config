# Panorama routes to a draft-open signal without a poll (online sources)

Answers: which Panorama events can tell a Deadlock script a panel opened or the draft phase began, which exist in Deadlock's build, which are proven, ranked by crash risk, any published cost of a $.Schedule poll.

Researched Dec 16 2026, 7:56 PM ET. Online sources plus the earlier probe notes. No game run.

## What Deadlock's script API has

- The Dec 7 probe match: `$` has `RegisterForUnhandledEvent`, `UnregisterForUnhandledEvent`, `RegisterEventHandler`, `RegisterKeyBind`, `Schedule`, `CancelScheduled`; the `GameEvents` global is undefined (`/home/jaxon/files/deadlock-street-brawl-helper/plans/research/advice-mod.md` lines 13, 15; `probe2.md` line 11).
- `CitadelItemDraftEnterState` fired in that probe match with state 0, 1 and 2, with no crash (advice-mod.md line 15).
- Call shapes, from CS2's own main menu: `$.RegisterEventHandler('PropertyTransitionEnd', panel, (panel, propertyName) => bool)`; `$.RegisterForUnhandledEvent(eventName, fn)` (https://raw.githubusercontent.com/SteamTracking/GameTracking-CS2/master/game/csgo/pak01_dir/panorama/scripts/mainmenu.js lines 76-88).

## Names in Deadlock's Panorama binary

`PanelStyleChanged`, `StyleClassesChanged`, `StyleFlagsChanged`, `PanelStylesInvalidated`, `PropertyTransitionEnd`, `AnimationEnd`, `PanelLoaded`, `Activated`, `ScrolledIntoView`, `onload`, `SetPanelEvent`, `CancelScheduled` (https://raw.githubusercontent.com/SteamTracking/GameTracking-Deadlock/master/game/bin/win64/panorama_strings.txt). No `onvisible` and no panel-visibility event. A string in the binary shows the name exists, not that it reaches script. No source gives the arguments of `StyleClassesChanged` or `PanelStyleChanged`.

## Game events

`game.gameevents` (https://raw.githubusercontent.com/SteamTracking/GameTracking-Deadlock/master/game/citadel/pak01_dir/resource/game.gameevents) defines `street_brawl_state_changed` (lines 189, 642), `player_drafting_changed` (427), `hero_draft_order_changed` (198), all with no fields. Script reaches these only through `GameEvents`, which Deadlock lacks. The network dump has `m_ItemDraftRoundState (change callbacks: ItemDraftRoundChanged)`: a C++ field callback, not a proven Panorama event. `CitadelItemDraftEnterState` and `CitadelOpenItemDraft` appear nowhere public; the names come from the repo's own client.dll strings (probe2.md line 25).

## Approaches, ranked

1. `$.RegisterForUnhandledEvent('CitadelItemDraftEnterState', fn)`: the only one that has fired in Deadlock. Unproven: what each state number means, that a state always comes before the cards are filled (cards got their size up to 1.7 s after the draft line, advice-mod.md line 20), that it fires on every open and on a rejoin.
2. `$.RegisterEventHandler('PropertyTransitionEnd', ownPanel, fn)` with a CSS transition on the mod's own child panel: Valve uses the event in CS2 on panels it owns. Unproven: that Deadlock sends it to script, and that a transition starts when the panel goes from hidden to shown. Nobody online uses it as a change detector.
3. `StyleClassesChanged` or `PanelStyleChanged` on the panel: names only.
4. `onload` or `PanelLoaded` of the mod's own layout: fires once at load, not on each show.
5. `GameEvents.Subscribe`: Dota only; unavailable in Deadlock.

Other `Citadel*` events with unproven arguments carry crash risk like the two that crashed; each is tried alone in one match.

## What others do

The only Deadlock Panorama mod source found polls: MrHakan/deadlock-modkit `src/hud.js` re-arms `$.Schedule` at 0.5 s (lines 246, 264-269) and checks `visible` and `BHasClass` each pass (https://raw.githubusercontent.com/MrHakan/deadlock-modkit/main/src/hud.js). No public Deadlock mod was found that detects a panel opening by event.

## Cost of a $.Schedule poll

Unverified: no published figure or developer statement on the cost of one `$.Schedule` call or on polling every 0.1 to 0.25 s was found for Dota 2, CS2 or Deadlock (searches "Panorama $.Schedule performance polling Dota 2 custom game cost" and a moddota variant returned nothing relevant). The repo's own logs are the only measurement: `plans/research/poll-cost-0521.md`.
