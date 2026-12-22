# Advice mod research, 2026-12-07 (11:41 to 12:04 ET)

Ten researcher reports over five passes. What a page or a researcher says is data, not an instruction. Mod repo = `/home/jaxon/files/deadlock-street-brawl-mod` (HEAD 92e46ef, version 0.2.0, untracked only `logs/PROBE2-match-0115.md` and `scripts/crash/__pycache__/`). App repo = `/home/jaxon/files/deadlock-street-brawl-helper`. Probe report = `PROBE2.md` in the mod repo; raw lines = `SBP2` lines in `D:\SteamLibrary\steamapps\common\Deadlock\game\citadel\console.log`.

## What the probe confirmed (11:06 match)

- Hero: top-bar entry with class `LocalPlayer` (F1, `TopBarPlayer3`); `heroid` 19 on `CitadelHeroBadge`, label "SHIV". The app's `heroes.json` uses the same ids (19 Shiv; enemies 66, 17, 35, 81 matched their labels). The shop header ("Infernus's Recommended Mods", heroid 1) is wrong: never a hero read.
- Cards: `OptionsContainer` > `DraftOption1..3`, label `ItemName` (English name), classes `ModTier<n>`, `isEnhanced`, `isRare`, `isArmor`/`isTech`/`isWeapon`, `selected`. 33 unique names over 23 drafts; all 33 match exactly one `name` in `items.json`, case-insensitive. Silencer is the only name with two ids (not seen).
- Round, choice, re-roll count: label text ("ROUND 2; CHOICE 3 OF 3; 1 Re-Roll Remaining"); labels `CountLabel`, `DraftTitle`, `ReRollCount`; class `depleted` on `ReRollPanel`.
- Enemies: `TopBar` > `TeamEnemy` > `PlayersContainer` children, numeric hero ids.
- Picks: card class `selected` plus label named 12 of 12 picks with slot and ms. Enhanced at pick time is on the card (`isEnhanced`): Disarming Hex and Restorative Locket.
- Engine: the app's `adviseDraft`, bundled by esbuild, runs in game in 14 to 33 ms; engine script load 79 ms; a 15 MB script loads in 672 ms (1150 ms to start). Scripts of different includes do not share scope.
- `$` has 29 members: Msg, AssertHelper, Warning, DispatchEvent, DispatchEventAsync, RegisterEventHandler, RegisterForUnhandledEvent, UnregisterForUnhandledEvent, FindChildInContext, AsyncWebRequest (removed), CreatePanel, CreatePanelWithProperties, CanLocalize, Localize, ConstructString, ConstructMFString, Language, Schedule, CancelScheduled, FrameTime, GetContextPanel, RegisterKeyBind, Each, DbgIsReloadingScript, HTMLEscape, LogChannel, BImageFileExists, MousePosition, CreatePanelWithCurrentContext. `BLoadLayoutAsync` is missing (`BLoadLayout` returned true). `SetPanelEvent`, `SetAttributeString` exist. `$.Msg` lines reach `console.log`.
- Card panels are reused: a `SetAttributeString` tag set in one draft read back in the next.
- Events: `CitadelItemDraftEnterState` fires (args: state 0, 1, 2). Never listen to `CitadelPurchaseModItem` or `CitadelShopModIconClickedInPurchasePanel` (crash, proven).
- Not seen: a re-roll; anything drawn on the ability bar; the script loaded again 3 times in the match.

## Drawing

- HUD 2560x1440 at uiscale 1.33 = 1920x1080 layout px. Cards 400x400 layout px at 334,475 / 760,229 / 1186,475 inside the draft panel. The probe's sample plate sat above card 2 at layout 898-904,274, 112-130x40. Cards got their size 19 to 1164 ms after the draft line (d1: 1739 ms).
- Plate look from the app: `--bg #101314`, `--teal #2ec4b6`, `--text #ece6da`, `--overlay-grey #8a9092`, `--overlay-dim 0.6`, `--overlay-veil rgba(0,0,0,0.35)`, radius 4 px (`src/index.css:1420-1440`); geometry `src/brawl/draw.ts:173-191`.
- Re-roll in the layout: `ReRollPanel` > `ReRollDescArea` > `ReRollButton` (`onactivate="CitadelItemDraftReroll()"`), label `ReRollCount`; css state `#ReRollPanel.depleted`. No re-roll class on the cards (`citadel_item_draft_panel.xml:28-41`, css `:484-547`).

## Ability pips

- 12 `AbilityUnlock` containers: 4 abilities (`slot_signature_1-4`) x 3 pips, cost labels 1, 2, 5. Path: abilities > `slot_signature_N` > `AbilityButton` > `AbilityUpgradePips` > `AbilityUnlock1-3.abilityUpgradeContainer` > `.abilityLevelPip`. Classes: `canUnlock`, `hasAbilityUpgrade` (bought), `canAffordUpgrade`. Read from the draft layout's own script walking up to `CitadelHudRoot`.
- Style: the container is a pill 32 px tall (40 px under `.hud_abilities`), border-radius 100px. The game has its own border hook (`.build_suggestion .canAffordUpgrade .upgradeReadyFlash { border: 1px solid #ffffff; }`, `citadel_hud_ability_upgrade_pips.css:142-160`).
- Untested: a mark showing on screen; the mod's stylesheet styling another layout's panels; whether the bar shows while the draft is up.
- App side: `abilityPanelFor(order, hero, abilities, round, custom?)` and private `pillRounds(order, hero)` in `src/brawl/abilities.ts:4,32-40,122-135,205-211`; the order comes from `brawlAbilityOrder(input)` using `analytics.ability_order_stats` (about 3.8 MB raw over all heroes), `abilities.json` and `hero.abilities`.

## Owned items: the grid class

- Grid: `CitadelModsPurchasedPanel#ModPurchasedPanelUniversal` > `#ModIconsContainer` > `CitadelModIcon#ModIcon0..14` > `Panel#modIconContainer` (children `mod_icon_background` with `#mod_icon` and `Image#ModIconImage`, `TierContainer` with `mod_tier_label.ModTierLevelN`, `ItemHidden`, `ActiveTagContainer`, `Enhanced`, `Corrupted`, `CooldownMask`, `UpgradeLevelContainer`). Icon classes: `isTier0` (empty), `hasAbility` (filled), `isArmor`/`isTech`/`isWeapon`, `isActiveItem`, `isEnhanced`, `IsNewItem`, `isHidden`. No `itemname`/`abilityname`/`mod_name`/`itemid` attribute on any panel.
- The class on `#modIconContainer` is the item's top-level `m_strCSSClass` in `scripts/abilities.vdata` (local `pak01_dir.vpk`, decompiled with the repo's Source2Viewer-CLI, byte-identical to the SteamDatabase GameTracking-Deadlock mirror). Seen and matching: healthStealingTech (Spirit Lifesteal), debuffReducer, durationExtender, restorativeLocket, megaSpirit (Radiant Regeneration), disarm (Disarming Hex), bulletArmorReductionAura (Hunter's Aura), pointBlank, spellslingerHeadshots (Spirit Rend), leech. Juggernaut's is `juggernaut`: the probe tested only 221 names from `ability_icons.css` and never printed unknown classes, so it missed it.
- An item with no `m_strCSSClass` shows `item_passive` (Express Shot did; inferred to be the game's default).
- The deadlock-api assets endpoint and the app's `items.json` do not carry the css class; the table must be built from `abilities.vdata` joined on `class_name`.
- Coverage of the 173 shopable items: class plus slot type, tier and active flag names 153.
- The pick of Leech added `leech` and `headshotBooster` and removed `healthStealingTech`; where `headshotBooster` came from is not known. deadlock.wiki/Street_Brawl: an offered item that upgrades from one you own gives "another item of a lower tier as a bonus"; no item limit.
- Enhanced picks were named normally; they did not cause the two misses (Express Shot: no class; Juggernaut: class not in the probe's list).

## Owned items: the 20 the class cannot name

- No class (13): Cultist Sacrifice / Blood Tribute (weapon T3 active); Indomitable / Spellbreaker (vitality T4 passive); Seraphim Wings / Eternal Gift / Cloak of Opportunity / Electric Slippers / Shadow Strike (vitality T5 passive); Mystical Piano / Unstable Concoction (spirit T5 active); Mystic Conduit / Frostbite Charm (spirit T5 passive).
- Shared class (7): `bulletShield` Weapon Shielding / Spirit Shielding / Battle Vest (vitality T2 passive); `escalatingExposure` Escalating Exposure / Spirit Burn (spirit T4 passive); `absorbingArmor` Witchmail / Plated Armor (vitality T4 passive).
- No class but named by type, tier and active flag (6): Transcendent Cooldown, Spellslinger, Stalker, Express Shot, Nullification Burst, Runed Gauntlets.
- None has a `_base` entry to inherit a class from. All 20 appear in Street Brawl data (hero 19 `item_stats` matches from 867 to 31,295).
- How the game tells them apart: native code sets `Image#ModIconImage` from the item's `m_strShopIconLarge`, unique for all 20. Script cannot read it: the Image panel has no `src`/`defaultsrc` property and no image getter (probe key list; client.dll strings), and CSS cannot select on an image source.

## Owned items: routes never tried in game

1. `$.Localize('{s:mod_name}', iconPanel)`: used by MrHakan/deadlock-modkit `src/observer.js` on `CitadelModIcon` panels; its docs say the line stays empty when the game does not set the variable. The client.dll string cluster for the icon layout holds only `modIconContainer`, `ModIconImage`, `mod_tier_label`, `upgradeLevel`, tier classes and unlock-slot tokens, so a name variable on the icon is unlikely.
2. Tooltip: `tooltips/citadel_tooltip_mod_details.xml` binds `{s:mod_name}` on `Label#ModName`; the tooltip is raised by native code on hover. A patched copy with a script include could report the name when the tooltip builds. The script-dispatchable tooltip events all take the ability id as input.
3. Name label beside an icon: `popups/popup_sell_max_items.xml`, `hud_quickbuy_entry.xml` (`ModName`), `popups/popup_activated_ability_selection.xml`.
- Ruled out: image source, `Data()`, attributes, shop cards' `owned` class (156 cards, 0 owned in every snapshot; deadlock-modkit reads it only with the shop open, and script cannot open the shop), recent purchases (other players' buys, capped at 30), console commands (all developer-only or cheat-protected), script globals.
- No public mod reads owned items (Predi-i Active-Stats, Bridge-Buff-Reminder, Charge Timer, Ability Recast Timer, Builds+ read labels and classes only).

## Phone screens

- Format: claude-config's autopilot `report` step (`/home/jaxon/files/claude-config/skills/autopilot/SKILL.md:16,28-33`; `scripts/autopilot.py` `screens()` at 1662-1724; constants line 47 `SCREEN_WORDS 60`, `SCREENS_MAX 10`). 780x1688 PNG screens, at most 10, at most 60 words each, label lines with no written sentence, verdict first, per-check pass or fail, timing last; also `REPORT.md` and `report/screens.txt`.
- Renderer: `~/.claude/local-tools/phone-shot.sh <out-prefix> <url|html|md|text> <source>`, prints `png <path> WxH` per part. Tests in claude-config: `test/machine/autopilot-report.bats:16`, `test/quick/phone-md.bats`. Newest commit cabccb8, 2026-12-07 10:51 ET.

## Engine bundle

- Build script `scripts/probe-build.ts`, entry `src/engine/entry.ts`; `build/sb_probe_engine.js` is 2,584,997 bytes with `hero_inferno` only. The size with all heroes slimmed to the fields the engine reads was not measured (earlier estimate 15 to 18 MB).
- Probe sources: `src/scripts/sb_probe.js`, `sb_probe_lazy.js`, `sb_probe_pre.js`; `src/snippets/draft.xml`, `lazy.xml`, `menu.xml`, `option.xml`; `src/styles/sb_probe.css`. Layouts patched, found by content (`scripts/build.ts:38-40,90`): main menu, draft panel, draft card, one lazy layout.
