# Eval — 2026-10-14 — dog sits on the lawn; nap eyes as dark u lids; --nap flag
Verdict: rerun worker

## Fix next
1. Nap eyes (R7): live `--pet dog --solo --nap` at 122x56 and the asleep stills at 120x40/80x24/60x20 show no visible `u` lids; user sees empty eyes again. The text has `╰─╯` (120x40) and `u` (60x20) in the eye cells, but they don't show on screen.
2. R8 (blinks unchanged) was not shown to the user this round; still to be judged.

## Criteria
- [x] R1, R2 — PASS — 120x40 capture: paws on row 36 (h−4), dog 26 rows tall and centered, `░` horizon row 23 with fence/house above it, tufts behind the dog. Live 122x56, user: "Works" (elapsed 4.81 s (answer -> shown); question emitted 15:41:33.591 ET (shown -> question 2.56 s))
- [x] R3, R4 — PASS — dense `,,,"` shadow row 37 under the dog, tufts in the paw row; part of the same live view the user passed
- [x] R5 — PASS — fetch frames: standing/running paws end on rows 36–37; nap tests `nap_goes_into_the_doghouse` and `nap_walk_…` pass
- [x] R6 — PASS — 60x20/80x24/122x56 captures have nothing clipped. Idle stills page, user: "Works" (elapsed 3.4 s (answer -> shown); question emitted 15:42:03.206 ET (shown -> question 3.22 s))
- [ ] R7 — FAIL — live nap, user: "No U's there, we're back to empty eyes" (elapsed 3.15 s (answer -> shown); question emitted 15:41:44.138 ET (shown -> question 2.40 s)); asleep stills, user: "Doesn't work" (elapsed 3.49 s (answer -> shown); question emitted 15:42:24.359 ET (shown -> question 2.43 s))
- [ ] R8 — not yet judged (blink frame not shown)
- [x] R9 — PASS — `--nap` starts asleep with Z/z above the house, `f` wakes the dog to the lawn, `--pet cat --nap` runs normally (cat room drawn)
- [x] R10 — PASS — cat.rs/cat_art.rs/art.rs no diff; cargo test 96 pass incl. golden and visitor tests; clippy rc=0; fmt rc=0
- [x] R11 — PASS — wiki origin/master = local HEAD edaaaa3 "Dog: --nap flag, lawn images re-shot"; README + Dog.md document --nap; WORKER_NOTES has the show order

## User said
- "No U's there, we're back to empty eyes"
