# A bonus item whose name was not read: where the name is lost and what can be shown

Answers: why fresh draft 9 shows no bonus item name, where the mod reads a bonus name and when the read comes back empty, how many logged and replay sets carry a bonus name, is the bonus fixed by game data, ways to show an unread bonus on the page and in the game.

Researched Dec 16, 2026, 4:42 PM ET.

## What the page shows for draft 9

Card title: "Boundless Spirit", with no ", comes with the bonus item ..." because the name is empty. Box rows: "Win value +0.20", "On this hero +0.23", "Rounds left +0.10", "Uses up Extra Spirit -0.16", "Bonus, average of 4 tier 1 active items +0.03", "Pick value 0.00", "Behind on win value". Call: "take Spiritual Overflow".

The four items of that pool: Grit, Rusted Barrel, Healing Rite, Golden Goose Egg (the tier 1 active items of `vendor/app/public/data/items.json` that pass `draftable`, `src/draft/core/items.ts:7`).

## Where the name is lost

At the read in the game, in the 0.4.0 build. Nothing downstream lost it.

- Draft 9 is `logs/console-2026-12-08-0254.log`, mod draft 29, mod 0.4.0. Its three `SBH draft` lines carry `{"name":"Boundless Spirit","enhanced":false,"bonus":[{"name":"","active":true}]}`. There is no `bonustip` or `bonusask` line.
- Builds before 0.5.5 (commit 5b124eb, Dec 8) had no ask of the bonus picture: the name came only from a hover of the picture. The user hovered the card, and `SBH name` named only "Boundless Spirit".
- He took Spiritual Overflow, so no later owned list shows the bonus.
- The parser and the replay pass the empty name through; the page drops empty names (`scripts/report/loop-end.ts:113-114`, `.filter((x) => x)`; `scripts/report/judged-drafts.ts:165` does the same for the text capture).

The name of draft 9's bonus cannot be recovered: no line of the log holds it.

## The read in the game

`src/draft/panorama/bonus-tooltip.ts`:
- Two routes fill `bonusTips`: `watchBonusTip` (:17-33) reads the tooltip while the user hovers a card with `hasBonus1`; `askBonus` / `askStep` (:62-99) sends `DispatchPanelEvent onmouseover` to `BonusItemN`.
- `bonusRead` (:101-108) returns `name: ''` for a picture not yet named.
- The ask does not start while a card is revealing, while a tooltip is open, within 450 ms of the last ask, or when `find(card, 'BonusItemN')` fails (:92).
- An ask ends with no name on "event refused" (:66), "new set" (:63), or after 400 ms with "no tooltip" or "tooltip named X" (when `bonusFromTip` rejects the name: not draftable, one of the three cards, or owned).
- At most 6 tries a picture (`ASK_TRIES`).
- When a name is read it is in the `SBH draft` line at `cards[i].bonus[j].name`; builds from 0.5.5 also log `SBH bonustip {draft,slot,name}` and `SBH bonusask {...,name,why}`.

## Where the average text is made

- `src/draft/core/card-value.ts:56` (`bonusPart`): `Bonus, average of ${values.length} tier ${used.item_tier}${active.length ? ' active' : ''} items`. A named bonus gets `Bonus ${named.name}` at :50. The used-up row is :73: `Uses up ${part.name}${partCard.enhanced ? ' (enhanced)' : ''}`.
- The rule call has a second copy in `src/draft/core/bonus-value.ts`: :60 the average label, :67 `Uses up ...`, :24 `Bonus not counted, replaced item not identified`. It lists the candidates by name when there are at most `BONUS_NAMED_MAX` = 6 (:6, :63-65), shown as `With <name> <score>` (`rule.ts:103`), plus `Hover the bonus picture to count the exact item` (`rule.ts:102`).
- The in-game hover box prints the same `CardValue` rows through `plate-text.ts:13`. Not read: "Uses up Extra Spirit -0.16" and "Bonus, average of N tier T [active ]items +x.xx". Read: "Bonus <item name> +x.xx". The plate title in game carries no bonus name; the player sees the game's own bonus picture.

## How often the name is read

Logged sets with a bonus card, by file and draft number over all `SBH draft` lines: 52 sets, name read in 27, not read in 25.

| Build | Read | Not read |
|---|---|---|
| 0.4.0 | 0 | 10 |
| 0.5.1 | 0 | 7 |
| 0.5.5 to 0.5.15 | 27 | 8 |
| of which 0.5.8 | 8 | 6 |
| of which 0.5.13 | 3 | 1 |
| of which 0.5.14 | 2 | 1 |

This differs from `bonus-value-and-replay-repair-0517.md` (56 sets, read on 4 of 58 cards), which counted differently.

Replay sets carry the bonus item's id where the repair recovered the main item (`s.bonus`, `repair.ts:84`; `sets.ts:96,127-131`): drafts.jsonl.gz 13,358 of 127,809 sets, drafts-fresh 1,195 of 11,154, drafts-new 2,983 of 28,429. Page draft 12 ("Indomitable, comes with the bonus item Swift Striker") is one.

On the 0.5.19 page two bonuses have no name: draft 9 (Boundless Spirit) and draft 2 (Spirit Rend). The next page's Infernus drafts under today's order (log drafts 31 to 40) have two more: draft 33 (Swift Striker) and draft 35 (Titanic Magazine).

## Is the bonus fixed by game data

No. `extracted/vdata/scripts/generic_data.vdata` has tier buckets, rare and enhanced chances and draft rounds, and no bonus or replacement key; only `citadel_item_draft_option.xml` names `BonusItem1/2`. Replays show it varies per deal. The bonus is one item of the used-up part's tier, and the card shows only whether it is active.

## Ways to show an unread bonus

| Approach | Page | Game | Needs | Limits |
|---|---|---|---|---|
| 1. List the possible items by name ("Bonus, one of Grit, Rusted Barrel, Healing Rite, Golden Goose Egg, average +0.03") | yes | yes | `bonusPart` returns the pool names; `plate-text.ts` and `loop-end.ts` print them; golden and yardstick rerun (box text changes, calls do not) | still not the actual item; a pool not marked active can be long |
| 2. The name from another log line | only when the card was picked | no | the next draft's `owned` list after the pick | draft 9 was not picked |
| 3. Leave logged sets with an unread bonus off the page | yes | no | a filter in `freshPage` | hides 25 of 52 logged bonus sets, all 17 of 0.4.0 and 0.5.1 |
| 4. Fix the read so the name is always logged | future logs | yes | the read still misses 8 of 35 since 0.5.5; untried: the `BonusItemN` Image source (`code-findings.md:9`); needs testing in the game by the user | cannot fix old logs |

Ranked first: approach 1 on the page and in the game, because draft 9's name can be recovered from nothing and the candidate list already exists in `bonus-value.ts`.

## GitHub: where the issue goes

Researched Dec 16, 2026, 4:53 PM ET.

- The only remote is origin = https://github.com/Gidntsquia/deadlock-street-brawl-helper, public, issues and wiki on, default branch `main`. Remote heads: `main` (d3e8eeb, "0.5.16 table") and `electron-app`.
- There is no local `main`. Local `master` (d971812, 0.5.19) has no upstream and is 10 commits ahead of origin/main, so 0.5.17 to 0.5.19 are not on GitHub.
- `gh` is installed and logged in as Gidntsquia (scopes gist, read:org, repo, workflow).
- The repository has no issues, open or closed, only GitHub's 10 default labels and no milestones.
- Neither the wiki nor the repo's docs keep a known-issues or before-release list. The bonus-read limit is already described in `/home/jaxon/files/dsbh-wiki/Mod-What-A-Script-Can-Read.md:17,32` (the bonus is only a picture, named by its tooltip while the cursor is on it) and `Mod-How-It-Works.md:87` (the `Bonus` row uses the tier average when the name is not shown). `Mod-Confirmed-In-Game.md:36`: Headshot Booster was once read without moving the mouse, in 139 ms.
- Ranked first: a GitHub issue on Gidntsquia/deadlock-street-brawl-helper labelled `enhancement`, no milestone, its body summarising this file's facts (`plans/` is gitignored, so a link to this file would lead nowhere).

## Earlier practices that apply

1. Value the card as bonus less used-up part, with the average of the part's tier while the bonus is unread (`bonus-value-and-replay-repair-0517.md`, "Answer A").
2. Accept a tooltip name only when it is draftable, not one of the three cards and not owned (`bonusFromTip`).
3. Do not count the bonus when the replaced item has no name (`bonusCounted`).
4. A replay slot holds the bonus id, so replay sets show the real name (`replay-low-card-0517.md`).
5. Earlier reads that got nothing: classes, `{s:bonus_mod_name_N}`, itemname. Never tried: the Image source (`code-findings.md`).
6. One copy of logic: the tier-average bonus exists twice (`card-value.ts:56`, `bonus-value.ts:60`), so a candidate list belongs in one module.
7. A game-behaviour reason goes in `Code-Notes-src.md` in the same change.
