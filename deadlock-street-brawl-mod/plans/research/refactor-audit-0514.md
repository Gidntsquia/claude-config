# Refactor audit at 0.5.14 (researched 2026-12-12, about 11:08 PM ET)

Answers: Where does this repo's code read as vibe coded, what ships in the vpk, how to prove a refactor changed nothing, how to split core.ts and main.ts, what the judge loop can read of source code, which scripts are unreachable.

## What ships

- esbuild bundles `src/draft/main.ts` with `core`, `data`, `model`, `draw`, `vendor/app/src/brawl/{breakdown,abilities,kit,tierlist,engine}.ts`, `data/draw-rules.json`, `data/item-value.json` and `build/slim.json` into `build/sb_helper_draft.js` (7,454,535 bytes). `src/names/sb_helper_names.js` and the imbue script are copied as they are; `src/layout/*` is compiled in. Everything in `scripts/` is dev-only (`scripts/draft-build.ts:10-33`, `scripts/build.ts:70`).
- esbuild 0.28.2: bundle, iife, es2017, no minify, `legalComments: none`. It drops ordinary comments and reprints whitespace, so comment, format and docstring edits give a byte-identical bundle; renames, moves and reordering change bytes. `SBH_STAMP` must be set to a constant for byte comparisons (`scripts/lib.ts:40`). `draftScript()` needs `extracted/vdata`, `vendor/` and `data/`, not the game.
- Line counts: `core.ts` 2,106, `main.ts` 1,983, `draw.ts` 354, `model.ts` 167, `data.ts` 110; `scripts/` 33 files, 6,438 lines; `scripts/train` 4,343; tests 5,249.
- `npm run check` at HEAD: exit 0 in 82 s, 146 tests, the test step 63 s.
- `.oxlintrc.json`: plugins typescript and oxc, one rule (no-unused-vars warn), default correctness category. `tsconfig.json`: strict; not set: noUncheckedIndexedAccess, noImplicitReturns, noFallthroughCasesInSwitch.

## Behaviour pins for a refactor

- `npm run check` (82 s, no game): core.ts on made-up and real drafts. It never runs `main.ts`.
- `data/yardstick.json` `rules14` (18,219 sets, all differences 0) and `display`: rewritten only by the 13-minute yardstick.
- `npm run report` replays 21 `logs/console-*.log` (needs `extracted/`, on disk); `scripts/boxes-page.ts` exits 1 on wrong marks or a wrong best-now. Unverified: their run times (not run).
- The build's decompile-back check and the vpk size (7,547,201 bytes) need a game install.

## Proving a refactor changed nothing

1. Byte-identical bundle: `draftScript()` with `SBH_STAMP` fixed, before and after, `cmp`. Seconds, no game, covers `main.ts`; holds only for comment, format and docstring edits.
2. Golden replay: a dev script runs `callFor`, `draftLog`, `plateCells`, `tipLines`, `rerollLines`, `pipsLog` on every draft in the 21 saved logs and writes JSON; the refactored code is diffed against it. Catches a changed take, tie, re-roll, plate text or log line. Likely under a minute (not measured).
3. Yardstick tallies: 13 min, calls only, no text.
4. None of these runs `main.ts`'s panel code. Moving `main.ts` code needs a normalised bundle comparison (strip `// src/` markers, compare the sorted function list) plus one in-game match by the user.

Recommended: 1 for comment and name passes, 2 for code moves.

## Vibe-code tell counts at 0.5.14

- Comment/code lines: `core.ts` 445/1,600; `main.ts` 182/1,777; `draw.ts` 57/272; `data.ts` 24/78; `model.ts` 15/142.
- Comment lines naming a version or "rules N": core 107, main 17, data 2; `scripts/` 70; `scripts/train` 64. Plan tags such as "(R12)" in 19 files. TODO/FIXME: 0.
- Shipped probes: `bonusProbe` (`core.ts:485`), `ATTR_TRY`/`VAR_TRY`/`iconTree` (`main.ts:1481-1557`), `census`/`pipDump` (`main.ts:1085-1100`), the `say('api')` global dump (`main.ts:1967-1980`).
- Functions over 80 lines: `step` 346 (`main.ts:1569`), `call058` 270 (`core.ts:1478`), `markPips` 125, `yardstick` 232, yardstick `main` 155, `measure` 181, `highEloScreens` 203, boxes-page `main` 158, `callPort` 158, and 11 more in scripts.
- Files over 500 lines: core, main, yardstick 1,036, measure 918, report 770, kv3 610, drafts 549.
- `any`: main 32 (`type Panel = any`, `main.ts:92`), core 7, scripts about 55. `as` casts: core 36, main 21, scripts about 129. `catch`: main 13 (`tryGet`, `main.ts:102-109`, swallows every error).
- Version-named identifiers: `c058` (35 uses), `call058`, `cardsOf10`, `FIT_INPUTS_10`, `SCORING_057/058`, `type Rules = 5|…|14` with 16 `rules >=` branches; files `fit059.ts`, `fit0510.ts`, `score059.ts`, `report-05.ts`, `report-057.ts`; tests `v05` to `v0514`.
- 173 exports in `scripts/` are used by no other file; 6 are unused even in their own file: `fitFile`, `FIT_059`, `FIT_DATA`, `FIT_SETS`, `readTables`, `load059`.

## Unreachable scripts at 0.5.14

- `scripts/gif.ts` (nothing references it)
- `scripts/approach-a.ts`, `approach-b.ts`, `approach-c.ts`, `merge.ts` (only their tests)
- `scripts/train/score059.ts` (only `qualifying.test.ts`)
- `scripts/signs-page.ts`, `scripts/letters-page.ts` (run by hand, rules 11 and 12)
- `build/sb_probe*.js` (gitignored leftovers)
- `approach.ts`, `measure.ts`, `heldout.ts` stay reachable through `npm run heldout`. `boxes-page.ts` is the current rules 14 checker.

## What a mod reviewer sees first

1. `core.ts:85-95`: a docstring narrating rules 6 to 14 by version.
2. `core.ts:97-108`: `type Rules = 5|…|14`, `let rules = 14`, `withRules`, 16 `rules >= N` branches.
3. Version-carrying names: `call058`, `c058`, `cardsOf10`, `SCORING_057/058`, `FIT_INPUTS_10`.
4. Banners with versions: `// ---- 0.5.8: …` (`core.ts:189`), `// ---- 0.5.9: the fitted scorer` (`:852`).
5. Inline changelog comments in `main.ts`: 575, 811, 1281, 1603, 1700, 1920, 1930.
6. Docstrings explaining past behaviour: `core.ts:559`, `:640-641`, `:15-16`.
7. Shipped probes (list above).
8. The `say('api', …)` dump of every global and 29 `say(` log kinds.
9. `step()` 346 lines; `call058` 270 lines.
10. `type Panel = any` and `tryGet` swallowing every exception.
11. Plan tags in code: "(R17)" (`core.ts:428`), "(R8)" (`model.ts:16`), "R12:" (`yardstick.ts:23`).
12. Two 2,000-line files; about 60 module-level `let`s in `main.ts` (1461-1568).
13. Over-long one-line docstrings full of parentheses and semicolons (`core.ts:1415`).
14. Duplicated helpers: `safe` (core) and `tryGet` (main); `PIP_COST` (`main.ts:85`) and `PILL_COST` (`core.ts:1851`).
15. One test file per version and per-version scripts.

Items 1 to 6 and 11 are comments or names; the comment edits leave the bundle byte-identical.

## Module seams for core.ts and main.ts

core.ts: `settings.ts` (13-118), `rows.ts` (120-376), `reads.ts` (432-530, 760-851), `display.ts` (552-760), `fitted.ts` (852-1065, 1290-1390), `heroTiers.ts` (1065-1232), `call.ts` (1233-1290, 1392-1750, with `call058` split into helpers), `reroll.ts` (379-430, 1429-1477), `slots.ts` (1752-1845), `pips.ts` (1846-1982), `imbue.ts` (1983-2015), `logLines.ts` (2035-2106).

main.ts: `panorama.ts` (92-180), `hud.ts` (182-297), `owned.ts` (298-400, 1481-1557), `bonus.ts` (403-675), `plates.ts` (689-979), `pipWalk.ts` (995-1100), `pipMarks.ts` (1102-1460), `step.ts` (step split into phases), `boot.ts`.

Constraints:

- One bundled iife, so the file count is free at run time; each module adds a marker line of about 25 bytes against 9,985 bytes of room. Longer names add bytes (nothing is minified).
- `main.ts`'s 60 module-level `let`s must move into one exported state object (an imported binding cannot be assigned). The riskiest step.
- Top-level side effects keep their order: `core.ts` mutates `BRAWL_WEIGHTS.popularity` and `buildFit` at load; `main.ts` runs `$.GetContextPanel()`, `say('api')`, `hideAll()`, `tick()` at load. Boot code stays last.
- `FIT_INPUTS_10` and `AP_SUMS` keep `/* @__PURE__ */` and stay out of main's import graph.
- `draftScript` drops bundle lines matching `^\s*//.*\d+\.\d+\.\d+`.
- Scripts replay old logs through `rules`/`withRules`. Taking rules 5 to 13 out of shipped code means moving those branches into a dev module and changing `report.ts`: not neutral for the dev tools.
- `vendor/app` is never edited.

Recommended order: comment and name pass, then the `core.ts` split proven by the golden replay, then `main.ts` with a state object and one in-game check.

## Judge loop for source-code tells

- A judge gets the `Wanted:` text, then `References:` files, then one piece of `$LOOP_OUT` (top-level files are one piece, each subfolder its own). Any UTF-8 file is sent as text, cut silently at 60,000 characters (`~/.claude/skills/judge-loop/scripts/judge-loop.py:45`, `:354`). `core.ts` is 104,709 characters and `main.ts` 75,930.
- `Capture:` writes files into `$LOOP_OUT` and exits 0. `Guard:` exits 0 before a candidate is kept. Judges run with no tools, $6 and 40 turns each; a round of 3 candidates starts 12 sessions.
- Anchors: `wrong-*` must fail, `ref-*` must show no confirmed major, or the prompts are not frozen. Proposed: wrong = today's `core.ts`; ref = a human-written Panorama mod if one is found.
- Judges are lenient toward LLM output; scores can rise while quality does not. Cap at 3 to 5 rounds and keep a person's sign-off.
- Countable tells (versions in comments, probes, long functions, unused exports) fit number mode; the judge fits only the subjective "reads as AI" remainder.

Recommended: a tell-count metric first, then judge mode with captures split to 60,000 characters or less.
