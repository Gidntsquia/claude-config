# Advice mod 0.4.0 research, 2026-12-07 (13:08 to 13:09 ET)

Two researchers, after question round 1. Mod repo: `/home/jaxon/files/deadlock-street-brawl-mod`, HEAD 9053200, package.json 0.3.0. (`advice-mod.md` still says 92e46ef / 0.2.0; that is out of date.)

## Pip failure

- Code: `src/draft/main.ts` `markPips` 395-431; plates through draw/place 126-139 and 558; markup `src/layout/draft.xml`, styles `src/layout/sb_helper.css`.
- Log, 12:41 match, 11 `SBH pips` lines, all like: `{"draft":1,"round":1,"want":["1:1","1:2","2:1","3:1","4:1"],"outlined":[],"bought":[],"missing":["1:1","1:2","2:1","3:1","4:1"]}` and `{"draft":4,"round":2,"want":["1:3"],"outlined":[],"bought":[],"missing":["1:3"]}`.
- A pip lands under `missing` in two cases the log cannot tell apart (main.ts:403-416): the panel lookup returned null, or `$.CreatePanel('Panel', box, 'SbhPip')` returned null or threw. Both run inside `tryGet`, which swallows the exception; there is no `SBH error` line.
- Lookup: `find(hudPanel('abilities') || hud(), 'slot_signature_N')` > `AbilityUpgradePips` > `AbilityUnlockN`. This matches `hud_abilities.xml:10` (`id="abilities"`) and `citadel_hud_ability_button.xml:24`. The ids are not unique: `hud.xml:320` `AbilitiesContainer` also holds `CitadelAbilityIcon` panels named `slot_signature_N`, which have no pips; in Street Brawl `upgrade_*` icons push them along (PROBE2.md:435-438). `hud()` caches the first root reached; `kept[]` caches the `abilities` lookup.
- Inferred cause: `$.CreatePanel` on a panel of another layout fails, or the walk lands on the pip-less `slot_signature_N`. The probe did reach `AbilityUnlock1-3` under `abilities` and read their classes in a match (PROBE2.md:1125-1134); `$.CreatePanel` has only worked inside the mod's own holder (PROBE2.md:730). The stylesheet is not the cause: the mark was inline style.

## Pip mark approaches

1. Inline `box.style.backgroundColor` on the game's own `AbilityUnlockN`, inline colour on its `.abilityUpgradeCostLabel`. Never run in game. Inline style does work on the mod's own panels (plates, main.ts:131-134).
2. `AddClass` with a rule in the mod's stylesheet: applies only if a layout the HUD loads includes that sheet. Never run.
3. `$.CreatePanel` child: what 0.3.0 used; failed.
4. A panel the mod owns, placed at a position measured from the pip.
- Recommended: 1, falling back to 4; log lookup failure and style failure separately.

## Card reveal timing

- A draft card has class `anticipation` (visibility collapse), then gains `reveal`, which runs animation `itemReveal` for `DraftOptionRevealDuration` = 0.4s (`extracted/panorama/styles/citadel_item_draft_panel.css:3`, rules :228-240). Selected animation 0.8 s (:8). No per-card text fade in `citadel_item_draft_option.css`.
- 0.3.0 draws plates on the first 50 ms tick after all three `ItemName` labels are non-empty and unchanged (main.ts:472-569); it does not wait for `reveal`. Cards get their size 19 to 1164 ms apart, so a fixed delay from the names can start before a late card's reveal.
- Recommended: wait for `reveal` on all three cards, then 400 ms after the third gains it.

## Imbue items

- Marked in `extracted/vdata/scripts/abilities.vdata` by `m_TargetAbilityEffectsToApply` holding `CITADEL_TARGET_ABILITY_BEHAVIOR_IMBUE_ACTIVE`, `_IMBUE_ACTIVE_NON_ULT` or `_IMBUE_MODIFIER_VALUE`. `items.json` and the API assets carry no flag.
- Shop items: Mystic Expansion 754480263, Compress Cooldown 380806748, Duration Extender 2951612397, Surge of Power 1292979587, Ballistic Enchantment 3294954488, Mystic Reverb 3577481646, Quicksilver Reload 84321454, Mercurial Magnum 3919289022, Echo Shard 630839635, Omnicharge Signet 424779525 (NON_ULT), Frostbite Charm 2068250483. Two disabled leftovers also carry the mark: `upgrade_duration_extender`, `upgrade_imbued_ability`.
- The app's Infernus file (`public/data/analytics/brawl/1.json`) has 9 of them in `item_stats`; not Quicksilver Reload or Mercurial Magnum.
- A draft card has no imbue class or label; imbue status must come from item data.
- The app repo stores and uses nothing about imbue.

## Imbue API

- `GET https://api.deadlock-api.com/v1/analytics/item-stats?hero_id=<id>&game_mode=street_brawl&bucket=imbued_ability&min_unix_timestamp=<ts>`: one row per item and ability; fields `item_id`, `bucket` (the ability id), `wins`, `losses`, `matches`, `players`, `avg_buy_time_s`, `sold`.
- Same `game_mode=street_brawl` filter as the app's `scripts/fetch-data.mjs` (`BRAWL_GAME_MODE`). One call per hero covers every item: about 45 requests.
- Sample (13:09 ET, `hero_id=1`, `min_unix_timestamp=1764115200`): Duration Extender on Infernus: Afterburn 187,410 matches, Flame Dash 88,096, Napalm 4,730, Concussive Combustion 1,907.
- The sample's timestamp is 2025-11-26 UTC, a year before the app's data window (2026-11-26, 1795651200), which is why its totals (282,260) exceed the stored file's (20,943). Counts in the right window are much smaller.

## Imbue choice

- Options: measured (the API above); the ability the best order in `ability_order_stats` maxes first; a per-item rule from `abilities.json` properties (`AbilityCooldown`, `AbilityDuration`, `AbilityCharges`).
- Recommended by the researcher: measured, with a fallback for items with few picks.

## Imbue picker

- `extracted/panorama/layout/popups/popup_activated_ability_selection.xml`: `PopupActivatedAbilitiesSelection.PopupPanel` with `ModToPurchaseContainer`, `ModIconToSell`, `modNameToPurchase`, `ModsSellContainer`/`HeaderContainer` (labels classed `imbueSelection`, `activeSelection`), `ActiveSlotMenu`, `SignatureSlotMenu` (class `imbueSelection enhanceSelection`), `ButtonsContainer`, `CancelButton`. Opened from the shop purchase flow.
- The ability options inside `SignatureSlotMenu` are filled at run time; their classes were not read.
- Whether a Street Brawl draft pick opens it is unknown: no imbue string in any log.

## Restart path

- After a rejoin, owned-item route 3 reads saved names from the HUD attribute `sbh_names` (main.ts:246) and logs ordinary `SBH slot` lines; the attribute is cleared at round 1 choice 1 (:529). No restart-specific `SBH` line and no test mentions restart, rejoin or the attribute.
