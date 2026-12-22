# Design audit at 0.5.15: names, layout, complexity

Answers: Which file names in this repo do not say what the file holds, what the import graph is, the 10 worst-designed spots, the proposed old-path to new-path table, what can be deleted, what a rename breaks that no check catches, what the code judge never saw.

Researched 2026-12-15, about 2:27 PM ET, at 828fb96. The analysis output is at `/tmp/claude-1000/s/856034938810/scratchpad/code-audit/an.txt` (may be cleared).

## Poorly named files

16,258 lines under `src/` and `scripts/`. Names that do not say what the file holds:

| File | Lines | What it holds |
| --- | --- | --- |
| `src/draft/step.ts` | 317 | follows the card set on screen, makes and logs the call, schedules pips (the draft-screen watcher) |
| `src/draft/draw.ts` | 275 | simulates the game's card deal (`redraws`, `rerollOdds`, seeded RNG); reads as "drawing" |
| `src/draft/display.ts` | 140 | plate and tooltip text, re-roll lines, log objects, plus plate geometry and `missingPanels` |
| `src/draft/panel.ts` | 139 | 24 exports: Panorama wrappers, logging, cursor, HUD attributes, positions |
| `src/draft/shipped.ts` | 27 | loads the bundled `@slim` data, name lookups |
| `src/draft/slim.d.ts` | 4 | declares the `@slim` module ("slim" is a build-script word) |
| `src/draft/data.ts` | 85 | packed-data types plus the unpacking of per-hero stats into engine input |
| `src/draft/model.ts` | 151 | an int8 GRU that predicts the next pick or ability token |
| `src/draft/reroll.ts` | 47 | `drawCtx`, `freshDraw`, `REROLL_CHANCE`; overlaps call.ts and draw.ts |
| `src/draft/tiers.ts` | 90 | hero letter grades and the hover box rows |
| `src/draft/bonus.ts`, `bonus-ask.ts` | 89, 108 | values a card's bonus items; reads tooltips for bonus names (panel code) |
| `src/draft/pips.ts`, `pip-find.ts`, `pip-marks.ts` | 83, 111, 241 | ability-point plan (pure); walks the HUD for pip panels; marks them. Code says both "pip" and "pill" |
| `src/draft/slots.ts` | 79 | names owned slots, plus round, choice and re-roll text parsers |
| `src/draft/__tests__/core.test.ts`, `madeup.ts` | 261, 43 | mixed tests of seven modules; a fixtures builder |
| `scripts/lib.ts` | 71 | root, version, game paths, ET stamp, sha256, addon-folder state |
| `scripts/slim.ts` | 250 | builds the packed data the mod bundles |
| `scripts/draw-rules.ts` | 119 | reads the game's deal rules from vdata |
| `scripts/kv3text.ts` | 130 | parses text KeyValues (vdata), not KV3 |
| `scripts/old-rules.ts` | 270 | replays scoring rules 5 to 13 |
| `scripts/lbfgs.ts` | 127 | the optimiser, used only by `train/fit*.ts` |
| `scripts/train/fetch.ts`, `train.py`, `train-qual.py` | 89, 223, 43 | the GRU's data pull and training |
| `scripts/train/trees.py` | 106 | LightGBM fit |
| `scripts/train/qualifying.ts`, `qual-meta.ts` | 348, 137 | builds the fitted tables; qualifying players' metadata |
| `scripts/train/yardstick-quick.ts`, `yardstick.ts` | 92, 147 | `npm run yardstick`; `yardstick:full` (names swapped against the npm scripts) |

Prefix families standing in for folders: seven `report-*` (1,396 lines), `kv3*`, `drafts-*`, `yardstick-*`.

## Import graph

- `src/draft`: `step.ts` imports 15 modules, the most. One cycle, `fitted.ts` and `types.ts`, type-only. Most imported: `types.ts` 37, `fitted.ts` 20, `items.ts` 18.
- Pure and game modules are cleanly separate: no pure module (types, fitted, model, draw, imbue, items, scoring, bonus, reroll, rule, tiers, display, call, pips, data, slots) imports a game module (panel, hud, state, shipped, plates, pip-find, pip-marks, bonus-ask, step, main).
- The pure side is shaped for the old-rules replay: `rule.ts` exports 17 internals, `call.ts` 5, `tiers.ts` 5, `reroll.ts` 2, each used only by `scripts/old-rules.ts`.
- `scripts`: no cycles. `lib.ts` has 32 importers, `slim.ts` 19, `old-rules.ts` 12. Golden and the yardstick reach the shipped call through `report-engine.ts` and `old-rules.ts`.

## Complexity

- Longest functions: `train/qualifying.ts` `main` 81, `kv3-read.ts` `readHeader` 64, `train/drafts-sets.ts` `pairPawns` 61, `src/draft/bonus.ts` `bonusAdjust` 59. In `src`: `rerollOdds` 44, `advise` 42, `winTable` 40.
- Parameters: `draw.ts` `rerollOdds` takes 7 (lint-exempt); 14 `src/draft` functions take 5.
- `state.ts`: 15 of the 17 `draft` fields are written only by `step.ts`.
- Module-level mutable state in `src`: `data.ts` `last`, `hud.ts` `roundLabel`, `model.ts` `lastNet` and `lastLogits`, `panel.ts` `hudRoot`, `scoring.ts` `unbackedShare`, `buildFit`, `scoring`.
- Same name in two places: `Shown` (call.ts, state.ts), `callOn` (call.ts, step.ts), `sigOf` (step.ts, pip-find.ts), `callOnAs` (report-engine.ts, old-rules.ts), `draw()` in plates.ts beside draw.ts.
- 120 `src` exports have one user; `display.ts` `points` and `state.ts` `Shown` have none.

## The 10 worst spots

1. `src/draft/rule.ts:13-247`: 17 of 18 exports exist only so `old-rules.ts` can rebuild 9 retired rule sets; plates are filled by mutation.
2. `src/draft/scoring.ts:9-26, 100-130`: global `let`s swapped around a callback by `withPopularity` and `withScoring`; only the report and tests use them.
3. `src/draft/types.ts:28-48, 70-84` with `display.ts:18-55`: Plate and Call carry 8 optional fields whose presence picks the display mode; one mode ships.
4. Name collisions across modules (list above).
5. `src/draft/step.ts`: every function works through shared `state.draft`; control flow mixed with 6 kinds of logging.
6. `src/draft/call.ts:86-117` `rerollOnModel`: 5 parameters, re-runs `ruleCall` 600 times through a full `Reads` rebuild, magic seed `round*131 + choice*17`.
7. `src/draft/draw.ts:232-275` `rerollOdds`: 7 parameters, lint exemptions, three nested loops.
8. `src/draft/panel.ts`: 24 unrelated exports; `tryGet` used 37 times turns any throw into null.
9. `src/draft/pip-marks.ts:94-187`: `markPips(hero, round, n, retry = 0, why = '')` with flags selecting 3 behaviours; a 7-array accumulator for one log line.
10. Tests: 10 of 12 `src` test files test shipped code through `old-rules` `callForAs` with rules 5 to 13.

Spots 1 to 3 share one cause, the replay of retired rules.

## Target layouts

1. Flat with better names: least churn; 28 files stay in one folder.
2. Group by feature (call/, plates/, pips/, bonus/, game/): mixes pure and panel files.
3. Pure core apart from game glue inside `src/draft`, folders in `scripts`: recommended by the researcher, because the import graph already has that seam.
4. Separate packages for train and report: more config for no gain.

## Path table (layout 3, the researcher's proposal)

`src/draft` pure modules go to `src/draft/advice/`:

| Old | New |
| --- | --- |
| `types.ts`, `items.ts`, `scoring.ts`, `rule.ts`, `call.ts`, `imbue.ts` | same names under `advice/` |
| `bonus.ts` | `advice/bonus-value.ts` |
| `fitted.ts` | `advice/fit-table.ts` |
| `tiers.ts` | `advice/hero-grades.ts` (`bucketRows` to `plate-text.ts`) |
| `model.ts` | `advice/sequence-model.ts` |
| `data.ts` | `advice/hero-input.ts` |
| `draw.ts`, `reroll.ts` | `advice/deal.ts` (merged) |
| `display.ts` | `advice/plate-text.ts` (geometry and `missingPanels` to `game/plates.ts`) |
| `pips.ts` | `advice/pip-plan.ts` ("pill" names become "pip") |
| `slots.ts` | `advice/slot-names.ts` (text parsers to `game/hud.ts`) |

`src/draft` game modules go to `src/draft/game/`; `main.ts` stays:

| Old | New |
| --- | --- |
| `panel.ts` | `game/panorama.ts` (`say`, `fail` to `game/log.ts`) |
| `hud.ts`, `state.ts`, `plates.ts`, `pip-marks.ts`, `panorama.d.ts` | same names under `game/` (`draw` becomes `drawPlates`; draft fields move into `draft-screen.ts`) |
| `shipped.ts`, `slim.d.ts` | `game/bundled-data.ts`, `game/bundled-data.d.ts` (alias `@bundled-data`) |
| `bonus-ask.ts` | `game/bonus-tooltip.ts` |
| `pip-find.ts` | `game/pip-read.ts` |
| `step.ts` | `game/draft-screen.ts` |

Tests go to `src/draft/advice/__tests__/`; `core.test.ts` splits into items, slot-names, imbue and pip-plan tests; `madeup.ts` becomes `fixtures.ts`.

`scripts`:

| Old | New |
| --- | --- |
| `build.ts`, `compile.ts`, `draft-build.ts`, `patch.ts`, `resource.ts`, `zip.ts`, `extract.ts`, `setup.ts`, `install.ts`, `uninstall.ts` | same names under `scripts/build/` |
| `kv3.ts`, `kv3-read.ts`, `kv3-write.ts`, `kv3-lz4.ts` | `build/kv3/tree.ts`, `read.ts`, `write.ts`, `lz4.ts` |
| `kv3text.ts` | `build/vdata-text.ts` |
| `slim.ts` | `build/bundle-data.ts` |
| `draw-rules.ts` | `build/deal-rules.ts` |
| `fetch-imbue.ts` | `build/imbue-fetch.ts` |
| `report.ts` | `report/main.ts` |
| `report-log.ts`, `report-analyse.ts`, `report-choices.ts`, `report-marks.ts` | `report/log.ts`, `analyse.ts`, `choices.ts`, `marks.ts` |
| `report-engine.ts` | `report/replay.ts` |
| `report-drafts.ts` | `report/high-elo.ts` |
| `report-md.ts` | `report/markdown.ts` |
| `golden.ts`, `boxes-page.ts`, `pictures.ts` | same names under `report/` |
| `watch.ts` | `report/log-watch.ts` |
| `old-rules.ts` | deleted, or `report/past-rules.ts` if the per-build replay stays |
| `tells.ts`, `comments.ts`, `judge-capture.ts` | `scripts/check/` |
| `lib.ts` | `scripts/paths.ts` (`addonState`, `diffStates` to `build/install.ts`) |
| `lbfgs.ts` | `train/lbfgs.ts` |
| `train/drafts.ts`, `drafts-sets.ts`, `drafts-fetch.ts`, `drafts-read.ts` | `train/replays/read-match.ts`, `pair-pawns.ts`, `fetch.ts`, `rebuild.ts` |
| `train/qual-meta.ts` | `train/qualifying-players.ts` |
| `train/qualifying.ts` | `train/fit-tables.ts` |
| `train/trees.py` | `train/fit-trees.py` |
| `train/fetch.ts`, `train.py`, `train-qual.py` | `train/sequence-model/fetch-metadata.ts`, `train.py`, `train-qualifying.py` |
| `train/yardstick-quick.ts` | `train/yardstick.ts` |
| `train/yardstick.ts` | `train/yardstick-full.ts` |

## What can be deleted

| Item | Lines | Cost |
| --- | --- | --- |
| Replay of rules 5 to 13: `old-rules.ts`, version dispatch in `report-engine.ts`, `asPlayed`, `withPopularity`, `withScoring`, display mode branches, `unexplained`, `modelPlate`, `freshDraw`, about 30 one-user exports, `data/fit-059.json` | 450 to 500 | about 45 test calls rewritten to `callFor`; golden and yardstick pointed at `callFor`; REPORT.md would score old logs with today's rules |
| `data/merge.json` | 1 file | none; nothing reads it |
| `tells.ts` and `comments.ts` cut to the comment check plus unused exports | about 80 | none |
| `judge-capture.ts` | 20 | no more per-file judge rounds |
| pip-marks log diagnostics, step.ts `card` and `perf` logs | about 55 | AGENTS.md says every SBH line stays until the full release |
| `train/fetch.ts`, `train.py`, `train-qual.py` | 355 | no retrain of the shipped GRU |
| 33 local loop, approach and merge branches | 0 | none |

Not safe: `vendor/app` unused files (never edited here); the pip-plan fallback (unverified whether every hero has an order).

## What a rename breaks that no check catches

- Wiki Code-Notes keyed by `## src/draft/<file>` (608 entries); AGENTS.md's layout paths.
- `.oxlintrc.json` per-path overrides stop applying silently.
- The test glob `scripts/__tests__/*.test.ts src/draft/__tests__/*.test.ts` drops a moved test silently.
- `package.json` script paths; `draft-build.ts:14` entry and the `@slim`, `@app` aliases; tsconfig `paths`; `qualifying.ts:278, :335` spawn the .py files by path.
- `judge-capture.ts` reads `src/draft` only, not recursive.
- The bundle's esbuild `// src/draft/<file>.ts` markers grow with longer paths. Unverified: the exact growth against the room under the vpk cap.
- Golden and the yardstick depend on `old-rules.ts` and `report-engine.ts`, so removing the replay rewires the checks first.
- Golden covers no panel code: main, step, plates, hud, panel, pip-find, pip-marks, bonus-ask never run in any check.

## What the code judge never saw

`scripts/judge-capture.ts:7-18` gave it each of 28 `src/draft` modules alone. It never saw `scripts/`, tests, file and folder names as a layout, the import graph, duplicates across modules, the README, the wiki or commits. It passed at 5872b4b; the comment-free code was not judged again. Scores fell 71 to 0 while the structure stayed. The loop cost about $270.

## Repo-level signs

- AGENTS.md: 60 lines, 9,771 bytes of dense bullets with figures to the byte.
- `package.json`: 26 scripts, colon and hyphen names mixed; `train:fetch`, `fetch-imbue`, `train` are not in AGENTS.md.
- 89 of the last 100 commits carry a Claude co-author line; subjects are full sentences, median 99 characters.
- Wiki Code-Notes: 608 entries in one fixed form; `Code-Notes-scripts.md:129-140` explains rules 5 to 14 one by one.
- Local `master` has no upstream and equals `origin/main`; no record says the split is deliberate.
- Not tracked (already ignored): `__pycache__`, `REPORT.md`.

## Earlier practices that apply

- Pin behaviour before any edit (golden over 21 logs, 300 yardstick calls, fixed-`SBH_STAMP` bundle compare); one change per commit with golden at 0 differences.
- Make the test glob and the capture recursive before moving files; treat the wiki notes as part of each move.
- Did not work: optimising against a per-file judge; removing comments did not make the code read as human and left 608 path-keyed entries every rename must update.
