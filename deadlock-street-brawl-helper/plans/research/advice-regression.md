# Why the advice got worse in 0.6.0 (researched 2026-12-05, about 17:40 ET)

Method: `git archive` exports of v0.5.0, v0.5.1 and main in the scratchpad, the engine CLI (`scripts/brawl-cli.ts`) run in each, plus two swapped runs (main code on v0.5.1 data; v0.5.1 code on main data).

## Cause

- Enhanced cards skipped: about 100 % rule P1 (commit 13f53ab, 2026-11-03). The Enhanced row is multiplied by the item's raw pick share. Infernus, set `[X+, Superior Duration, Spirit Rend]`: Disarming Hex+ 3.10 (Enhanced +0.63) in v0.5.1, 2.35 (+0.05) on main; Rescue Beam+ 2.96 (+0.62) then 2.23 (+0.03). Dynamo `[Rescue Beam+, Greater Expansion, Rapid Recharge]`: v0.5.1 advised Rescue Beam+, main advises Rapid Recharge.
- Over 42 heroes, tiers 1 to 4, each tier's 25 top enhanced items against that tier's top two plain items: the enhanced card won 3324 of 3672 tests (91 %) in v0.5.1 and 1358 (37 %) on main. 1750 flips come from the code alone, 348 from the data alone.
- Rule P2 (kit weight 0.30 to 0.15, same commit) halved the hero-fit term: Boundless Spirit's lead over Ricochet on Infernus went from 0.14 to 0.06.
- Data swap (commit ecfd543, 4-day window from 2026-10-30): Spiritual Overflow's winLift fell 0.17 to 0.05, so enhanced Ricochet (4.27) now beats plain Spiritual Overflow (4.17).
- Rule P3 (active 0.10 to 0): no measured effect on these items. `enhancedFactor` predates v0.5.0 and is not a cause.

## Scores

Infernus tier 4, v0.5.0 / v0.5.1 / main: Spiritual Overflow 4.43 / 4.43 / 4.17; Escalating Exposure 4.40 / 4.41 / 4.47; Boundless Spirit 4.29 / 4.31 / 4.21; Ricochet 4.15 / 4.17 / 4.15. Plain Ricochet is below Boundless Spirit and Escalating Exposure in every version.
Infernus tier 3, v0.5.1 / main: Superior Duration 3.52 / 3.44; Rapid Recharge 3.06 / 2.99 (6th or 7th in the tier in every version); Superior Cooldown 2.89 / 2.79.
Raw Infernus rows on main (30461 matches): Ricochet 7153 picks, 51.0 % win; Boundless Spirit 6912, 51.1 %; Escalating Exposure 6968, 54.9 %; Rapid Recharge 11158, 50.8 %. Samples are not small.

## Enhanced formula today

`src/brawl/engine.ts` (`enhancedPart`, `enhancedKit`, lines 24-91): bonus = enhFactor x pop x (tier 1: 0.9 + 0.6 x carry; else 0.6 + 0.15 x carry) + 0.15 x kit x 0.25 x enhFactor. `enhancedFactor` in `src/brawl/kit.ts:114-150`: 0.5 floor for items with no priced boosted stat, 0.2 for weapon-only items on Infernus. `ENHANCED_STAT_MULT` 1.25 is marked UNVERIFIED in the code.

## Re-roll with no token

`adviseDraft` never receives the remaining count; it reads `config.item_draft_rerolls_per_round` (`[1,1,1,1,1]`, `engine.ts:564-568`). The page hides the call only when its own count is 0 (`BrawlView.tsx:434`); that count is `rerollUsed ? 0 : (rerollsLeft ?? config[round-1] ?? 1)` (`BrawlView.tsx:391`). Paths to a call with no token: caption unread defaults to 1 (`BrawlView.tsx:1360`); the worker's fallback `rr.value ?? ... 1` (`worker.ts:1269`); reader down uses `rerollGlyphIsOne` only (`ocr.ts:217`); `rerollsLeft` reset to null at `BrawlView.tsx:575`.

## Sessions and picks

`electron/sessionStore.ts:28-47`: each draft folder holds `draft.json` (round, choice, items, hero, shown plates, takeId, reroll, adviceMs, `pickSource` read|assumed|grid) plus crops. The picked item is not stored. Debug is on only in dev, `-rc` versions and `BRAWL_DEVTOOLS` builds (`debugMode.ts:5`).

## What is on the PC

Uninstall registry: one entry, "Deadlock Street Brawl Helper 0.6.0", empty InstallLocation. Desktop and Start-menu shortcuts point to `C:\Users\Jaxon\perf-tmp\inst060\Deadlock Street Brawl Helper.exe` (345 MB). `Downloads\Deadlock.Street.Brawl.Helper.0.5.0.exe` (106 MB). `AppData\Local\deadlock-street-brawl-helper-updater` (104 MB). `C:\Users\Jaxon\brawl-read-report` (15 MB). `C:\Users\Jaxon\brawl-helper-win` (1.7 GB, used by the win:* scripts). `Desktop\things to add to deadlock street brawl advisor.txt` is the user's note.

## Pull request #2

"Pool round-end ability advice and support ultrawide displays" by AngryPavel, branch `codex/fix-ability-targets-and-ultrawide`, opened 2026-11-04, MERGEABLE, no checks listed, 15 files (abilities.ts, new hudLayout.ts, recognise.ts, worker.ts, AbilityOrderEditor.tsx, AbilityPanel.tsx, BrawlView.tsx, e2e-main.cjs, AGENTS.md, tests). Ability-order evidence is grouped by the four round-end ability levels; the panel shows a full round-end target; frames more than 5 % wider than 16:9 get a centred HUD scaled by height. Item scoring and data are untouched.
