# Eval — 2026-10-15 — Dog at least cat-sized; guests about 3/4 of the dog
Verdict: ship

## Fix next
Nothing failed. (Worker's last changes to src/dog.rs and src/dog_art.rs are still uncommitted.)

## Criteria
- [x] R1, R2, R5/R6, level + no-shrink + eyes-same-size amendments — PASS in earlier rounds (archive EVAL ev17/ev18); not re-asked.
- [x] Eyes look natural, same size (amendment) — PASS — live dog 86x22; user: "Works". Shown 12:21:17.417 ET (fired by wait fallback, no answer->shown line); question emitted 12:21:19.418 ET (shown -> question 2.00 s)
- [x] Ask (dog and visiting cat fill the space at split size) — PASS — live cat→dog visit, dog pane 86x22; user: "Works". elapsed 5.83 s (answer -> shown) — watcher show failed "overlaps terminal" (user had maximized the terminal); re-placed terminal and shown by hand ~12:27:4x ET; log line "question emitted 12:27:49.284 ET (shown -> question 391.87 s)" is measured from item 1's show, not this one.
- [x] R3 nap + nap eyes apart from nose (amendment) — PASS — live `--nap` 86x22 (nap now sits in place at full size); user: "Works". elapsed 5.75 s (answer -> shown) — same overlap failure, shown by hand; no question-emitted line logged for this item.
- [x] R4 — PASS — plans/ev19/r1_dog_60x20.txt: row 0 sky, footer intact.
- [x] R7, R8 — PASS (headless) — plans/ev19/r7_cat_*.txt, r8_*.txt.
- [x] R9 — PASS — cargo test 101 passed, 1 ignored, golden solo_seed_matches_old_build ok; clippy 0; fmt 0.
- [x] R10 — PASS — wiki 1466b3f = origin/master (ls-remote).
- [x] R11 — PASS — WORKER_NOTES "Show first" lists the order.

Installed ~/.cargo/bin/terminal-pet and target/release both 08:41 ET (same build). Watcher captures: evshow.state/8a7cf203-…/shown.png (item 1 only).

## User said
- "Works" (eyes), "Works" (visit), "Works" (nap)
