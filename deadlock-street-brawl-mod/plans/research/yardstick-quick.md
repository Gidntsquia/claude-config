# Quick yardstick (researched 2026-12-12, about 11:05 PM ET)

Answers: Why does the yardstick take 13 minutes, how to get a representative sample under a minute, what a sample can detect, which yardstick parts are history, can a sample be committed.

## What the full run does

- `main` (`scripts/train/yardstick.ts:875-1029`) loads game facts from `vendor/app`, the old-window and fresh drafts, and `build/train/fit-0510.json`; writes `data/fit-0510.json` and deletes it unless the verdict ships it; forks `SBH_WORKERS` (3) processes that make, per Test set, the rules 8 call, the port call and the rules 14 call with 600 deals (`modCallsHere`, 810-826); then `yardstick()` (532-763) scores random, 0.5.8, 0.5.9, refit, logit, trees, offline logit, 3 learning-curve fits and the shuffled fits, runs a 200-resample bootstrap, the verdict, covered sets and per hero, and writes `data/yardstick.json`.
- Counts: frozen Test 12,038 sets / 368 matches; fresh 6,181 sets / 156 matches (18,219 Test sets); Fit 1,476 matches, 63,075 sets.
- Inputs on disk: `build/train/drafts.jsonl.gz` 6,276,471 B, `drafts-fresh.jsonl.gz` 544,695 B, `fit-0510.json` 6,288,814 B (all gitignored). Committed: `data/fit-059.json`, `data/test-matches.json`, `data/model.json`, `data/fit-0510.json` (87,029 B).

## Where the 13 minutes go

- Almost all of it is the mod's calls. Probe, warm, 200 frozen sets, one core: rules 8 call 29.4 ms, rules 13 on top 9.7 ms, rules 14 with 600 deals 76.1 ms: about 115 ms per set. 18,219 sets x about 130 ms / 3 processes is about 13 min.
- Fixed costs: tsx start plus `fullData` about 2.7 s; `rowsOf` over 2,000 matches 2.4 s.
- Bootstrap, curve, shuffled fits, trees and per hero are arithmetic on precomputed utilities: seconds (estimated, not logged separately).
- Recorded runs: 746 s to 1,804 s (`plans/checks/yardstick-*.log`), `plans/WORKER_NOTES.md:863-867`.

## Who reads the yardstick

- `scripts/report.ts:590` (`readYardstick`) to `highEloScreens` in `scripts/report-drafts.ts`: `frozen`/`fresh`/`covered` rows, `verdict`, `curve`, `shuffled`, `perHero`, `facts`, `port`, `ship`, `display.rows`, `unread`, `firstTest`, `made`.
- Tests read the committed `data/yardstick.json`: `src/draft/__tests__/v0512.test.ts:413`, `v0513.test.ts:335`, `v0514.test.ts:228` (`rules14.*`, `display.*`, `ship`, set counts). `scripts/__tests__/yardstick.test.ts` (331 lines) runs `yardstick()` on synthetic matches.
- Exports `rowsOf`, `tokensOf`, `cardKey`, `splitAt`, `readDrafts`, `gameFactsOf`, `readsOf`, `rng` are imported by `qualifying.ts`, `fit059.ts`, `fit0510.ts`, `drafts-fetch.ts`, `drafts-read.ts` and four test files.
- `npm run check` and CI do not run the yardstick. It runs "on every change" because each version's plan made it a done-check and the v0512 to v0514 tests assert fields only a full run writes.

## History parts of yardstick.ts

About 450 of 1,036 lines only compare old builds or old releases:

- verdict, candidate, vpk-cap room: 23-25, 359-370, 659-689, 891-893, 967, 971-973 (about 55)
- comparators (random, 0.5.8, 0.5.9, refit, trees, offline) and gaps: 311-347, 466, 471-481, 505-530, 895-946 (about 115)
- shuffled fits: 349-358, 704-742, 1027-1028 (51)
- learning curve: 299-306, 690-695, 989 (15)
- covered sets and per hero: 290-298, 463-465, 483-495, 657-658, 696-703 (35)
- one-time release checks for 0.5.11 to 0.5.14 (signs, letters, tier rows, rules 14 vs 13, ship, port): 396-461, 544-587, 606-641, 954-966, 990-1026, 819-822 (about 200)

Core kept (about 250 lines): `rowsOf`, `tokensOf` 63-125, `splitAt`, `cardKey`, `statsOf` 149-168, `rng`, `bootstrap` 170-232, `firstOf` to `scoredOf` 234-276, `readDrafts`/`frozenOf`/`gameFactsOf` 765-799, worker pool 827-872.

Strictly nothing is dead: every part feeds a report screen. A shrink drops the matching history screens in `report-drafts.ts` (about 120 of 343 lines) and the v0512 to v0514 full-run assertions.

## What a sample can detect

- Full run: Y1 70.34, SE 0.42 (frozen, 12,038 sets); 71.43, SE 0.62 (fresh, 6,181).
- Binomial Y1 SE at p = 0.703: n=50 6.5 points, 100 4.6, 200 3.2, 300 2.6.
- Y2 SE at n=300 is about 6.1 points: useless in a sample.
- A 300-set sample sees Y1 shifts of 3 points or more (paired against stored calls). It cannot see the 0.5 to 1 point steps recent releases made.

## Test-set strata

18,219 sets: 44 heroes, 93 to 1,189 sets each (median 329). Rounds 1 to 5: 840, 5,348, 5,402, 4,179, 2,450. Choices 1 to 3: 1,086, 8,444, 8,689. No Test set is a re-roll. A stratified 300 is about 7 per hero, rounds in proportion.

## Committing a sample

- Raw draft lines carry `acc`, `badge`, `games`, `wins`, `earlier` (`scripts/train/drafts.ts:396-486`): not committable.
- A `SetRow`/`Reads` row holds match id, player index, hero, enemies, owned items, ability tokens, cards, kept card, won: no account id, nothing of Valve's. Precedent: `scripts/__tests__/fixtures/match-149525546.json`.
- Size as compact JSON: 100 rows 47,761 B, 300 rows 141,402 B. Game facts come from committed `vendor/app`, so a committed sample needs no `build/` file.

## Approaches for a yardstick under one minute

1. Fixed stratified 300 with all comparators: 45-50 s on one process, needs gitignored `build/train/fit-0510.json`, comparisons are noise at this size.
2. Same sample, shipped call only: 300 x 115 ms is about 35 s plus 4 s start.
3. Exact regression check against stored expected calls (take, tie, re-roll, plate scores to the cent): same cost as 2; catches every changed call on the sample with no noise; cannot say better or worse.
4. Cache keyed by a hash of `core.ts` and data: saves nothing on the runs that matter.

Recommended: 2 and 3 together: 300 rows with the stored call per row, printing Y1 with binomial SE and the count of changed calls; about 15-40 s from committed files.

## Split between quick and full

- Full only: bootstrap SEs, verdict, comparator rows, covered sets, per hero, learning curve, shuffled fits, trees, fresh-window judgement, writing `data/yardstick.json`.
- Quick: prints sets and heroes, Y1 and either-card with binomial SE, the last full run's Y1, the number of sets whose take, tie, re-roll or plates differ from the stored calls (first few listed), elapsed seconds; writes nothing without `--update`.
- Names proposed: `npm run yardstick` quick, `npm run yardstick:full` today's run, `yardstick:sample` draws the sample from `build/train` once per major release.
- In `npm run check`: only with the sample committed; a 100-row exact-call `node:test` test is about 12 s.

## How far the files can shrink

- Proposed: `yardstick.ts` about 250 lines, `yardstick-quick.ts` about 80, `yardstick-sample.ts` about 60, `data/yardstick-sample.json` about 150 KB, `yardstick.test.ts` about 200. About 1,036 to 390 lines over three files.
- `port.ts`, `fit059.ts`, `fit0510.ts`, `qualifying.ts`, `trees.py` are imported elsewhere and stay.
- `measure.ts` (918), `heldout.ts` (229), `approach*.ts` (about 360), `merge.ts` (81) are 0.5.0 to 0.5.8 history outside the yardstick's import tree.
- `report-05.ts`, `report-057.ts` serve log replays and stay.
