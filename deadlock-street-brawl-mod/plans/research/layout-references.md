# Layout references: how human projects with a pure core, a game UI and offline scripts are laid out

Answers: Which folder layout and folder names do human-written game tools use for a pure core plus UI glue plus scripts, how many files per folder is normal, how do humans handle replay of old rule versions, the two candidate trees for this repo with every old and new file name.

Researched 2026-12-15, about 2:40 PM ET (GitHub trees through `gh api`). Builds on `design-audit-0515.md` and `professional-code-with-agents.md`.

## Reference repos

| Repo | Since | Pure part | UI part | Offline scripts | Tests |
| --- | --- | --- | --- | --- | --- |
| smogon/pokemon-showdown (6,092 stars) | 2011 | `sim/`, 23 flat files (`battle.ts`, `dex-moves.ts`, `prng.ts`) | `server/` | `tools/` | top-level `test/` |
| smogon/damage-calc (554) | 2013 | `calc/src/` (`calc.ts`, `stats.ts`, `mechanics/`) | `src/js/` | `import/` sub-package | `calc/src/test/` |
| boardgameio/boardgame.io (12,512) | 2017 | `src/core/` (`flow.ts`, `reducer.ts`, `turn-order.ts`) | `src/client/` | `scripts/` | colocated `*.test.ts` |
| lichess-org/chessground (1,404) | 2014 | one flat `src/` of 21 concept nouns (`board.ts`, `drag.ts`, `render.ts`) | same folder | none | `tests/` |
| lichess-org/lila `ui/` (19,134) | 2012 | per feature, logic flat in `src/` (`ctrl.ts`, `premove.ts`) | `src/view/` | `bin/`, `ui/.build/` | per module |
| Zero-to-Heroes/firestone (174), Hearthstone overlay with an arena draft helper | 2017 | `libs/<feature>/common` | `libs/<feature>/view` | separate repos | colocated `*.spec.ts` |
| XavierCHN/x-template (222), Dota 2 Panorama TypeScript | 2020 | `game/scripts/src/` | `content/panorama/src/` | `scripts/` | none; recent history has agent files |

Not found: a human-written Panorama TypeScript mod of this size, or a TypeScript draft helper with real stars. Open Angel Arena is Lua.

## Folder sizes

- Largest folders: showdown 39 (`sim/` 23), chessground 21, lila `ui/lib/src` 31, firestone 28, boardgame.io 13, damage-calc 12.
- Small files are normal: 31% to 42% of files are under 1.5 KB in lila, boardgame.io, firestone and x-template; 5% in showdown.
- So 28 files in one folder is inside the range of human repos, at its high end, and 17 files under 60 lines is not unusual.

## Names for the two halves

- Pure: `core` (boardgame.io), `sim` (showdown), `calc` (damage-calc), `common` (firestone).
- UI: `client` (boardgame.io), `view` (lila, firestone), `panorama` (x-template, ModDota).
- No repo uses `domain`, `engine`, `advice`, `hud`, `overlay` or `game` for either half.

## Offline scripts

Every reference keeps offline code in one top-level folder of the same repo (`tools/`, `scripts/`, `bin/`). Separate packages or repos appear only for shipped libraries or server pipelines. Showdown and lila keep Python in the repo. npm script counts: 8, 10, 12, 15, 30, 59; this repo's 26 is normal. The signs here are mixed colon and hyphen names and scripts AGENTS.md does not list.

## Replay under older rules

- Fowler, "Event Sourcing": dated rule strategies "can get very messy, don't go down this path unless you really need to".
- damage-calc and showdown keep versioned rules in code because the user picks the game generation at run time; a product feature.
- Stockfish keeps no old code: each functional change records its new bench output, and old behaviour is old commits.

Recommended by the researcher: delete the replay and store outputs. At the last commit that has `old-rules.ts`, run the report once and freeze each old log's calls into a committed JSON that `npm run report` reads for logs from builds before 0.5.14. Unverified: whether the logged `SBH draft` lines already hold every field the report needs, in which case no frozen JSON is needed.

## Architecture styles

- Functional core, imperative shell: one split, fits a small app; criticised as not saying what the shell looks like.
- Hexagonal: "Never try to apply it for small projects with simple business logic" (Booking.com guide).
- Package by feature: favoured in general; shared code has no home. Simon Brown's "package by component" keeps the UI apart.
- Coding agents: opinion pieces only; one warns that a half-feature, half-layer mix confuses agents more than either pure form. No measured study.

## Valve's own Panorama files

Lowercase snake_case in parallel trees `panorama/{layout,styles,scripts}/<area>/`, names with a product prefix. The mod's runtime files already follow it (`sb_helper.css`, `sb_helper_names.js`). TypeScript sources are not covered.

## A. Which layout for src/draft

1. Two folders, pure core and game glue. For: boardgame.io, damage-calc, lila, firestone all split the two at the top; the import graph already splits this way. Against: 16 and 12 files are small folders.
2. Folders by feature. Against: features here are 2 or 3 files; every reference that splits by feature still splits logic from view inside it.
3. Flat with better names. For: chessground (21) and showdown `sim/` (23). Against: 28 is the top of the range; nothing shows which files touch the game.
4. Hybrid: no different from 1 at this size.

Recommended: 1.

## B. Folder names

- `core/` and `panorama/` (recommended): both have precedent; `panorama/` names the runtime exactly.
- `calc/` and `view/`: plain, but `view/` undersells HUD reading and tooltip parsing.
- `advice/` and `game/` (the audit's pair): no reference uses either; `game/` can be misread as game rules, which live in the pure half.

## C. Scripts

Subfolders `scripts/build/`, `scripts/report/`, `scripts/train/`, `scripts/check/`. One prefix per folder for npm scripts (`build:*`, `report:*`, `train:*`).

## E. Candidate trees

Old name in brackets; no bracket means the name stays.

### Recommended: core and panorama

```
src/draft/
  main.ts
  core/
    types.ts  items.ts  scoring.ts  rule.ts  call.ts  imbue.ts
    bonus-value.ts (bonus.ts)
    fit-table.ts (fitted.ts)
    hero-grades.ts (tiers.ts; bucketRows -> plate-text.ts)
    sequence-model.ts (model.ts)
    hero-input.ts (data.ts)
    card-deal.ts (draw.ts + reroll.ts)
    plate-text.ts (display.ts; geometry, missingPanels -> panorama/plates.ts)
    pip-plan.ts (pips.ts)
    slot-names.ts (slots.ts; text parsers -> panorama/hud.ts)
    __tests__/
      call.test.ts (reroll-box.test.ts)
      rule.test.ts (rule-call.test.ts)
      scoring.test.ts
      fit-table.test.ts (fitted-table.test.ts + pair-terms.test.ts)
      hero-grades.test.ts (hero-letters.test.ts)
      plate-text.test.ts (hover-boxes.test.ts + signs-and-rows.test.ts)
      card-deal.test.ts (reroll.test.ts)
      items.test.ts  slot-names.test.ts  imbue.test.ts  pip-plan.test.ts (core.test.ts + reads-and-pills.test.ts, split by module)
      fixtures.ts (madeup.ts)
  panorama/
    api.d.ts (panorama.d.ts)
    panels.ts (panel.ts)
    log.ts (say, fail out of panel.ts)
    hud.ts  state.ts  plates.ts (draw -> drawPlates)  pip-marks.ts
    bundled-data.ts (shipped.ts)  bundled-data.d.ts (slim.d.ts, alias @bundled-data)
    bonus-tooltip.ts (bonus-ask.ts)
    pip-read.ts (pip-find.ts)
    draft-screen.ts (step.ts)
src/names/  src/imbue/  src/layout/   (unchanged)
scripts/
  paths.ts (lib.ts; addonState, diffStates -> build/install.ts)
  build/
    main.ts (build.ts)  setup.ts  extract.ts  compile.ts  patch.ts  resource.ts  zip.ts  install.ts  uninstall.ts
    bundle-mod.ts (draft-build.ts)  bundle-data.ts (slim.ts)  deal-rules.ts (draw-rules.ts)
    vdata-text.ts (kv3text.ts)  imbue-fetch.ts (fetch-imbue.ts)
    kv3/ tree.ts (kv3.ts)  read.ts (kv3-read.ts)  write.ts (kv3-write.ts)  lz4.ts (kv3-lz4.ts)
    __tests__/patch.test.ts
  report/
    main.ts (report.ts)  log.ts (report-log.ts)  replay.ts (report-engine.ts)  analyse.ts  choices.ts  marks.ts
    high-elo.ts (report-drafts.ts)  markdown.ts (report-md.ts)  golden.ts  boxes-page.ts  pictures.ts  log-watch.ts (watch.ts)
    __tests__/high-elo.test.ts (report-drafts.test.ts)
    (old-rules.ts: deleted with frozen outputs in data/, or kept as past-rules.ts)
  check/ tells.ts  comments.ts   (judge-capture.ts deleted)
  train/
    sets.ts  lbfgs.ts (scripts/lbfgs.ts)  fit.ts  fit-pairs.ts  ability-orders.ts (abilities.ts)
    qualifying-players.ts (qual-meta.ts)  fit-tables.ts (qualifying.ts)  fit-trees.py (trees.py)
    yardstick.ts (yardstick-quick.ts)  yardstick-full.ts (yardstick.ts)  yardstick-sample.ts
    replays/ read-match.ts (drafts.ts)  pair-pawns.ts (drafts-sets.ts)  fetch.ts (drafts-fetch.ts)  rebuild.ts (drafts-read.ts)
    sequence-model/ fetch-metadata.ts (fetch.ts)  train.py  train-qualifying.py (train-qual.py)
    __tests__/ abilities, drafts, drafts-fetch, fit, fit-pairs, lbfgs, qualifying, sets, yardstick tests; fixtures/match-149525546.json
```

Gains: one glance shows which files touch the game; each test file names its module. Loses: every import path, the 608 wiki note keys, the oxlint overrides, the test glob and the capture change. Risk: bundle marker growth against the vpk cap is unverified.

### Alternative: flat with better names

`src/draft/` keeps one folder with the same renamed modules (`panorama-api.d.ts` for the API types) and the same per-module tests; `scripts/` as above. Gains: the smallest diff; matches chessground and showdown `sim/`. Loses: 28 or more files in one folder; the pure and game seam shows only in the import graph.
