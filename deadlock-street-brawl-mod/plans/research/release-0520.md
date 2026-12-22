# Release state at 0.5.20 and what a mod release takes

Answers: what is pushed and published now, which GitHub releases and tags exist, the steps of a mod release, which version number fits, what the release notes cover, GameBanana state and rules.

Researched 2026-12-16, 6:31-6:32 PM ET.

## Git and GitHub now

- HEAD is `master` at db9e7a1, no upstream set; `origin/main` is also db9e7a1. Main and the wiki were pushed after the 0.5.20 eval (`plans/WORKER_NOTES.md` "nothing pushed" is out of date). Tree clean.
- Local tags: mod-v0.4.0, 0.5.0, 0.5.18, 0.5.19, 0.5.20. On origin: mod-v0.4.0, 0.5.0, 0.5.20 (at 93cd87c). 12 `loop/*` branches are local only.
- The one commit since mod-v0.5.20 (db9e7a1) changes `scripts/report/*` and `data/shown-sets.json`, nothing that ships.
- GitHub releases: 11. The mod has two, both pre-releases: mod-v0.5.0 (Dec 8, `sb-helper-0.5.0.zip`, 2,570,764 bytes, 7 downloads) and mod-v0.4.0. The other 9 are the app's `v*` releases with .exe assets. "Latest" is the Electron app's v0.5.1. No release exists for 0.5.1 to 0.5.20, so the README's releases link gives a visitor the 0.5.0 zip.
- Workflows: `main` has `check.yml` (push to `main`, uploads nothing). `electron-app` has `release.yml` on tags `v*`. No workflow builds the mod zip. Last 5 CI runs: 4 passed, one failed Dec 15 1:24 AM ET (the comment check).
- The wiki (`/home/jaxon/files/dsbh-wiki`, master 5eac9c5) is level with origin. No changelog page.

## On disk

- `dist/sb-helper-0.5.20.zip`: 2,641,062 bytes, one file `pak06_dir.vpk` (7,555,488 bytes).
- `dist/gamebanana/`: `mod-draft.gif`, `screenshot-1-draft.png`, `screenshot-2-reroll.png`, `thumbnail.png`, a copy of the zip; no text files.
- The Deadlock folder of `scripts/paths.ts:10` (`/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel`) exists, so `npm run build` can run.

## Where the version is written

`package.json` and `package-lock.json` (lines 3 and 9). `scripts/paths.ts:8` reads it; the build puts it in `SBH_VERSION` (`bundle-mod.ts:22`), the packed data (`bundle-data.ts:239`), `{VERSION}` in the `src/layout` texts and the zip names (`build/main.ts:26, 162, 167`). The README carries none. Wiki headings name old versions (see `readme-wiki-0520.md`).

## The release body used before (mod-v0.5.0)

One line "Street Brawl Helper mod 0.5.0. What changed since 0.4.0:"; 6 plain bullets, one change each; an install paragraph (unzip `pak06_dir.vpk` into `game/citadel/addons` or use Deadlock Mod Manager, rename if pak06 is taken, the queue screen shows `SB helper 0.5.0 loaded`, link to the Mod-Install wiki page); the closing line "English client only. I built it with [Claude Code](https://claude.com/claude-code)."

## Steps of a mod release

1. Bump `package.json` and `package-lock.json`.
2. `npm run check`, `npm run golden -- --diff`, `npm run yardstick`.
3. `npm run build`.
4. Commit, tag `mod-v<version>`.
5. Push main and the tag.
6. `gh release create mod-v<version> dist/sb-helper-<version>.zip --prerelease`, titled "Street Brawl Helper mod <version> (pre-release)", notes in the 0.5.0 shape.
7. Refresh the wiki's version headings and push the wiki.

Skipped for 0.5.16 to 0.5.20: every GitHub release. Only the user can: install and play the build, and everything on GameBanana.

## Version and notes

- 0.5.1 to 0.5.20 were internal build numbers; mod-v0.5.20 is on origin with no release.
- Ranked first: 0.6.0 as a GitHub pre-release. The take and re-roll logic is new since the public 0.5.0, and AGENTS.md keeps the `SBH` log "until the full release".
- Notes cover `git log mod-v0.5.0..HEAD` (107 commits), grouped:
  - The suggested card comes from a model of which items win rounds, counting your hero, the enemy heroes and the rounds left, with a card's bonus item and used-up part counted; among cards close to the best, it is the one strong players keep most.
  - Re-roll calls come from what high-elo players re-rolled; a set with a `++` or `+++` card is never re-rolled, a set with none is re-rolled on any expected gain; the re-roll plate has a hover box on the cards' scale.
  - Plates show a sign and a letter for the item's tier on your hero; the hover box shows Win value, On this hero, Rounds left, and Uses up, Bonus, Pick value, Behind on win value where they apply.
  - Ability marks follow the order with the most round wins on your hero.
  - README and wiki rewritten; the code cleaned up, with checks on every push.
- The 0.5.1 to 0.5.7 commit subjects were not read.

## GameBanana

- The mod is not uploaded (search of game 20948 for "Street Brawl Helper" and "Street Brawl"). Whether the user got a written yes from the managers is unknown; no file in `plans/` records an answer.
- New precedent: "Buy Plan - What to Buy Next (Meta & Counters)", https://gamebanana.com/mods/738073, live since 2026-11-08 in Items HUD, its summary naming "a Street Brawl draft helper".
- Still holds: R-DL.847 allows AI-assisted code only with a disclosure that names Claude Code and says what the AI did, the page text in his own words; R-DL.824 needs the managers' ruling; `upload-checklist.md` steps 5-19.
- Out of date: `upload-checklist.md` step 1 ("wait for the 0.5.14 build"); `release-permission.md` names a `gamebanana/` folder that no longer exists; `store-rules.md` misses Buy Plan; `pre-release.md` "Separate disclaimers ... no longer required" is overridden by R-DL.847 (2026-11-20).
