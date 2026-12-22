# What each check tells per minute, and a loop score that costs minutes

Answers: how long each check and yardstick takes and what it can detect, where the 7 minutes of yardstick:full and calls:proof go, what can be cached across candidates, which checks belong in a loop, per kept candidate or once at the end.

Researched Dec 15, 5:27 to 5:42 PM ET, 4 cores, game closed. Probe script: `/tmp/claude-1000/s/594668230499/scratchpad/probe.mts` (may be gone after a reboot).

## Time and what it tells

| Check | Time | What it tells about a candidate model |
| --- | --- | --- |
| `npm run check` | 58 s (tsc 9.9, tsc src 8.3, oxlint 2.8, prettier 14.2, tells 3.1, knip 2.3, jscpd 0.5, tests 16.5) | Broken code. Nothing about agreement. |
| `npm run golden -- --diff` | 95 s | Exits 1 on any changed call. Only "something changed"; every real candidate trips it. |
| `npm run yardstick` | 19 s | Exits 1 on any changed call. Y1 SE 2.6: sees 5 points or more. |
| `npm run yardstick:full` | about 7 min | Unpaired Y1, needs about 1.2 (frozen) or 1.7 (fresh) points to show. Rewrites tracked `data/yardstick.json`. |
| `npm run calls:proof` | about 7 min | Before and after with unpaired SEs. The only check of re-roll calls (SE about 1.4). |
| `npm run qualifying` | about 9 to 10 min measured from its parts (AGENTS.md says 3) | Refit; holdout Y1 with no SE. |
| Holdout Y1, paired against the kept best | about 1 s once fitted | Paired match-cluster SE 0.144 on 8,348 sets, against 0.50 unpaired for one score. |

Known changes are worth 0 to 0.3 points, so only a paired score on Fit resolves them.

## Where the 7 minutes go

- About 90% is the 600-deal re-roll estimate in `redealt` (`src/draft/core/call.ts:220-254`): 87.0 ms for a set with a re-roll left, 6.8 ms for the same set with rerolls 0.
- The bootstrap takes seconds; worker start-up about 2 s a process. `calls:proof` also replays all 22 logs, about 1.5 min.
- Y1 needs no deal: with rerolls 0 the first card was the same on 148 of 150 re-roll sets and 150 of 150 others (the 2 differing sets are unexplained).

## One fit

- `fitX` on 36,671 sets: 19.7 s at L2 16, 34.3 s at L2 8. Scoring all 45,019 Fit sets: 1.2 s.
- Building the Fit feature sets (XSets): 380 s on one core, about 130 s on 3 workers, because every set runs `replayRule`. This is the largest cost of a refit.

## What can be cached

- Once, while the feature code is unchanged: parsed windows (1.9 s), Fit XSets, fold assignment by match id (`XSet.m`, `fit-pairs.ts:14-18`), the kept best's per-set hits.
- XSets depend on `rule.ts`, `scoring.ts`, `fit-table.ts` (`cardsOf`, `infoOf`), `items.ts` and `vendor/app` data; a cache keyed by a hash of those files covers a candidate that changes them.
- Per candidate: the fits (20 to 35 s each) and scoring (about 1 s).
- Re-roll calls have no cache: the deal on a fixed 1,000-set sample takes about 30 s on 3 workers. Deals are already seeded per set (`call.ts:228-230`), so before and after see the same deals.

## Do the tests pin today's calls

- No. `call.test.ts:37,45-46,58` check relations; fixed numbers elsewhere are synthetic. A candidate with a new table passes when the invariants hold.
- Golden and `npm run yardstick` do pin today's calls and would reject every real candidate as a Guard. `calls:proof` fails when `TIE_MARGIN` differs from `facts.tie`.

## Ways to get more information per minute

1. Paired per-set comparison against the kept best on the same sets, match-cluster SE.
2. 5-fold cross-validation by match over the 45,019 Fit sets with cached XSets: paired SE about 0.06 to 0.08 (scaled, not measured), 5 fits, about 1 to 1.5 min on 3 workers. Recommended.
3. A cheap screen (one holdout fit, floor about 0.3) for all 3 candidates and 5-fold only for the best. Saves 1 to 2 min a round.
4. Successive halving: with 3 candidates it is the same as 3.
5. Common random numbers for re-roll checks: already there.

## Recommended Metric, cost and Guard

- Metric: a new read-only script that caches XSets under `build/`, fits 5 match-grouped folds in 3 workers and prints the Y1 gain over the kept best's stored per-set hits, the paired SE, the smallest detectable change (2 SE) and the seconds; last line the bare number, exit 0.
- Cost: about 1.5 min a candidate, about 3.5 min when the feature code changed. A round is about 5 to 10 min of scoring, not 21 or more.
- Guard, on the round's winner only: `npm run check`; re-roll agreement on a fixed 1,000 sets when the call or deal changed; either-card on the folds not lower.
- Rule: a check runs in the loop only if its result can change a keep decision and its floor is below 0.3 points; every score line prints its floor and seconds.

## Where each existing check belongs

- In the loop: only the paired 5-fold Metric.
- Once per kept candidate: `npm run check`; re-roll agreement on the fixed sample.
- Once at the end: `npm run qualifying`, `yardstick:full`, `calls:proof`, `golden --diff` then a deliberate `npm run golden`, `npm run yardstick -- --update`.
- Never a loop gate: golden and yardstick.

Sources: https://sebastianraschka.com/blog/2018/model-evaluation-selection-part4.html, https://proceedings.mlr.press/v51/jamieson16.html
