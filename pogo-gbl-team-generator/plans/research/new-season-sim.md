# Research: new-season Great League sim (2026-12-09, ~2:05 PM ET)

## pvpoke pin
- Pin: `PINNED_COMMIT="415436c1af47389c299104a83d46be0df5fa5f08"` in `scripts/setup.sh` line 15 (2026-10-20).
- Upstream HEAD: `551be0ea72262a7902443c76a31bfe6677c71525`, last commit 2026-12-08.
- Commits since Oct 20 include "Merge branch 'preview-december-2026'" (Dec 1), "Updated Synchronoise stats, movesets", "Super Mega Slowbro, moveset and ranking tweaks", "GL ranking and meta group tweaks" (Dec 8).
- Source: `git ls-remote "https://github.com/pvpoke/pvpoke" HEAD`, GitHub commits API.

## Season
- Daydream Destinations, Dec 1 2026 to about Mar 1-2 2027. Megas allowed in the main leagues; 13 moves rebalanced (Cross Chop 55 to 60, Synchronoise 80 to 65); opening week is Great League Mega Edition.
- Sources: pokemongo.com/news/go-battle-league-daydream-destinations, gameleap.com schedule article.

## Chain and cup all
- `scripts/chain.sh` and MCP `run_standard` with `chain: true` require `--cup`. Open Great League is cup `all` (`DEFAULT_CUP`, `src/util/leagues.js`).
- `scripts/chain.mjs` line 56 always writes `data/meta-teams-community-${cup}.json`, so cup `all` writes `data/meta-teams-community-all.json`.
- `src/meta/teams.js defaultCommunityFile` returns `data/meta-teams-community.json` for cup `all`, so the standard run loads the Oct 10 file and the chain's `checkCurated` most likely fails with "curated count mismatch".
- `scripts/build-curated-from-meta.mjs --cup all` defaults to `data/meta-teams-community.json` and refuses to write when it exists ("archive it to data/archive/ first").
- Supported ways to load new teams: move the old file to `data/archive/` and build into the default path, or set `POGO_COMMUNITY_FILE=<path>` (read at `teams.js` line 256).

## How the gl8 podium was made
- `scripts/gl8-run.sh`: 8 serial `evolve.mjs` runs, seeds gl8-1..8, `out/evolve-gl8-gl8-N`, `POGO_COMMUNITY_FILE=out/ladder-curated-s28.json`, config `out/gl8/config.json`.
- `scripts/gl8-report.mjs`: scores the top 15 elites of each seed via `scripts/sweep-score.mjs` on `out/ladder-opt-s28/heldout.json` (count-weighted), writes `out/gl8/{scores.json,report.md,report.html}`.
- `scripts/gl8-podium.mjs`: sorts all 120 elites by that score, renders the top 15 with `renderEvolveReportHtml` (seed 7 as base) into `out/gl8/podium.html`.
- All three take no arguments and hard-code the gl8 seeds, the seed count, the held-out file and seed 7.
- `sweep-score.mjs` expects an opponent file shaped like `heldout.json`: `{teams:[{count, ...}]}`.

## Timings (RTX 3080)
- fantasy-1-meta 11 min, fantasy-1-std 11 min (Oct 22, `out/chain-fantasy-1.json`); gl8 seeds 13.1 to 24.1 min each (`plans/WORKER_NOTES.md` line 526).

## Run names
- No `out/evolve-*` matches s29*, s30*, newseason*, gl3* (and none start with `dd-`, assumed from the listing).

## Tests that hard-code moves, species or rankings
- `test/e2e.test.js` (e.g. forretress VOLT_SWITCH, mimikyu SHADOW_CLAW), and `engine`, `evolution`, `evolve`, `leagues`, `metaUsage`, `opponentPool`, `metaTeams`, `scenarioMemo`, `importer` `.test.js`. Not run by research.

## Scraper repo
- `gh repo view Gidntsquia/pogo-vod-team-scraper --json visibility,url` -> "GraphQL: Could not resolve to a Repository".
- Local repo at `~/files/pogo-vod-team-scraper` (91 commits at the last eval), wiki pages unpushed in its `wikisrc/`.
