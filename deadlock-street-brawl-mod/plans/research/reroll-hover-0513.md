# Re-roll hover, 0.5.13

Answers: How is the re-roll call made, which numbers does it compute and in what unit, can the re-roll plate be hovered, ways to show expected re-roll value against the current best card.

Researcher run 2026-12-12 11:31 AM ET, tier repo, one open question. Paths are under `src/draft/` unless given.

## How the re-roll call is made

- `callFor` (core.ts:1535-1574) calls `freshDraw` (core.ts:400-424), which calls `rerollOdds` (draw.ts:297-339).
- Rule: `reroll = chance > REROLL_CHANCE && gain > hold` (core.ts:1565), `REROLL_CHANCE = 0.5` (core.ts:426). It runs only when no card is unread, `r.rerolls > 0` and every plate is scored (core.ts:1549).
- Rules 10 to 12 keep this call unchanged: `rankCall` copies `c058.reroll` (core.ts:925, 938, 943); `explained` (core.ts:1154-1178) does not touch it.
- Numbers on the way:
  - `poolBest` (core.ts:1370, 1528): the set's best card on the 0.5.8 re-roll scale (base + move + enhanced bonus + fifth-active penalty; no synergy, counter or upgrade part; `drawValue` core.ts:383-395). Includes the bonus.
  - `odds.chance` (draw.ts:283): share of re-rolls whose best card is above `poolBest`.
  - `odds.expected` (draw.ts:286): expected best card after one re-roll.
  - `gain = odds.expected - poolBest` (core.ts:1562).
  - `hold` (draw.ts:321-337): expected gain from keeping the token for the round's later sets; 0 on set 3.
- Unit: all are 0.5.8 points, not the fitted utility of `plate.score` and not the hover's model-score cents. `Call.gain`, `hold`, `chance` are rounded to 2 decimals (core.ts:1590-1599). main.ts reads only `call.reroll` (main.ts:808, 1881).

## Expected best after a re-roll

- Already computed exactly in 0.5.8 points: `exactDeal` (draw.ts:153-179) enumerates every deal; each slot keeps its tier and enhanced state and the 3 replaced cards are left out.
- Only `chance`, `gain`, `hold` reach `Call`; `expected` and `poolBest` are not stored. Adding them as `Call` fields is free.
- In model-score units it is new work: whole re-rolled sets must go through `cardsOf10` + `scoreSet`, because inputs 48 and 49 depend on the set. No exact enumeration exists with the fitted model; the pattern would be a seeded Monte Carlo like the hold value (`HOLD_DEALS = 600`, draw.ts:280).
- Cost: `callFor` runs once per draft. Logged `engineMs` over `logs/console-*.log`: median 37 ms, 95th percentile 492 ms, max 924 ms (n=1027). A 600-deal fitted Monte Carlo needs its time measured first.

## Panels and how hover works

- `RE-ROLL THIS SET` plate: `SbhRerollSlot` > `SbhRerollPlate` > Label (src/layout/draft.xml:36-40). Slot has `hittest="false" hittestchildren="false"`, plate `hittest="false"`: not hoverable today.
- Gold frame: `SbhRerollGlow` (draft.xml:8, `hittest="false"`; `.SbhGlow.SbhReroll` in src/layout/sb_helper.css:146-153).
- Both are placed from the game's `ReRollButton` box in `layout()` (main.ts:801-810), shown only when `call.reroll` is true and all 3 cards are revealed. `REROLL_H = 48` (main.ts:72).
- Card hover box: the mod's own `SbhTip` panel with 15 Labels `SbhTipRow0..14` (draft.xml:78-93). Raised by `SetPanelEvent('onmouseover'/'onmouseout')` on each plate (main.ts:943-947) and by a per-tick `pollHover` (main.ts:898-919; `BHasHoverStyle()` then cursor against the plate's box). Both feed `showTip(slot, via)` (main.ts:869-888). Saved logs: `SBH hover` 79 times via "event", 44 via "cursor".
- `showTip` and `layout` are written per card slot 1 to 3 and place the tip over a card. A re-roll hover needs its own slot key, `hittest="true"` on the re-roll plate and a position near the button.
- Hovering the game's own `ReRollButton` was never probed; the mod adds no listener to game panels (main.ts:2).
- With a token left and no re-roll called, nothing is drawn at the button (main.ts:808-810).

## What the card box says about re-rolls

- `Better card on a re-roll: n%` is built at core.ts:1566-1568 and put first in every plate's `notes`, on all three cards whenever odds were computed (a token left, no unread card, all plates scored), called or not. `tipLines` (core.ts:705-709) leads with it via `LEAD_NOTE` (core.ts:700). Gain and hold are shown nowhere.

## Log fields

- `SBH draft`: `gain`, `hold`, `chance` (0.5.8 points, 2 decimals; `draftLog` core.ts:1854-1884, main.ts:1869), `call`, `rows`.
- `SBH reroll`: `{draft, plate}` (main.ts:1881).
- `SBH hover`: `{draft, slot, name, rows, via, cursor, tip}` (main.ts:886).
- No field for `expected` or `poolBest`.

## Room and line limit

- `VPK_CAP = 7_557_186` (scripts/train/yardstick.ts:22); `build/pak06_dir.vpk` 7,537,220 bytes; 19,966 free.
- 15 lines: the 15 `SbhTipRow` Labels (`ui.tipRows` main.ts:704), cut at main.ts:874, height at main.ts:798; tests v0511.test.ts:211 and v0512.test.ts:308.

## Ways to show expected re-roll value against the current best

- (a) Three numbers in 0.5.8 points: current best, expected best after a re-roll, gain, plus the hold value. All computed already. The unit differs from the plates' model score, and 0.5.8 points are shown nowhere else.
- (b) Chance of a better card, expected gain, hold value: the numbers the rule itself uses. Same data as (a).
- (c) Worse, same, better shares: only "better" is summed; a "worse" share is a second accumulator in `exactDeal`.
- (d) Everything in model-score cents: new Monte Carlo of whole sets; and the call would still be made in 0.5.8 points, so the box could show a negative model gain on a re-roll call unless the rule moves to the model too (a rules change the yardstick must judge).
- Researcher's pick: (b), unit labelled plainly, because it shows the numbers the call used and needs no new scoring.

## Practices that apply

- Never mix 0.5.8 points and model score under one label (0.5.11 dropped the `With <item> x.xx` notes for that, core.ts:1151).
- `formatSigned`, U+2212 minus, 2 decimals.
- Shown rows add up: current best + gain = expected.
- Add `expected` and `best` to `SBH draft`; keep `gain`, `hold`, `chance`; give `SBH hover` a distinct slot value.
- Keep `take`, `reroll`, `tie` identical (`sameCall` in yardstick.ts; `npm run report` replays logs).
- `hittest="true"` on `SbhRerollPlate` with `SetPanelEvent` plus `pollHover`, as on the cards; do not hook the game's `ReRollButton`.
- No `!`, em dashes, arrows or middle dots.
