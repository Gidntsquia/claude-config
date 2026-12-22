# Space and speed at 0.5.20

Answers: what takes the vpk's bytes, which packed data is never read, how to shrink the mod and speed up the draft tick without changing a call, what the re-roll deal costs, repo and check sizes and times.

Researched 2026-12-16, 6:31-6:35 PM ET.

## The vpk

- `build/pak06_dir.vpk` (built Dec 16 5:44 PM ET): 7,555,488 bytes against the cap 7,557,186; 1,698 left. Stored uncompressed.
- By file: `sb_helper_draft.vjs_c` 7,466,168; layouts 21,596 + 21,267 + 17,467 + 5,757 + 5,320 + 4,359; `sb_helper.vcss_c` 4,863; `sb_helper_imbue.vjs_c` 4,176; `sb_helper_names.vjs_c` 3,694; about 820 of overhead. No images.
- The cap is the project's own rule, not a game limit: `VPK_040_BYTES` 6,508,610 + 1 MiB (`scripts/build/main.ts`; Code-Notes-scripts.md:96).
- `dist/sb-helper-0.5.20.zip`: 2,641,062 bytes.

## The packed data

`build/slim.json`, 6,122,581 bytes compact: stats 4,378,068 (vs 3,642,902; pm 445,249; is 100,520; ep 99,465; eo 86,814), model 821,570 (heroes.q 814,440, the sequence model's weights), abilities 510,129 (description 437,015; properties 53,949), items 206,920 (properties 156,351), fit 46,529, se 41,214, win 36,614, heroes 28,630, imbue 25,453, classes 13,512, the rest under 3,000 each. `data/draw-rules.json` adds 21,965.

Packed and never read:
- `abilities[].description` is read by one regex in `kitProfile` (`vendor/app/src/brawl/kit.ts:72`, `/bullet|weapon|fire rate|gun|shoot|ammo/`). Keeping the matched word: 437,192 to 808 bytes.
- `items[].properties` is read for the 32 keys of `UNIT_VALUE` and `WEAPON_STATS` (`kit.ts:4-20, 107, 143-144`): 156,602 to 29,611.
- `abilities[].properties` matters only when its scale holds ETechPower or ETechDuration (`kit.ts:67-70`): 54,126 to 30,623.
- Together about 587 KB with no call change. All 322,553 vs rows and 26,400 pm rows are for draftable items; none is dead.

## The bundle

- esbuild: bundle, iife, target es2017, charset ascii, legalComments none, no minify (`scripts/build/bundle-mod.ts`).
- 7,465,206 bytes rebuilt the same way: the data is 7,305,689 as printed (an indented object literal, 1.18 MB over compact), code 134,999 over 35 modules.
- With `minifyWhitespace`: 6,205,050 (minus 1,260,156). Full `minify`: another 30,375, and it renames identifiers, which makes `fail()` stack traces harder to read.
- `src/shared/panel_walk.js` ships twice; it is 322 bytes.

## The tick

- `src/draft/main.ts`: `step()` every 0.05 s while a set is open, 0.1 s otherwise, 0.25 s hidden.
- `advise` (which runs `callFor` with the 600 deals) runs when the set key changes and again on every `screenSig` change (`draft-screen.ts:226, 260, 339`). Nothing caches the deals between a set's first draw and its redraws.
- In node (tsx, warm, 81 sets with a re-roll left): 69.0 ms a set; with re-rolls 0: 6.4 ms. The 600-deal estimate is about 91% of the call.
- In game, 0.5.15 log (`logs/console-2026-12-15-1400.log`): `SBH perf` avgMs 7.24 / 26.96 / 26.07 per visible step, maxMs 317 / 991 / 1,484, loadMs 89 (3-10 ms in 0.5.11 to 0.5.14). `engineMs` over 30 draft lines: median 89, max 1,481; 9 new sets averaged 604 ms, 18 redraws 386 ms.
- In game, 0.5.20 (Dec 16 match): see `issue3-bonus-read-0520.md`, "The Dec 16 match on 0.5.20".
- Whether the game dropped frames cannot be read from the logs.

## Approaches for the shipped mod, ranked by saving, none changing a call

1. `minifyWhitespace: true` for the draft script: minus 1,260,156 bytes (17%).
2. Pack only the fields `kit.ts` reads: about 587 KB more.
3. Cache the 600-deal estimate per set, keyed on cards, owned items, enemies, round, choice and re-rolls left, so redraws skip the deal (18 of 27 logged advises were redraws).
4. Ship the data as a `JSON.parse('…')` string: parsing took 28 ms against 178 ms in node; +39 KB against the minified literal; the gain in Panorama is not measured.
5. The `panel_walk` duplicate: 0.3 KB, not worth doing.

Proof for 1, 2 and 4: `npm run golden -- --diff` (52 s), `npm run yardstick` (15 s), the build's decompile-back check. Proof for 3: golden, yardstick, and `engineMs` in the user's next log.

Unverified: that Panorama compiles and loads a draft script whose data is one 6 MB line; only a match shows it.

Would change calls, so left alone: trimming vs rows (3.64 MB), coarser sequence-model weights, coarser vs or pm numbers, fewer than 600 deals.

## The repo and the checks

- Tracked, largest: `docs/mod-draft.gif` 2,358,409; `data/calls-before.json` 971,475; `vendor/app/public/data/items.json` 887,137; `data/model.json` 821,589; `vendor/app/public/data/abilities.json` 815,873; three `media/*.png` 685,362 to 792,398. `vendor/app/` is 26M (analytics 24M).
- Every tracked `data/` and `vendor/app/` file has a reader except `data/model-check.json` (365 bytes).
- Git: 142 MiB packed over 416 commits; the old app's `docs/brawl-overlay.gif` is 29.5 MB of it. A history rewrite is not worth breaking the published repo.
- `npm run check`: about 29 s (tsc 6.7, tsc src 3.4, oxlint 0.6, prettier 5.3, tells 2.4, knip 1.3, jscpd 0.3, tests 9.0; 139 pass). golden `--diff` 51.9 s. yardstick 15.2 s. CI 18 to 40 s.
- No runtime dependencies; 8 devDependencies, each used.
- Local and gitignored: `build/loop-score` 209M, `build/devgold` 85M, old `dist/` zips about 55M, `build/before-0515` 33M, `build/sb_probe*.js` 18.6M, 12 `loop/*` branches.

Leaner repo, ranked: delete `data/model-check.json`; clean the local leftovers and loop branches; recompress the media (saving not measured). The checks are short enough to leave.
