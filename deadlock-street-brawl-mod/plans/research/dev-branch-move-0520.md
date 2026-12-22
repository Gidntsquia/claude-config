# Moving the loop and review tools from main to a dev branch

Answers: which loop and review scripts and data files can leave main for a dev branch, who reads each, which small edits free the rest, which package.json scripts, AGENTS.md lines and wiki sections go with them.

Researched 2026-12-16, 6:50-6:51 PM ET.

## Who reads each candidate

- `scripts/train/named.ts`: `package.json:37` `named`, `loop-end.ts:5`, `fresh-page.ts:8`. Only reader of `data/named-calls.json`.
- `scripts/train/loop-score.ts`: only `package.json:25` `loop:score`. Only importer of `sets.ts` `fitOf`.
- `scripts/train/loop-stats.ts`: `loop-score.ts:10`, `loop-stats.test.ts:3`, and `scripts/train/fit-tables.ts:11` (`clusterRate`, used by `npm run qualifying`).
- `scripts/train/calls-proof.ts`: `package.json:26` `calls:proof`, `fresh-page.ts:7`. With `judged-drafts.ts` the only importer of `sets.ts` `proofKey`.
- `scripts/train/proof-stats.ts`: `calls-proof.ts:13`, `loop-score.ts:11`, `proof-text.ts:3`, `fresh-page.ts:9`, `proof-stats.test.ts:3`.
- `scripts/train/proof-text.ts`: `calls-proof.ts:12`; its `table` (line 56) is also imported by `scripts/report/differing.ts:5` and `scripts/train/rounds/report.ts:13`.
- `scripts/report/loop-end.ts`: only `package.json:38` `loop:end`. Reads `plans/loop` (line 11) and `report/calls-proof.md` (line 13).
- `scripts/report/fresh-page.ts`: only `loop-end.ts:7`. Only reader and writer of `data/shown-sets.json`.
- `scripts/report/judged-drafts.ts`: only `fresh-page.ts:12`. Only outside importer of `sets.ts` `cardKey` and `NEW`.
- `data/calls-before.json` (971 KB): `calls-proof.ts:19`, `fresh-page.ts:21`, `scripts/report/differing.ts:10`. `differing()` is called by `markdown.ts:312` (`npm run report`) and `rounds/report.ts:192` (`npm run win:report`).
- `data/old-log-calls.json`: `choices.ts:92` `oldCalls()`, called by `replay.ts:64` (golden, report, yardstick). Stays.
- `data/yardstick.json`, `yardstick-sample.json`, `test-matches.json`, `model-eval.json`, `constant-sources.json`: each has a reader that stays. Stay.
- `data/model-check.json` (365 bytes): no reader.
- `golden.ts`, `yardstick.ts`, `scripts/check/constants.ts` and the build depend on no candidate.

## What moves and what frees the rest

Moves as it is: `scripts/train/named.ts`, `loop-score.ts`, `calls-proof.ts`, `proof-stats.ts`; `scripts/report/loop-end.ts`, `fresh-page.ts`, `judged-drafts.ts`; `scripts/train/__tests__/proof-stats.test.ts`; `data/named-calls.json`, `data/shown-sets.json`.

Three small edits free three more:
- `clusterRate` and `Rate` move into `fit-tables.ts` with their tests; then `loop-stats.ts` and `loop-stats.test.ts` move.
- `table` moves out of `proof-text.ts` to the file that keeps using it; then `proof-text.ts` moves.
- The differing-calls section leaves `markdown.ts:312` and `rounds/report.ts:192-205` and `differing.ts` is deleted; then `data/calls-before.json` moves. With `differing.ts` gone, `table`'s one user on main is `rounds/report.ts`.

For knip: `sets.ts` `proofKey`, `NEW`, `fitOf` and `cardKey` lose their outside users (un-export, or delete where the file does not use them itself).

Unverified: who rewrites `data/calls-before.json` at a release (no producer found; `calls-proof.ts` or a scratch script). It leaves main either way.

Unverified: how many of the 3 `loop-stats.test` tests cover `clusterRate`.

## Version tags and one-user wording in files that stay

- `markdown.ts:233-252` `replayMd` (called only by `reportMd`, `markdown.ts:312`) writes the high-elo screens, then four old-build sections from `old-log-calls.json`: the 0.5.8 and 0.5.7 as-played tables and the `PRISM_DRAFT` and `WITCHMAIL_DRAFT` drafts (`markdown.ts:24-25`). Deleting the four changes no section about the current build; `asPlayed`, `asPlayedMd`, `draftMd` in `choices.ts` then have no user and go. `choices.ts:174` ("data of 0.5.15") is inside `asPlayedMd`.
- More version headings in `marksMd`: `markdown.ts:243` `'## 0.5.0'`, `:254` "Infernus tier 4 ... (0.4.0) ... 0.5.2".
- `boxes-page.ts:186` `'boxes-0514'` is the CLI's default output folder; line 185's usage string gives the wrong path `scripts/boxes-page.ts`.
- `markdown.ts:200-204` `highElo` adds the drafts of `plans/console-2026-12-09-1031.log` (`high-elo.ts:5` `PLAN_DRAFTS`) only when `logs/` lacks that log; `withNamedLog` (`choices.ts:107`) is used only there; `PLAN_DRAFTS` is also in `high-elo.test.ts:5, 34, 41`.
- "the user" / "your logs" appear only in `fresh-page.ts` and `judged-drafts.ts`, which move.

## What changes on main with the move

- `package.json`: `loop:score`, `calls:proof`, `named`, `loop:end` go. `knip.json` uses folder wildcards and needs no change.
- AGENTS.md: lines 25, 27, 28, 29, 33, 34 go; 31 (`win:report`) is reworded; Layout lines 53 and 55 are trimmed.
- Wiki `Code-Notes-scripts-train.md`: sections at lines 33 (`calls-proof.ts`), 72 (`loop-score.ts`), 82 (`loop-stats.ts`), 88 (`named.ts`), 92 (`proof-stats.ts`), 99 (`proof-text.ts`). `Code-Notes-scripts.md`: sections at 197 (`judged-drafts.ts`) and 215 (`loop-end.ts`, with the `fresh-page.ts` and `SHOWN_SETS` bullets at 219-222); bullets 179, 190, 231-232, 237 follow the cleanup above.
- Tests: 139 less 4 (`proof-stats`) less the `loop-stats` tests that do not follow `clusterRate` (at most 3).
