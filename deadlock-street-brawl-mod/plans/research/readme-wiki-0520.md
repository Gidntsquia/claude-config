# README and wiki against the write-readme skill, at 0.5.20

Answers: what the write-readme skill requires, where README.md breaks it, which README and wiki Mod page statements are stale at 0.5.20, which wiki pages need a rewrite, whether the GIF and media pictures are current.

Researched 2026-12-16, 6:31-6:32 PM ET. Wiki clone: `/home/jaxon/files/dsbh-wiki` (master, level with origin, clean).

## The skill's rules

- Files: `~/.claude/skills/write-readme/SKILL.md` (47 lines) and `references/style.md`, read first. No checker script.
- Everything written must be true of the current code. README is 60-90 lines.
- Sections in this order: `# Title <one emoji>`, a centred hero image (a gif in `docs/` first), a 2-5 sentence intro, `## Quickstart 🚀`, `## Features 🔬` with 6-10 bullets, `## Documentation 📚` with wiki links, `## License 📄`. Emoji are fixed, one per heading. How-it-works detail goes to the wiki.
- Wiki pages: `Title-Case-With-Dashes.md`, `# Title` on line 1, `###` promoted to `##`, `Home.md` one line per page. The README's Documentation list links every page as "Page link — three to six words".
- Self-check: reread for the tells, then curl each wiki page for a 200.
- The skill expects the wiki clone in a gitignored `wiki/` folder; this repo uses `/home/jaxon/files/dsbh-wiki`.
- Voice (style.md): plain, direct, first person where natural, contractions fine. At most one "!" or "Note:" and one "IMPORTANT:" line. Features are things a user notices. Numbers are results. Plain hyphen for ranges, % right after the number. Em dashes only as the Documentation list separators. Code-block comments start with a capital. Banned: "not X, but Y" and "X, not Y" contrasts; actually, really, exactly, at all, simply, just for emphasis; three-part parallel bullets; arrows; bold or colon taglines opening a bullet; personality asides; closing reassurance clauses; filler. A table of 9 rejected sentences comes with fixes.
- AGENTS.md adds for user texts: no `!`, em dashes, arrows or middle dots. The Documentation separator is the one place the two differ.

## Where README.md breaks the skill

- L44 `## What it reads`, L50 `## How it was built`, L54 `## Is it fair?`: sections outside the template, headings without emoji.
- L46 ends on a reassurance clause ("and it won't click or pick anything for you"). L48 "It doesn't send anything anywhere" is a reassurance sentence. L56 "Street Brawl is mostly a for-fun mode anyway" is a personality aside.
- L63-67 separate links with ": " where the skill uses " — "; the list skips the 4 Code-Notes pages and lists the app-era Street-Brawl-Advisor page.
- L22-31: the dev command block has no `git clone` / `cd` lines.
- Fine: the length (71), the emoji on the title and template headings.

## Stale statements in README.md

- L7 "The picks are based on what high-elo players took in their replays": the take is now the win value (round results of public matches) inside a band, then the pick model.
- L37 hover box "base value, the context ... and any extra": the rows are Win value, On this hero, Rounds left, Uses up, Bonus, Pick value, Behind on win value (`src/draft/core/plate-text.ts:6,9`).
- L38 "about as good": the close mark is pick utility within the set-1 keep value, inside the win band.
- L39-40: re-roll is called when the pick gain is above the keep value (0 on a set with no `++`/`+++` card); a set whose best card is `++`/`+++` is never re-rolled; the box also shows `Better card: n%`, `Strong players' pick gain`, `Re-roll when that is above` (`plate-text.ts:34,44,47`).
- L41 abilities "the order high-elo players usually buy them": it is the order with the highest round-win rate, the high-elo order only as fallback.
- L12-13: the releases page's newest mod zip is 0.5.0 (see `release-0520.md`).

## Stale statements in the wiki's Mod pages

- Mod-How-It-Works.md: L3, L5 say 0.5.18; L7 "the card with the highest win value" (L49 already has the band); L9 "Since 0.5.20"; L10 against L113 on ability order (L10 is right); L87 table lacks `Pick value` and `Behind on win value`; L115 "older way, from before 0.5.13"; L140-146 yardstick table is not what `npm run yardstick` prints; L156 "Since 0.5.14"; L159 the report reads `data/old-log-calls.json`; L160 path is `scripts/report/boxes-page.ts`. L37, L43 sizes (7.5 MB, 2.6 MB) not re-measured.
- Mod-Install.md L23 "What you get in 0.5.18", L27 "Since 0.5.18".
- Mod-Confirmed-In-Game.md L3, L5 "version 0.5.14", L9 "new in 0.5.14"; newest match listed is 0.5.13.
- Mod-What-A-Script-Can-Read.md L5 "What 0.5.14 does with these".
- The blocks "What it reads", "How it was built", "Is it fair?" are copied word for word into README L44-56, Mod-How-It-Works L13-29, Mod-Install L42-54, Mod-Confirmed-In-Game L49-61.

## Wiki pages and what each needs

18 pages, 2,035 lines. No `_Sidebar.md`.

| Page | Lines | Needs |
| --- | --- | --- |
| Home | 26 | Rewrite: Street-Brawl-Advisor, Tier-List, Data-Pipeline move to the old-app list (L9 "the mod runs the same engine" is stale); add the 4 Code-Notes pages |
| Mod-How-It-Works | 160 | Rewrite: call, abilities, yardstick, report, path; version-history lines out; copied block out |
| Mod-Install | 54 | Small edit: version lines, copied blocks out |
| Mod-Confirmed-In-Game | 61 | Header and "does" list rewritten; copied blocks out; a 0.5.20 row from the Dec 16 match log |
| Mod-What-A-Script-Can-Read | 69 | Small edit to L5 |
| Code-Notes-src / -scripts / -scripts-train / -tests | 335 / 281 / 241 / 125 | Stay as they are (agent notes, another format) |
| Advice-Latency, Data-Pipeline, Development, Name-Reader, Overlay, Screen-Reader, Street-Brawl-Advisor, Tier-List, Windows-App | 54-174 | Old Electron app; stay, under the old-app heading (the only docs of the `electron-app` branch) |

## Practices from earlier research

- `deadlock-street-brawl-helper/plans/research/pre-release.md`, "Voice checklist": 12 points for this same mod. Rule 6: state a privacy fact once, flat. The "doesn't send anything anywhere" text was flagged there and is still in README L48 and 3 wiki pages.
- `code-notes-format.md`: the Code-Notes pages keep their format and stay out of the user-doc rewrite.

## The picture

- `docs/mod-draft.gif` is from commit 1c1e82d (Dec 8): 0.5.0 plates drawn over a 0.4.0 OBS recording by `scripts/gif.ts`, deleted in 4187966.
- `media/*.png` are from Dec 7 and show the 0.4.0 look ("A Score: 3.40" plates, a teal RE-ROLL tag).
- The look changed after: 20647a9, f049c16, 5eff866, 885554e, 1bb72cc (Dec 16, 0.5.17 hover rows), 5dbaafa (Pick value row). Since the GIF: 5px category-colour borders, a gold re-roll background.
- `npm run pictures` (`scripts/report/pictures.ts`) takes frames with ffmpeg from an OBS recording in `/mnt/d/OBS Videos` matching a saved log; it builds no GIF. Agents do not start the game.
- Unverified: whether an OBS recording of a 0.5.20 match exists (`ls "/mnt/d/OBS Videos"` was not run).

## CONTRIBUTING.md

5 lines: no pull requests yet, bug reports welcome, asks for hero, version and `game/citadel/console.log`. Names no npm command; no conflict with AGENTS.md.
