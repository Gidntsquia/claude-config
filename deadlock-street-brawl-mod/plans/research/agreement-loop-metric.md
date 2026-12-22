# High-elo agreement numbers: what exists, what each set can detect, which score a loop can use

Answers: which high-elo agreement numbers the repo computes and their values, what each command prints, which sets are already used for choices, how to score a many-candidate loop without overfitting, state of the new-window fetch.

Researched Dec 15, 5:16 PM ET.

## The numbers

- Y1: share of sets where the kept card is the call's first card (`firstCard`, `hitOf`, `scripts/train/yardstick.ts:42-57`; bootstrap in `yardstick-full.ts:31-47`). A wider tie or a re-roll call cannot change it. Frozen Test 70.34 (SE 0.42), 12,038 sets, 368 matches. Fresh Test 71.43 (SE 0.62), 6,181 sets, 156 matches.
- Either-card: hit when the kept card is the first or the tie card. Frozen 74.34, fresh 75.28 (`report/calls-proof.md`). A wider tie raises it, so a loop can game it. `data/yardstick.json` still holds the 0.5.15 values.
- 300-set sample: drawn from frozen Test, Y1 72.7 (SE 2.6).
- Fit-holdout Y1: newest 20% of Fit matches, 8,348 sets (`holdOut`, `fit-pairs.ts:102-106`; `y1Of`, `fit-tables.ts:60`). Best 69.73 at L2 16, pair scale 1. No SE stored.
- Refit against shipped on fresh Test: 70.83 against 71.36 (`facts.freshY1`), so the earlier table ships.
- Re-roll agreement (`rerollAgreement`, `proof-stats.ts:97`, 1,000 sets with a re-roll left): 72.0 (SE 1.4) now, 66.1 before, never re-roll 78.5 (SE 1.3).
- His own logged drafts: 40 of 177 missed against 28 before. Not a high-elo number.

## What the commands print

- `npm run yardstick`: 16 s. Exits 1 when any call on the 300 sets changed, so any candidate that changes calls fails it. Prints `Y1 72.7% (SE 2.6), either card 74.3% ...`; no single number.
- `npm run yardstick:full`: about 7 min. Rewrites tracked `data/yardstick.json` (`frozen.y1.value`, `fresh.y1.value`).
- `npm run calls:proof`: about 7 min. Exits 1 on any failed check. Numbers only in `report/calls-proof.md`.
- None prints one agreement number a loop can read.

## What each set can detect

- Frozen Test: about 0.85 points unpaired. Fresh Test: about 1.2.
- Fit: 45,019 sets, 1,337 matches. Fit holdout: paired match-cluster SE 0.10 to 0.14, sees 0.3 or more.
- 300-set sample: 3 points or more.
- Known changes are worth 0 to 0.3 points each.

## Which sets are already spent

- Fit holdout chose L2, pair scale and tie margin.
- Fresh Test decides which table ships.
- Frozen Test has been read every release since 0.5.8.
- Untouched: New Test only (`build/train/drafts-new.jsonl.gz`, matches after Dec 10), 52 matches now. At 300 matches its newest 20% is about 60 matches, about 2,000 sets, and sees only about 2.5 points.

## New-window fetch

- Not running. Log ends 4:52 PM ET: `52 matches with a demo, 65 of 2000 worked through`, then `done`. No reason logged for the early stop.
- Pace was about 130 demos an hour, 80% with a draft. 300 matches need about 375 demos, about 3 h after a restart.
- The uncommitted `data/fit-table.json` change is only `made`, `newMatches` 0 to 52 and `newTestMatches` 0 to 52; the table is identical.

## Scoring a many-candidate loop

Choices:

1. Fit holdout as the score, Test read once at the end. Cheap; sees only 0.3 or more.
2. 5-fold cross-validation by match inside Fit. All 45,019 sets scored, paired SE about 0.05 to 0.06, sees about 0.15. About 5 refits of 14 s per candidate, about 1.5 min.
3. A locked New Test. Honest but too small and not there yet.
4. A minimum gain before a keep (the Ladder of Blum and Hardt) bounds drift from repeated reads.
5. The 300-set sample. Useless at SE 2.6.

Recommended: Metric = Y1 on 5-fold match-grouped cross-validation over Fit, printed as one number by a new read-only script. Keep only on a gain of at least 2 paired SE (about 0.12 to 0.15). Guard: `npm run check`, either-card on the same folds not lower, re-roll agreement not lower. At the end one `npm run yardstick:full` (frozen at least 70.34 - 0.42, fresh at least 71.43 - 0.62) and New Test once it has 300 matches.

Traps: either-card is gamed by widening the tie; Y1 ignores re-roll calls, so re-roll changes need re-roll agreement as their own check.

Sources: `plans/research/calls-all-data-review.md` "D.", `call-fix-evidence.md`, https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/, https://ar5iv.labs.arxiv.org/html/1706.02733
