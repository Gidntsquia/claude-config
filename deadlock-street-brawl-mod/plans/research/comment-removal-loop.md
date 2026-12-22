# Removing every comment after the code judge loop passed

Answers: what the locked judge prompt and Wanted text say about comments, which loop fixes were comments, can the passed loop judge again, how to prove a comment-only change, how to redo the phone pages, is the new build installed.

Researched 2026-12-14, 8:36 to 8:37 PM ET, at HEAD 5872b4b.

## What the locked judge text says about comments

- `plans/loop/judge_prompt.txt:11`: "It shows how much commenting, checking and structure working code of this kind carries: a habit the reference shares is not by itself a sign of unreviewed AI output."
- `plans/loop/judge_prompt.txt:25` lists as majors "a comment about a version, a rule-set number, a plan step or how the code used to behave; a comment that narrates what the next line plainly does; a docstring on a trivial helper"; "a bare number" is minor.
- `plans/loop/filter_prompt.txt:25` confirms the same list.
- Wanted, `plans/archive/PLAN-2026-12-14-refactor-only-overhaul.md:87`: "comments give the reason (a constraint, a workaround, where a number comes from), and no comment repeats what the code below it says"; `:94` "no name, header or comment carries a version..."; `:95` "a number's comment gives its reason in one line, not a history of tuning".
- The same plan's `:54` (a user requirement): "comments that remain give a reason in one or two lines"; `:62` asks AGENTS.md for "comments give reasons".
- No line forbids zero comments. `:87` and `:95` expect reasons to be written down, and judges confirmed "no reason given" as a major before.

## Loop fixes that were comments

- 220 of 487 confirmed-major rows in `plans/loop/faults.tsv` mention comment, docstring, reason or why (loose keyword match).
- 3 of the 8 kept loop commits rest mainly on a comment: cf834dc (six stale comments rewritten, a stranded docstring, number comments in call.ts, fitted.ts, scoring.ts and others), 6e98a21 (hud.ts, panel.ts: the round label's reason), 5872b4b (panel.ts `hudPanel` "says why a missing one is looked for again", on top of the docstring grounding `cursor()`'s two-shape `$.MousePosition` read).
- Candidates fixed by a comment but not kept: 41b9a67, b086842 (SLOW_STEP_MS), 36ed71e (IMBUE_MIN_MATCHES), d0e7795, 4e981ab, 18db268.

## State of the loop

- `plans/loop/state.json` `passed`: sha 5872b4b, score 0, 5:13 PM ET Dec 14, round 11. Confirm run 4 ok; refs passed 3/3, wrongs failed 3/3.
- `limit.txt` 143203 s from the 1:41 AM Dec 13 start: ran out about 5:28 PM ET Dec 14.
- Any new `judge.py round`, `cand` or `baseline` answers "passed: kept best 5872b4b score 0 ...; nothing is left to run" (`judge-loop.py:787-788`, `:848-849`). Judging again needs a fresh loop folder with a new baseline, start and limit.

## Anchors and reference

- `plans/loop/anchors/`: ref-imba, ref-valve, wrong-head, wrong-offsubject, wrong-planted.
- Both reference anchors carry comments: `ref-imba/selection/hero_selection.js` 53 comment lines in 1,133; `ref-valve/progress/citadel_db_post_game_progress_ranked.js` 32 in 554. The References file has 32 whole-line comments in 553 lines.
- Today's `src/` non-test files: 534 comment lines in 4,074; `scripts/`: 855.

## Phone pages

No exact command is recorded (`plans/WORKER_NOTES.md:1045`, `:1060`). Inferred from `~/.claude/local-tools/phone-shot.sh <out-base> text|html|md <file>` (writes `<out-base>-pN.png` and `<out-base>.cuts.json`):

- `phone-shot.sh plans/phone/02-call text src/draft/call.ts`; the same for `hud.ts` (03-hud) and `step.ts` (04-step)
- `phone-shot.sh plans/phone/01-then-now html plans/loop/then-now.html` after `python3 plans/loop/then-now.py <sha> <result.json>`
- `phone-shot.sh plans/phone/05-match md plans/ev9/match.md`

## The match

- `plans/ev9/match.md`: build 0.5.15 from 5872b4b made 5:03 PM ET; newest game log 11:11 AM ET; no match on the new build logged.
- Game log: `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log`.
- Installed `addons/pak06_dir.vpk`: 7,547,201 bytes, Dec 12 10:25 PM ET. It is not the new build (`build/pak06_dir.vpk` 7,522,700 bytes) and not 0.5.14 (7,542,120).

## Comment rules stated elsewhere

- `AGENTS.md` Code policy: "Comments say what code does today and why. No version history, rule numbers or plan tags in comments or identifiers".
- `scripts/tells.ts`: count (2) fails a file whose comment lines exceed 25% of its code (`COMMENT_SHARE`); count (3) version, `rules N`, `(R\d+)` comments; count (24) banners and emoji.
- `.oxlintrc.json`: none (`max-lines-per-function` with `skipComments: true`). `plans/loop/guard.sh`: none of its own. Wiki clone `../dsbh-wiki`: none.
- `scripts/draft-build.ts:22`, `:27`: esbuild `legalComments: 'none'`; the shipped bundle already carries no comments.
- No directive comments (`@ts-expect-error`, `oxlint-disable`, `__PURE__`, `/// <reference`) in `src/` or `scripts/`.

## File lengths

All within limits; longest `scripts/train/drafts-fetch.ts` 472 of 500, `src/draft/__tests__/hero-letters.test.ts` 398 of 400.

## Practices that apply

- Proof of no behaviour change: archived plan `:41`, "Comment-only edits leave the bundle byte-identical with `SBH_STAMP` fixed". So: byte-identical bundle and vpk with the stamp fixed, plus `npm run check`, tells, yardstick (0 changed), `golden --diff` on all 21 logs. A byte-identical vpk means a match on 5872b4b's build also covers the new commit.
- One change per commit: comment removal alone, with the Prettier pass in the same commit.
- Frozen prompts: `judge_prompt.txt`, `filter_prompt.txt` and Wanted are not reworded to suit the change.
- The phone read of `call.ts`, `hud.ts`, `step.ts` is redone from the new commit; the pages on disk show commented code.
- Do not apply: round caps, best-so-far, carried verdicts (all 28 pieces change, so any judging is a whole one).

## What to do with the passed loop

| Option | Cost | Note |
|---|---|---|
| 1. Leave the PASS as the record of commented 5872b4b | 0 min, $0 | The record describes code that is no longer HEAD |
| 2. Judge the comment-free code once with the locked prompt, report a score | about 13 min, $19.49 to $19.71 with anchors (confirm runs 2 and 4 in `times.jsonl`); $11 to $13 without | Needs a separate loop folder. One judging is noisy |
| 3. New Wanted that asks for no comments | about $50 to $70, 1 to 2 h | Both reference anchors carry comments, so new anchors, check, baseline, rounds, confirmation |

What the locked prompt would likely fault in comment-free code: reads and numbers that lose their reason. Earlier confirmed majors of this kind: `cursor()`'s two-shape read, `heroIdOf`'s two reads "with no reason given", "an unexplained `out.size < 20` cap", `hudPanel`'s second look-up, `roundText`'s labels, IMBUE_MIN_MATCHES, SLOW_STEP_MS, the 0.2 weight.
