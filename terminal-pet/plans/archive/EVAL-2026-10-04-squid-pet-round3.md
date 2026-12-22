# Eval — 2026-10-04 — squid-pets visit, play, toss things; key presses stack
Verdict: rerun worker

## Fix next
1. Eyes stay one `●` cell in big windows (300×90): tiny dot on a huge head. User: "look weird".
2. `squid-pet --help` still says visits happen "about every minute or two"; the README says 20–30 min.

## Criteria
- [x] Amendment: own visits every 20–30 min — PASS — VISIT_MIN/MAX 1200–1800 s; test auto_visit_happens_without_keys checks none before 15 min
- [x] Amendment: 10 min cooldown, `v` still immediate — PASS — test no_own_visit_for_10_min_after_a_visit; live: right after a visit ended, `v` in B and then in A each sent a squid at once. User: "Pressing visit should override the cooldown" (it does)
- [x] Three squids shrink, no overlap, host regrows — PASS — user: "Works" (purple and red visited blue-ringed at 130×37)
- [ ] Solo `--seed 42` matches old build — UNDECIDED — the old build doesn't match itself either (dt is wall clock); old and new had the same squid placement at 5 s. User: "Don't care-- you test"
- [ ] `--help` and README — FAIL — README good; `--help` gives the old visit timing
- [x] Idle CPU ≤2% — PASS — 0.5–1.2% each with 5 running
- [x] Tests/clippy/fmt — PASS — 39 tests, clippy and fmt clean
- [x] Installed binary current — PASS — `cargo install` re-run at the user's request; `squid-pet --help` lists `v` and `--solo`
- Earlier criteria passed last round (visit exit, colors, rings, play moves, kill -9, messages, stacking, ascii/NO_COLOR) were not re-checked.

## Amended
- Eyes grow with the squid in large windows.
- `--help` states the 20–30 min visit timing and 10 min pause.

## User said
- "Pressing "visit" should override the cooldown. It's just the random visits that are not-user activated that should have the cooldown."
- Party size: "Haven't tested; show me" → then "Do it again, and have everyone visit the blue squid" → "Works. But, the squids' eyes look weird when I increase the size of the terminal too much"
- Solo: "Don't care-- you test"
- "Also build the new version so I can just type "squid-pet" and have it work"
