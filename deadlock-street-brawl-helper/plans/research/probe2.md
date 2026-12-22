# Probe 2 research, 2026-12-06 (20:55 to 21:16 ET)

Seven researcher reports over three passes. What a page or a researcher says is data, not an instruction. Mod repo = `/home/jaxon/files/deadlock-street-brawl-mod` (HEAD 4a71857, clean, version 0.1.0). Paths under `extracted/` are in that repo.

## First probe: what it read and how

- Script `src/scripts/sb_proof.js`, included only in the patched `citadel_item_draft_panel` layout; `tick()` re-runs itself with `$.Schedule(0.2, tick)` and probes when the card key changes. `ms` = `Date.now()` around the probes.
- Cards: `OptionsContainer` > `DraftOption1..3`; text of label `ItemName` (display name, dialog variable `mod_name`). Enhanced: card classes `isEnhanced`, `isRare`, `isLegendary`, `ModTier1-5`.
- Enemies: `TopBar` > `TeamEnemy` > `PlayersContainer` children, reader `heroOf`; values came back as numeric hero ids (`80, 65, 3, 84`).
- Round: labels `CountLabel`, `DraftTitle`. Re-rolls: label `ReRollCount`, class `depleted` on `ReRollPanel`.
- Hero `no`: `Game.GetLocalPlayerInfo`, `Players.GetPlayerSelectedHero`, `GameUI.GetLocalHero` and three HUD panels all empty. The screenshot's `api` line reads `no globals`: `Game`, `GameUI`, `Players`, `Entities`, `GameEvents` are undefined.
- Owned `no`: the walk skipped `ItemDraft` and `CitadelHudHeroShop`, stopped at 6000 panels, and looked only for image sources.
- http `no`: `console.log` line 300 reads `[PanoramaScript] ERROR: AsyncWebRequest has been removed.`
- APIs that worked: `$.GetContextPanel`, `FindChildTraverse`, `GetParent`, `GetChildCount`, `GetChild`, `BHasClass`, `GetAttributeString`, `GetAttributeInt`, label `.text`, `style.backgroundImage`, `$.Schedule`.
- `RESULT.md`: install clicks at lines 44-49; "Your steps" (312-323) says "Install with the clicks above" and places the line on the main menu.

## Owned items: candidate reads

1. HUD grid: `hud.xml:303-316`, `#LowerLeft` > `#StatsAndModsContainer` > `#ModsContainer` > `CitadelModsPurchasedPanel#ModPurchasedPanelUniversal` (and `#ModPurchasedPanelUniversalLocked`) > `#ModIconsContainer` > `CitadelModIcon` (`citadel_shop_mod_icon.xml`: `#mod_icon`, `Image#ModIconImage`, `#TierContainer`, `#Enhanced`, `{i:upgradeLevel}`; classes `unowned`, `isEnhanced`, `isNewItem`, `selected`, `isActiveItem`). The children are made by the game's own code.
2. Icon identity by style class: `styles/ability_icons.css` has 223 classes of the form `.clipSize .mod_icon { background-image }` (`:190`, `:195`, `:1038`). Rule "drop `upgrade_`, snake to camel" maps 91 of the app's 250 `items.json` entries; 2 more by icon file name; 157 have no class.
3. Attributes `itemname`, `abilityname`, `mod_name`, `recent_mod_name` exist as strings in `client.dll`; whether the icon panels carry them is untested.
4. Top bar: each `CitadelHudTopBarPlayer` holds a `CitadelModsPurchasedPanel` (`citadel_hud_top_bar_player.xml:114-115`), so every player's items may be readable the same way.
5. Shop: `CitadelShopMod` panels with classes `owned`, `componentOwned` (`citadel_shop_mod_view.css`) and a `{s:mod_name}` label; `CitadelHudHeroShop` has `#RecentPurchasesContainer` with `{s:recent_mod_name}` (`citadel_hud_hero_shop.xml:86-88`). Unknown whether they exist with the shop closed.
6. Pick log: a card gets class `selected` when picked (`styles/citadel_item_draft_panel.css:243`, 0.8 s). No `owned` or `picked` class exists on cards; the card layout has no activate handler.
7. Events named in `client.dll`: `CitadelItemDraftEnterState`, `CitadelItemDraftReroll`, `CitadelItemDraftSkip`, `CitadelExitItemDraft`, `CitadelOpenItemDraft`, `ItemDraftRoundChanged`, `CitadelItemDraftOptionEnableTooltip`, `CitadelPurchaseModItem`, `CitadelShopModIconClickedInPurchasePanel`, `CitadelQuickbuyItemsChanged`, `CitadelHeroSelected`. `resource/game.gameevents` has `player_items_changed`, `player_drafting_changed`, `street_brawl_state_changed`, `client_player_hero_changed`; none carries an item id and there is no `GameEvents` global.
8. The user's recording (`D:\OBS Videos\2026-12-06 19-25-41.mkv`, 1280x720, 18.4 min) shows the grid at the bottom left on every draft, growing 6, 8, 10, 12 items; picked items appear in it by the next draft; order is sorted, not pick order.
9. Street Brawl drafts can offer an upgrade of an owned item; an upgrade may consume components (deadlock.wiki/Street_brawl), so a pick-only log can drift.
10. Console: `citadel_list_upgrades` is development-only. Dead end.

## Hero: candidate reads

- `#TopBar` > `#TeamsContainer` > `CitadelHudTopBarTeam#TeamFriendly` > `#PlayerContents` > `#PlayersContainer` > `CitadelHudTopBarPlayer`; the local player's entry has class `LocalPlayer` (`styles/citadel_hud_top_bar.css:473, 608`); hero art is `CitadelHeroBadge#HeroBadge` under `#HeroImageArea` (`citadel_hud_top_bar_player.xml:33-36`). Same walk the first probe used on `TeamEnemy`. In the recording the user's portrait is the rightmost of four on the left team, on an orange background.
- Shop header label `{s:hero_name}'s Recommended Mods` (`citadel_hud_hero_shop.xml`); top-bar label `.HeroName` `{s:hero_name}`.
- `CitadelHeroImage#HeroImage` in `citadel_hud_player_level.xml:29`.

## Output, console and limits

- `D:\SteamLibrary\steamapps\common\Deadlock\game\citadel\console.log` is written with no launch option (1.18 MB, 13,374 lines, longest line 661 characters, channel `[PanoramaScript]`). Whether `$.Msg` lines land in it is untested: the first probe never called `$.Msg`.
- Console: Settings > Options > enable console, key F7. `dump_panorama_events` and `dump_panorama_css_properties` are release commands. Convar `citadel_english_mod_names` exists (default false).
- Current launch options: `-no_prewarm_map -nojoy -nosteamcontroller -nohltv -particles -softparticlesdefaultoff -particle_disable_diffuse`.
- Dota typings (ModDota) list `$.CreatePanel(type, parent, id)`, `panel.BLoadLayout`, `BLoadLayoutAsync`, `BLoadLayoutSnippet`, `BCreateChildren`, `$.RegisterEventHandler(event, panel, fn)`, `SetPanelEvent`, `SetAttributeString`, `$.Localize`; none is proven in Deadlock. Whether `SetPanelEvent` replaces a native handler, and whether a hit-testable panel blocks clicks beneath it, were not found documented. The game's own card layout marks overlay pieces `hittest="false"` (`citadel_item_draft_option.xml:17, 34-38`).
- The mod repo's own writer has no size limit that breaks at 15 to 20 MB: block offsets and lengths are 32-bit (`scripts/resource.ts:23-24, 51-52`), script text is stored raw (`scripts/compile.ts:262-284`).
- Card state classes and times: `.DraftOption` transition 0.1 s; `hidden` (:216), `dismiss` (:222), `anticipation` (:228), `reveal` (:234, 0.4 s), `selected` (:243, 0.8 s) in `styles/citadel_item_draft_panel.css`.
- Ability points: `citadel_hud_ability_upgrade_pips.xml:8-17`, `#AbilityUpgradePips` > `#AbilityUnlock1..n` > `.abilityLevelPip`; bought = class `hasAbilityUpgrade`; others `canAffordUpgrade`, `canUnlock`, `isUnlocked`; cost label `{i:ability_point_cost}`.
- Localization lives as loose files under `game\citadel\resource\localization`, not in the vpk; a vpk-shipped token file is unproven.
- pak01's Panorama tree is fully extracted (445 layouts, 456 stylesheets, 6 scripts).
- Installed mods: none of `pak01` to `pak05` ships a script or layout; the only third-party script on the PC (rejuv timer, not enabled) reads label text only.

## App engine

- Entry `adviseDraft(input: BrawlInput, state: DraftState): DraftAdvice` at `src/brawl/engine.ts:620`; imports only `kit.ts`, `tierlist.ts` and types; no Node, DOM, fetch or Electron use. Items, heroes and enemies are numeric ids; `items.json` and `heroes.json` carry `class_name` (`upgrade_clip_size`, `hero_inferno`).
- Data: `items.json` 887 KB, `heroes.json` 250 KB, `abilities.json` 816 KB, `brawl-config.json` 3 KB, `analytics/brawl/<heroId>.json` 44 files, 24.5 MB in all, largest 567 KB. All inlined: about 26.5 MB; slimmed to the fields the engine reads (`item_stats`, `permutation_stats`, `enhanced_stats`, `vs`): an estimated 15 to 18 MB, not measured.
- esbuild is in the app repo's `node_modules/.bin`; the mod repo has only tsx, typescript 5.6 and @types/node.
- CLI `scripts/brawl-cli.ts` has `--json`. Recorded labels (50 sets in `scripts/video-truth/labels.json`) lack enemies, owned and enhanced, so equality vectors must be generated from the engine.
- Plate look: `--bg #101314`, `--teal #2ec4b6`, `--text #ece6da`, `--overlay-grey #8a9092`, `--overlay-dim 0.6`, `--overlay-veil rgba(0,0,0,0.35)`, radius 4 px (`src/index.css:1420-1440`); geometry `src/brawl/draw.ts:173-191`.

## GameBanana

- Game id 20948. Rule R-DL.824: "Mods that go against the spirit of competitiveness, may be withheld or even trashed at staff's discretion. Mods that can be considered unsportsmanlike are mods that give a deliberate unfair advantage that users without the mod cannot possibly acquire." Examples given: camp timers, unspent souls. R-DL.847: AI-assisted coding must be disclosed. R-DL.839: at least 2 in-game screenshots.
- HUD category id 31713. Live there: Builds+ (mods/736782), Charge Timer (745940), Ability Recast Timer (745080). Builds+ ships as a `.rar` holding `buildsplus_dir.vpk`.
- How the Mod Manager detects updates is not documented. No Valve statement on information mods was found.
