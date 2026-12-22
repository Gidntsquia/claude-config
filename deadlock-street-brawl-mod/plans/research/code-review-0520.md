# Code review at 0.5.20: what still reads as AI made

Answers: which 15 spots in the code and repo still read as vibe coded at 0.5.20, which earlier cleanup proposals are done or reversed, how to run a second review that means something, whether loop tools belong on main.

Researched 2026-12-16, 6:31-6:32 PM ET.

## Earlier proposals against today's tree

- Done: the folder layout; the old-rules replay deleted; knip, jscpd, `import/no-cycle`, `max-lines-per-function` 80 in `npm run check`; `judge-capture.ts` gone; most tests named per module.
- Not done: AGENTS.md is 77 lines of layout and call detail, no ARCHITECTURE.md; commit subjects long (median 103 characters, max 233 over the last 40); 12 local `loop/r*-c*` branches; no floor on file size; topic-named tests (`scripts/train/__tests__/drafts.test.ts`, `rounds/__tests__/rounds.test.ts`).
- Reversed: version tags are back in scripts (`scripts/report/markdown.ts:233-252` with `'## 0.5.8: calls as played, 0.5.7 and 0.5.8 side by side'`, `PRISM_DRAFT`, `WITCHMAIL_DRAFT`; `scripts/report/boxes-page.ts:186` `'boxes-0514'`; `scripts/report/choices.ts:174` "data of 0.5.15").

## The tree today

- `src/` 36 files, 4,047 lines; `scripts/` 73 files, 10,241 lines; tests 28 files, 2,774 lines, 139 tests.
- `.oxlintrc.json`: max-depth 4, max-params 5, max-lines-per-function 80, complexity 15, max-lines 500, no-cycle, no-explicit-any, no-non-null-assertion. tells 0, knip 0, jscpd 0, CI green on db9e7a1.
- Growth since the refactor (3b46202): `call.ts` +242, `win-table.ts` +144, `card-value.ts` +77, `win-se.ts` +68; scripts `rounds/fit.ts` +363, `proof-text.ts` +240, `loop-score.ts` +231, `calls-proof.ts` +225, `judged-drafts.ts` +221, `fresh-page.ts` +171, `loop-end.ts` +128.
- Tests pinning a computed number: `call.test.ts:58, 204, 207, 291`, `fit-table.test.ts:23`, `fit.test.ts:137`, `drafts.test.ts:169`. No panorama module runs in any check.

## What a visitor sees first

- Commits: 144 on main; 21 of the last 40 subjects mention loop, candidate or judge ("Loop round 1 candidate 1: …", "0.5.20 first attempt: …"); 27 of 40 carry Co-Authored-By.
- Branches on origin: `main` and `electron-app` only. Local `master` equals `origin/main`.
- `data/` names that speak of the workflow: `named-calls.json`, `shown-sets.json`, `calls-before.json` (971 KB), `old-log-calls.json` (251 KB), `yardstick*.json`, `model-check.json`, `model-eval.json`.
- `package.json`: 34 scripts, among them `loop:score`, `loop:end`, `named`, `calls:proof`, three `yardstick*`; naming mixed (`fetch-imbue` beside `log:watch`).
- Personal and workflow strings: `fresh-page.ts:105-106` hard-codes `'Infernus'`, `'drafts of your logs'`, `'Kelvin'`; `judged-drafts.ts:52-54` "the user's own draft"; `loop-end.ts:80` "The user re-rolled", `:96` "No page, zip or tag was made". `loop-end.ts:11` and `markdown.ts:200` read the gitignored `plans/` folder.

## The 15 findings, worst first

Code:
1. Cryptic names across modules: `WinSet {t, r, values}`, `Held {u, near}`, parameters `s`, `m`, `at` (`call.ts:22-40, 99-100, 204`); fields `x`, `w` (`fit-table.ts:15, 87`), `q`, `s` (`sequence-model.ts:5-6`), `i` (`slot-names.ts:5`). Fix: whole-word names.
2. Leftover display-mode fields: `Plate` carries `general`, `heroTier`, `look:'plain'`, `model`, and `box` beside `rows` (`types.ts:83-91`); `call.ts:116-129` fills both; `plate-text.ts:30` branches on `p.box`. Fix: one field for hover lines, the dead mode out.
3. A bare `+ 0` to clear negative zero (`plate-text.ts:7, 8, 17, 47`). Fix: one named helper.
4. Two signed-number formatters: `points` with a Unicode minus (`plate-text.ts:33`) beside `formatSigned`. Fix: one.
5. Fallbacks inside the pure core: `?? 0`, `?? []` on a typed table (`call.ts:75-77`), `r.rerolls ?? 1` (`call.ts:210`); 90 `??` in `src/`. Fix: validate at the read, drop them inside.
6. The unpaired `cardsOf` path (`fit-table.ts:19-21, 69`) while the shipped table is paired; `PAIRED_FIT_INPUTS = FIT_INPUTS + 2 + CHOICES.length + 2` (`fit-table.ts:10`). Fix: delete the path if training no longer uses it; name the sum's parts.
7. 24 `as` casts in `src/` (`call.ts:114, 117`, `card-value.ts:50`, `fit-table.ts:123, 143`). Fix: narrow by type.
8. The plate's own strings matched back by regex: `CLOSE_NOTE` (`call.ts:12, 117`) against `LEAD_NOTE` (`plate-text.ts:27`); trivial constants `PAIR = 2`, `LAST_SET = 3` (`call.ts:19-20`). Fix: keep notes as data.
9. Version tags back in scripts (see above). Fix: rename or delete.
10. A report writes a committed data file: `fresh-page.ts:165` rewrites `data/shown-sets.json`; `calls-before.json` is read twice (`fresh-page.ts:60, 118`). Fix: the shown-set log moves to `build/`.

Repo level:
11. Commit subjects ("Loop round 1 candidate 1", "first attempt", median 103 characters). Fix: short imperative subjects from now on; pushed history stays.
12. Single-user workflow tools on `main`. Fix: off `main`, see the options below.
13. Workflow data files in `data/`. Fix: move with the tools.
14. AGENTS.md is 77 lines of loop, held-out and named-call process. Fix: commands and crash rules only; a short ARCHITECTURE.md.
15. 34 npm scripts, mixed naming. Fix: group them, drop the loop scripts.

First to fix: 1, 2, 3, 9, 12; a reviewer opening `call.ts` or the file list meets them at once.

## How to run the review

- The per-file LLM judge passed before and the result still read as AI made: it saw no names across files, no tree, no history. Last run: $269.89, about $25 and 12 launches a round, passed in round 11, 28 `src/draft` modules one at a time. Its prompts are in `plans/archive/loop-2026-12-14/judge_prompt.txt` and `plans/archive/loop-0518/judge_prompt.txt`; the Wanted text in `code-judge-sources.md`, "Final Wanted text".
- A whole-repo judge: about $5-15 a run, lenient.
- Lint and counts already sit at 0 and cannot see findings 1-15.
- Ranked first: a visitor-style read by one fresh session given the tree, the commit log and the cross-file types, of what a visitor opens first (README, package.json, AGENTS.md, the file tree, `git log`, `main.ts`, `draft-screen.ts`, `call.ts`, `types.ts`, `plate-text.ts`, `scripts/build/main.ts`, one test), file:line for each finding, 3 planted faults as a test of the reader, then the user reading a one-page tour.

## Practices: keep, add, reconsider

- Keep: pin behaviour before edits (golden, yardstick); delete first; no version or plan tags; knip, jscpd, no-cycle, size caps; validate only at boundaries; do not fix every finding.
- Add: short imperative commits; AGENTS.md cut down, an ARCHITECTURE.md.
- Reconsider: zero comments. Every source read (Anthropic's "match its comment density", Ousterhout, Google) treats a few why-comments as normal, and no measured human repo has none; `+ 0`, seed factors 131 and 17, and `0.074` with no reason beside them can read as stripped. This reverses the user's Dec 14 "All out". Sources: `comment-removal-evidence.md`; `terminal-pet/plans/research/human-made-code-standard.md`, "Does removing every comment help".

## Loop tools on main: the options

Reference repos split by what they deliver: dota-data keeps its extract-and-build pipeline in the repo; ModDota's template keeps three small scripts; none carries an agent loop, held-out sets or shown sets.

1. Keep everything on `main`: breaks nothing, leaves findings 12-15 in view.
2. Keep the pipeline that makes the shipped tables (`rounds/`, `replays/`, `fit-tables`, `duel-values`, `ability-orders`, `yardstick`, `golden`) on `main`; move the loop and review tools (`named.ts`, `loop-score`, `loop-stats`, `loop-end`, `fresh-page`, `judged-drafts`, `calls-proof`, `proof-*`, `data/named-calls`, `shown-sets`, `calls-before`) to a `dev` branch or a private repo. Breaks: the AGENTS.md commands, knip entry globs, `loop-stats.test` and `proof-stats.test`, `loop-end`'s import of `fresh-page`. The judged loop on calls would then run from that branch. Ranked first.
3. Remove all training from `main`: breaks the reproducibility of `data/*.json`, which GameBanana's open-source ask (R-DL.872) is better served by keeping.
