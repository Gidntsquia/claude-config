# Eval — 2026-10-05 — squid-pets visit, play, toss things; key presses stack
Verdict: rerun worker

## Fix next
1. Eyes still look wrong in a big window. User: "Doesn't work" after running the newest build (commit f439462) and resizing. At 300×90 the white shine is now 5×3 cells (1 cell at 120×40), but the user still rejects how the eyes look. User's screenshot: each eye is a ragged dark blob sagging off the side of the head below the band, with a small white dot in its corner — "weird and droopy".

## Criteria
- [ ] Amendment: eyes grow with the squid (300×90 vs 120×40) — FAIL — user: "Doesn't work"
- [x] Amendment: `--help` gives the 20–30 min timing and 10 min pause — PASS — help text checked; user: "Works"
- [x] Tests/clippy/fmt — PASS — 39 tests pass, clippy and fmt clean
- [x] Installed binary current — PASS — `cargo install --path . --force` run twice at the user's request; ~/.cargo/bin/squid-pet is byte-identical to target/release
- [ ] Solo `--seed 42` matches old build — not re-checked (UNDECIDED last round)
- Earlier criteria and amendments that passed in previous rounds were not re-checked.

## Amended
- Large-window eyes look like the 120×40 eyes scaled up: round, not sagging or bulging out past the head, shine in proportion.

## User said
- "Rebuild it for me"
- Eyes at large size: "Doesn't work"
- --help: "Works"
- "Rebuild it"
- "It still looks wrong ... It looks weird and droopy" (with screenshot)
