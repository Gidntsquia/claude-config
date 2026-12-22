# Code findings (researched 2026-12-08, 4:39 to 4:46 PM ET)

## Bonus item

- Scoring is `bonusAdjust`, `src/draft/core.ts:133-178`: the bonus row is added at :166-172, the used-up item subtracted at :174. The bonus is valued as the average of every free item of the used-up item's tier (:149-154, :168); the used-up item usually scores above that average, so the net is near zero or below. With an empty pool the :167 branch is skipped and only the subtraction applies.
- Game layout, `extracted/panorama/layout/citadel_item_draft_option.xml:34-40`: `#BonusItem1` and `#BonusItem2` are `<Image class="BonusItem" hittest="false">` with one child `<Panel class="IconEnhanced">`, plus `<Label id="BonusIndicator">`. No itemname, abilityname, src, dialog variable or tooltip in the layout; the picture is set by the game's code as the Image source.
- The mod reads the bonus in `bonusOf` (`src/draft/main.ts:375`) and `bonusRead` (:414): classes, content size and `$.Localize('{s:bonus_mod_name_${n}}', card)`. All 38 logged hasBonus1 cards read `BonusItem1=none` (`logs/console-2026-12-07-0052.log:7447`); classes seen: `BonusItem.isActiveItem`.
- Ruled out by the logs: classes, `{s:bonus_mod_name_N}`, itemname/abilityname/mod_name/itemid.
- Never tried on BonusItemN: the Image source (`GetImage()`, `src`, `defaultsrc`, `style.backgroundImage`). The attribute and source probe for owned icons is at `main.ts:1352-1375` (`iconTree` at :1142).
- Owned items are named by routes class, localize, pick, tooltip (`core.ts:276-298`, slot log `main.ts:1332`).

## Ability points

- The advised point is `pillsFor` (`core.ts:351`) on `data.stats[hero].pills`, called at `main.ts:906`; the 12 round numbers come from `pillRoundsOf` (`scripts/slim.ts:121`) using the app's `brawlAbilityOrder` and `standard_level_up_upgrades` (`data.ts:18`, :37).
- The script never reads the player's ability levels or spent points. It reads pips only to remove its own mark once bought: `hasAbilityUpgrade` in `pipBought`, `main.ts:690-694`.
- Readable: `slot_signature_1-4` > `AbilityUpgradePips`, `abilityUpgradeCostLabel`, `upgradeReadyFlash`, classes `can_upgrade`, `upgradeAvailable`, `canLevelUp` (logged at `main.ts:853-859`).
- Picks: each item pick is logged as `SBH pick` (draft, name, slot, enhanced) and collected in `scripts/report.ts:117`/:194. Nothing records which ability points were bought; only `pips removed why: bought` at `main.ts:1040` for pips the mod marked.

## Item scores and Ricochet

- `baseScores` and `scoreOffer`, `vendor/app/src/brawl/engine.ts:131-262`, :368-400. Sum of: popularity sqrt(matches / most-picked item of the tier) weight 1.0; win-rate lift x pop, shrunk toward the hero mean by K = max(200, 5% of that count) (:44, :121, :209-210); kit fit 0.3; tier 1.0 x (tier-1); enemy counter 0.5; synergy 0.5; upgrade 0.15; enhanced 0.6; duplicate -1. Weights at :24-38 (`BRAWL_WEIGHTS`).
- Ricochet on Infernus (tier 4): 42,332 matches, 51.0% wins against a hero mean of 51.1%; popularity part 0.986, win part -0.007; 4th of 44 tier-4 items on those two parts.
- Shipped data: `build/slim.json`, 5,175,256 bytes, version 0.4.0.

## Lag

- One loop: `tick` reschedules with `$.Schedule(busy ? 0.05 : 0.1)` at `main.ts:1485` (constants :38-39), started at load (:1511), running the whole match about 10 times a second. Each tick calls `roundText`, `watchPips` (:1022), `localHero`, `cardPanels`, reads 3 `ItemName` panels and `ctx.visible` (:1163-1199). Average 0.9-1.8 ms, 4-13 ticks a round over 8 ms.
- `pipSlots` walks up to 60,000 HUD panels (0.2-0.9 s; perf log `maxMs 900`), on each new draft and on retries 1, 3 and 8 s later (`main.ts:906-1012`, :703-730).
- `build/sb_helper_draft.js` is 6,418,606 bytes with the data embedded, parsed once at load (loadMs 7-10); `inputFor` caches the last hero (`data.ts:60-92`).
- `menu.xml` holds only a Label.

## Look

- `src/layout/sb_helper.css:10-161`: teal #2ec4b6 borders (radius 50% rings), #00000059 veil, #101314 plate with 1 px #8a9092 border, labels 18-24 px bold, gold #f2b84b, `SbhTake` filled teal. No font-family, transition or animation; panels pop in when `SbhOn` is added, 24-78 ms after the cards land.
- Game timing, `extracted/panorama/styles/citadel_item_draft_option.css:3-8`: DraftOptionRevealDuration 0.4s, InitialDelay 0.2s, TimeBetweenOptionsAppearing 0.4s; Rare/Legendary anticipation 0.2s/0.3s. So the three cards finish at about 0.6, 1.0 and 1.4 s. Keyframes `itemReveal` (:228-239), `itemSelect`, `wheelReveal`, `outerAmbientLoop`.
- Game styles: `citadel_shop_mod_view.css` fonts `oracle` and `block`, `.ModTier1-5 #TierLabels .tier_N`, `.reveal #EnhancedIndicator` with `enhancedTagAppear`, `TagGroove1`; `citadel_item_draft_panel.css` `.ModTierN.isWeapon/isArmor #CardBacker`, font `sansMono`; `citadel_shop_mods_list.css` `courageAnimateIn`/`spiritAnimateIn` 0.3 s ease-in.
