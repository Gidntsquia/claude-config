# Research: first pre-release of the mod (2026-12-07, about 20:35 ET)

Three researcher reports, condensed. Mod repo = `/home/jaxon/files/deadlock-street-brawl-mod`; helper = `/home/jaxon/files/deadlock-street-brawl-helper`.

## GameBanana AI policy
- Rule page: https://gamebanana.com/wikis/2175 ("AI Generated Content Policy"). "AI may be used as a tool to assist in the creation of mods, but it must never serve as the sole contributor to a project." "Submissions created entirely through artificial intelligence, without any meaningful human creative contribution, are prohibited."
- Disclosure is the submission form's "AI Usage" module (blog https://gamebanana.com/blogs/22155: "You must now specify whether and how much AI was used"). Five categories: Art/Visuals, Code/Logic, Audio, Concept/Planning/Design, Submission Elements. Each gets a level from no AI usage to AI did most of the work, or N/A.
- "The AI Usage module serves as the submission's official AI disclaimer. Separate disclaimers in submission titles, descriptions, or images are no longer required."
- The AI software or service must be credited and linked. Third-party material fed to the AI must be credited.
- The policy bans "deliberately misleading or deceptive media". An AI-made thumbnail is allowed when declared; a real screenshot needs no declaration.
- Not confirmed: a Deadlock-section rule "R-DL.847" (AI content forbidden except AI-assisted code) appeared in one search summary and in no source. `curl https://gamebanana.com/apiv11/Game/20948/ProfilePage | grep R-DL` gave no match.
- Category for this mod: "HUD", id 31713, https://gamebanana.com/mods/cats/31713.
- Not looked up: title length limit, screenshot count, image formats (GIF as thumbnail), thumbnail size, description format.

## Deadlock Mod Manager
- Repo https://github.com/deadlock-mod-manager/deadlock-mod-manager, site https://deadlockmods.app/. Its store browses GameBanana's catalog through GameBanana's API; no separate submission was found. No zip layout rule was found. Its AI_POLICY.md covers only contributions to the manager itself.

## Valve stance
- No Valve statement on client-side UI mods was found. The Mod Manager FAQ (https://docs.deadlockmods.app/using-mod-manager/faq) says, citing nothing, that Deadlock "currently allows client-side modifications that don't affect gameplay balance or provide unfair advantages". Draft advice could be read as an advantage.

## Mod repo state
- 51 tracked files: `.gitignore`, `CONFIRMED.md`, `PROBE2.md` (1424 KB), `README.md`, `RESULT.md`, `data/imbue.json`, `gamebanana/` (`description.txt` template with `{VERSION}`, `screenshots.txt`), `logs/` (6 `addons-*.json`), `package.json`, `package-lock.json`, `scripts/` (25), `src/` (9), `tsconfig.json`.
- Untracked or ignored: `REPORT.md`, `extracted/`, `build/`, `dist/`, `tools/`, `report/`. `dist/` holds `sb-helper-0.4.0.zip`, `sb-helper-0.3.0.zip`, `sb-probe-0.2.0.zip`, `sb-proof-0.1.0.zip`, `gamebanana/description.txt`.
- No tracked file is Valve's. The shipped vpk holds modified compiled Valve layouts (`.vxml_c`) built from the user's own extracted copy.
- `dist/sb-helper-0.4.0.zip` holds one file, `pak06_dir.vpk` (6,506,372 bytes). Install: put it in `game/citadel/addons`, or add the zip in Deadlock Mod Manager; if a pak06 exists, rename to the next free number. No `gameinfo.gi` change.
- No LICENSE, CONTRIBUTING, AGENTS.md or `.github`. No thumbnail or screenshot image outside the untracked `report/` and `extracted/`.
- Probe and dev code: `scripts/hooks.ts`, `scripts/hashes.ts`, `scripts/crash/*.py`, `dump-stack.py`; report tooling `scripts/report.ts`, `pictures.ts`, `watch.ts`. The shipped script writes `SBH` lines in normal play (`main.ts:89` `say`, 22 call sites; `sb_helper_names.js:39`; `sb_helper_imbue.js:59,61`).
- `git config`: both repos GidntSquia. The histories share no commit (mod: 31 commits from 4a71857).

## App files the mod reads
- `scripts/lib.ts:20` sets APP to `../deadlock-street-brawl-helper` (or `APP_DIR`); `tsconfig.json:12` maps `@app/*` there; `scripts/draft-build.ts:23` sets the esbuild alias.
- `src/draft/data.ts:3` imports `@app/src/brawl/types`. `src/draft/core.ts:3-6` imports `breakdown`, `engine` (`adviseDraft`, `unknownCeiling`), `tierlist`, `types`.
- `scripts/slim.ts:5-6` imports `abilities`, `types`; lines 12 and 96 read the helper's `public/data/**` and `analytics/brawl`. `scripts/fetch-imbue.ts:51` reads `public/data/heroes.json`. `scripts/pictures.ts:16-17` imports `draw` and `recognise`.
- A fresh clone of the mod alone does not build: `scripts/build.ts:18` stops at `extracted/panorama is missing`, and the `@app` imports fail.

## Tests
- Commit d792ce7 deleted 1765 lines of tests: `scripts/__tests__/` (compile, draft, patch, pictures, report, `mock-panorama.ts`, a log fixture) and `src/draft/__tests__/core.test.ts`. Runner: `tsx --test` (node:test); `check` was `tsc --noEmit && npm test`.
- Pure modules: `src/draft/core.ts` (`callFor`, `nameSlots`, `candidatesOf`, `unnamedLine`, `roundOf`, `choiceOf`, `rerollsOf`, `pillsFor`, `suggestImbue`, `imbueStats`, `componentsOf`, `plateWidth`, `platesTouch`), `src/draft/data.ts` (`unpack`, `inputFor`, `tierData`), `scripts/patch.ts`, `scripts/kv3.ts`. `src/draft/main.ts` (1201 lines) is the `$`-bound glue.
- Five behaviours most worth a test: take/re-roll call and plate scores (`callFor`); bonus-item adjustment (`callFor`, `componentsOf`); HUD text parsing (`roundOf`, `choiceOf`, `rerollsOf`, null = no re-roll call); pips for the round (`pillsFor`); owned-item naming and the unnamed line (`nameSlots`, `candidatesOf`, `unnamedLine`). Next: `suggestImbue`/`imbueStats` (200-match minimum), `inputFor`/`unpack`.

## Branch move
- Helper tags v0.2.0-rc.1 to v0.7.0-rc.1 (nine) each have a GitHub release; Latest is v0.5.1. `gh` is logged in as Gidntsquia. `.github/workflows/release.yml` runs on `v*` tag pushes. `wiki/` is its own repo (`deadlock-street-brawl-helper.wiki.git`).
- Fit: push the helper's main to a new branch, then force-push the mod's master as `main`. Tags and releases point at commits and stay. The helper already has tag `v0.4.0`, so the mod needs its own tag prefix.

## Voice checklist
From `~/.claude/skills/write-readme/SKILL.md` and `references/style.md`, for the listing title and description:
1. Open with 2-5 plain sentences on what the mod does and where its data comes from; link the game and the data site.
2. Describe it. No pitch, no explaining why it is clever.
3. Each bullet is one idea in one or two sentences, saying what the player sees or does. No bold lead-ins, no colon taglines.
4. No "not X, but Y" or "X, not Y" contrasts.
5. Cut emphasis words: actually, really, exactly, at all, simply, just.
6. No reassurance clause at the end of a sentence. A privacy fact is stated once, flat.
7. No idioms, forced casual verbs or asides that perform a personality ("spits out", "straight off", "nitty gritty", "that's it").
8. No punchy triads, no parallel three-part bullets, no arrows.
9. No em dashes. Plain hyphen for ranges, % right after the number.
10. First person and contractions where natural, neutral register, at most one "!" or "Note:".
11. At most one "IMPORTANT:" line, only for a real gotcha such as an install conflict.
12. Numbers are results (hero count, data window). Title is a plain name.
- Lines of the current `dist/gamebanana/description.txt` that break a rule: line 13 "It reads no memory and sends nothing anywhere." and line 14 "There is no network use." (reassurance, said twice); bold-style lead-in headings on lines 5-10 and 12-15.
- The helper's README intro and Features list are the user's finished example of this voice on the same subject.
- README shape the skill builds: title with one emoji, centred hero image (a gif in `docs/` first), 2-5 sentence intro, Quickstart, Features (6-10 bullets), Documentation (wiki links), License; 60-90 lines.
