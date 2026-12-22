# Holiday Cup Great League sim, Dec 2026

Answers: Holiday Cup Great League sim: pvpoke cup id and pin, cup rules and dates, chain for a named cup, MCP run_standard chain call, timings, adding Buneary/Clefairy rows from appraisal screenshots, IVs from bars.

Researched Tue 2026-12-15, about 4:57 PM ET, by three researchers (tiers: external, repo, repo).

## Cup and pin

- Cup id `holiday`, title "Holiday Cup", 1500 CP (set in `formats.json`). Upstream file `src/data/gamemaster/cups/holiday.json`.
- At the current pin `551be0e` the cup exists only as `cups/archive/holiday.json`; `formats.json` has no holiday entry and there are no `rankings/holiday/`, `groups/holiday.json` or `overrides/holiday/`. `resolveFormat({cup:'holiday', cp:1500})` (`src/util/leagues.js` lines 41-77) would throw "no format for cup=holiday cp=1500".
- Upstream HEAD is `e19c05632673bfa9b5f4ea6e4516fb76e1c5297e` ("Holiday Cup rankings", 2026-12-13 5:17 PM ET), 4 commits ahead of the pin. Those commits move the cup file to `cups/holiday.json` (same content), change `formats.json`, `gamemaster.json`, `gamemaster.min.json`, `pokemon.json`, and add `euic2027.json`, `paw.json`, the holiday rankings (overall, leads, switches, closers, attackers, chargers, consistency), `groups/holiday.json` and `overrides/holiday/1500.json`.
- The sparse checkout already covers all of `src/data` and `src/js`; no `sparse-checkout add` is needed.
- Pin bump places (RUNBOOK "New season" step 1): `PINNED_COMMIT` in `scripts/setup.sh` line 15, `PIN` in `mcp/common.mjs` line 22, the RUNBOOK section 1 preflight line; then `bash scripts/setup.sh` and `npm run test:full` (re-pick `VALIDATION_PAIRS` if a test needs it).

## Cup rules

- Allowed types only: grass, normal, ice, ghost, flying, electric. Megas excluded (tag `mega`). No level cap, `partySize` 3, `presetOnly` true.
- The species ban list (smeargle, articuno, celebi, ho_oh, hoopa, lugia, moltres, rayquaza, regice, regieleki, regigigas, shaymin, shaymin_sky, zapdos, morpeko_full_belly) carries `"leagues": [500]`, so it does not apply at 1500.
- Lopunny (Normal): eligible, #2 of 546 in pvpoke's holiday overall 1500 rankings at `e19c056`.
- Clefable (Fairy): not eligible, absent from those rankings.

## Dates

- Holiday Cup: Great League Edition is live Tue Dec 15 2026 4:00 PM ET to Tue Dec 22 4:00 PM ET (with Ultra League: Mega Edition) and Dec 22 4:00 PM ET to Tue Dec 29 4:00 PM ET (with Master League: Mega Edition). Source: leekduck event pages for the Daydream Destinations season; pokemongohub returned 403, its search excerpts agree.

## Chain for a named cup

- Stages: (1) `bash scripts/sim.sh --meta --name <name>-meta --cup <cup> --population 300 --generations 100`; (2) `node scripts/build-curated-from-meta.mjs out/evolve-<name>-meta --cup <cup> --candidates 50 --opponents 50 --out data/meta-teams-community-<cup>.json` (skipped when that file exists); (3) `bash scripts/sim.sh <csv> --name <name>-std --cup <cup> --population 300 --generations 100`.
- Files: log `out/chain-<name>.log`, state `out/chain-<name>.json` (`stage 1|2|3`, `status running|done|failed`), pid `out/chain-<name>.pid`, runs `out/evolve-<name>-meta/` and `out/evolve-<name>-std/` (each with `evolve-DONE`), reports `my-teams-evolve.md` / `.html` in the std run dir. A failed stage stops the chain. Stage 3 fails when the log's `N curated opponent teams` differs from the file's team count. Seed = run name.
- A named cup works end to end: the chain writes `data/meta-teams-community-<cup>.json` and `defaultCommunityFile(cup)` (`src/meta/teams.js` lines 51-55) reads the same path. `data/meta-teams-community-holiday.json` does not exist, so nothing is archived and nothing blocks the build. The cup-`all` workaround from `new-season-sim.md` does not apply.
- MCP: `run_standard {csv, name, cup, chain: true}` also takes `generations` (both runs), `population`, `threads` (default 8), `cpuOnly`, `dry_run`, `extra`; it refuses `ban`, `cp`, `hours`, `quick`, and cannot pass `--candidates` / `--opponents`. `resume_sim {name}` continues a chain; `status_sim {name}` shows `chain N stage k/3`.
- Recommended call: `run_standard {csv: "jaxon-gl-collection.csv", name: "holiday-1", cup: "holiday", threads: 8, chain: true}`, with `dry_run: true` first. Earlier chain was named `fantasy-1`.
- `recipes/standard.json` is passed by `sim.sh` always. The untracked `recipes/overnight-8h.json` is a 2026-10-25 proposal marked "NOT the default"; nothing references it.
- Timing on the GPU: chain `fantasy-1` (Oct 22) took about 22 min (meta 11, std 11). Dec 9 open-GL runs took 28.0 min (meta) and 19.4 / 23.4 / 28.1 min (std). Expect 25-60 min for a holiday chain. Minior (Rock/Flying, eligible) battles run on the CPU.
- No sim is running; `out/chain-fantasy-1.json` is `done`; all December run dirs have `evolve-DONE`. The Dec 9 plan is finished except R10 (scraper wiki pages, blocked on a signed-in first page).
- `gl8-report.mjs` / `gl8-podium.mjs` are built for best-of-N seeds and carry no cup handling; a single chain's report is `out/evolve-holiday-1-std/my-teams-evolve.html`. Artifact sharing: RUNBOOK "Sharing a report as an artifact" (line ~646): the `<style>` block plus body of the self-contained HTML, with a `<title>`.

## Collection rows

- "Jaxon GBL collection" is `jaxon-gl-collection.csv` (repo root, gitignored by `/*.csv`, 116 rows). `jaxon-gbl-collection.csv`, named in CLAUDE.md and `scripts/build-shared-collection.mjs` lines 57 and 82, does not exist.
- Format `name,atk,def,sta,shadow,level,cp`: `name` is the species owned now, `level` and `cp` are current values, `shadow` is 1 or blank. Unevolved rows already exist at caught level (`Honedge,7,14,15,,20,749`, `Dratini,2,13,15,,23,590`). The engine powers up to the cap and adds evolutions with their candy cost, so a row written as the evolved form would drop that cost.
- Buneary, CP 563, HP 87, 2-star: seven IV sets fit CP, HP and stars (5/14/13, 5/15/12, 6/13/12, 8/9/13, 10/11/15, 12/8/15, 15/3/15); the bars (Atk 4.9, Def 14.0, HP 13.0 by pixel) leave 5/14/13 at level 17.
- Clefairy, CP 520, HP 100, 1-star: seven sets fit (3/14/6, 5/15/8, 6/13/8, 11/8/10, 12/6/10, 14/2/11, 15/0/11); the bars (3.0, 14.0, 6.0) leave 3/14/6 at level 18.
- Neither is shadow, purified, lucky or shiny; both female.
- Nickname numbers do not match: Lopunny 5/14/13 best fit is level 27, CP 1484, stat product 96.7% of rank 1 (nickname says 88.5); Clefable 3/14/6 is level 23.5, CP 1500, 98.1% (nickname says 97.2). No set passing the star filter gives 88.5 or 97.2 by stat-product percent.
- Build cost: Lopunny 60,800 dust, 54 candy power-up plus 50 to evolve; Clefable 29,900 dust, 27 candy plus 50 to evolve.
- Row 68 `Clefable,9,15,11,,22,1471` is another Pokemon (stat product 94.8%). `dedupeByRank` (`src/teams/rankedPool.js` lines 40-70) keeps one specimen per species, the higher stat product, so the new Clefairy's Clefable replaces row 68 in the candidate pool of any run where Clefable is eligible; both rows stay in the CSV.
## Scanner read of the screenshots (second pass, 5:01 PM ET)

- "The image to CSV project" is `/home/jaxon/files/pokemon-go-video-to-csv` (Node, no npm deps, last commit `36b27b7` 2026-08-31, one uncommitted change in `src/videoscan/bars.js`). It takes video only: `node scripts/scan-video.mjs <video.mp4> --out PATH [--json PATH] [--interval S]`. Needs ffmpeg and Windows OCR through `powershell.exe`, both present; no API key.
- A PNG is wrapped as a 2-second mp4 first: `ffmpeg -loop 1 -i <png> -t 2 -r 10 -pix_fmt yuv420p -c:v libx264 <out.mp4>`, then scanned with `--interval 0.5`.
- Run on both screenshots (output only in the scratchpad), it gave `Buneary,5,14,13,,17,563` and `Clefairy,3,14,6,,18,520`, 4 of 4 frames readable each, neither shadow. Same as the hand reading. Its columns are the collection's header, so rows append unchanged.

## Podium for a single cup run (second pass, 5:02 PM ET)

- Dec 9 podium: `node scripts/gl8-report.mjs --seeds dd-1,dd-2,dd-3 --opponents data/meta-teams-community.json --out out/dd3`, then `node scripts/gl8-podium.mjs --out out/dd3 --seeds dd-1,dd-2,dd-3 --opponents data/meta-teams-community.json --season "Daydream Destinations"` → `out/dd3/podium.html`; checked at 390 px with `PHONE_SETTLE_MS=2000 ~/.claude/local-tools/phone-shot.sh <base> html out/dd3/podium.html`; published private at https://claude.ai/artifact/HjHfAvDAktjztApiYRd6Wg (`plans/WORKER_NOTES.md` lines 547-560, RUNBOOK lines 300-325 and 646-651). Past titles: "Great League Podium", "Marisa's Great League Podium".
- The gl8 scripts accept one seed (`holiday-1-std` resolves to `out/evolve-holiday-1-std/`), but `gl8-report` re-battles through `src/sweep/score.js` line 34, which hard-codes `--cup all`: scores would be under open Great League rules. Page text would read "best of 1 seeds" (`scripts/gl8-podium.mjs` lines 70-82).
- `out/evolve-<name>-std/my-teams-evolve.html` is built from the same podium template (`src/evolve/reportHtml.js` lines 207-214) and its Setup line records the cup; its scores come from the cup's rules. Recommended for a one-seed cup run: publish that page per RUNBOOK section 5; no code change.
- A cup flag for the gl8 path would touch `scripts/gl8-report.mjs` line 50, `scripts/sweep-score.mjs` lines 12-15, `src/sweep/score.js` lines 33-34 and the wording in `scripts/gl8-podium.mjs` lines 70-82.

## Rows

- Lines to append: `Buneary,5,14,13,,17,563` and `Clefairy,3,14,6,,18,520`. A scratch import of the file with both lines gave `mons 118 warnings 0`, last two rows read as `buneary` and `clefairy`.
