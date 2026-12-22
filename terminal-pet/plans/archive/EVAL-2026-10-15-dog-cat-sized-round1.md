# Eval — 2026-10-15 — Dog at least cat-sized; guests about 3/4 of the dog
Verdict: rerun worker

## Fix next
1. A cat visiting the dog makes both the dog and the cat much smaller (user: "both animals go way smaller"). Open dog+cat panes ~65x23, press `v` in the cat pane.
2. The seated dog sits much lower in the frame than the cat in a same-size pane; it should be level with the cat.
3. ~/.cargo/bin/terminal-pet (Oct 14 21:01) is older than target/release (Oct 15 00:54); the user's `terminal-pet` still runs the old dog until `cargo install --path .`.

## Criteria
- [x] R1 dog ≥ cat — PASS — live panes 65x23 / 64x23 side by side; user: "Yes, though the dog is much lower in the frame -- the dog should be level with the cat". elapsed 3.94 s (answer -> shown); question emitted 06:25:13.570 ET (shown -> question 2.28 s)
- [x] R2 props kept, dog in front — PASS — same question/item as R1 (user said Yes).
- [x] R3 standing poses scale — PASS — live fetch every 8 s at 130x23; user: "Works". elapsed 2.62 s (answer -> shown); question emitted 06:27:00.452 ET (shown -> question 2.30 s). Nap part not separately shown this round.
- [x] R4 60x20 — PASS — capture plans/ev16/r4_60x20.txt: dog drawn, footer intact.
- [ ] R5, R6 + Ask (visit sizes) — FAIL — live cat→dog visit, dog pane 65x23; user: "When the cat visits, both animals go way smaller for some reason. That's not what I want". elapsed 2.67 s (answer -> shown); question emitted 06:26:26.148 ET (shown -> question 2.23 s)
- [x] R7 dog in cat room — PASS — plans/ev16/r7_cat_8.txt: dog drawn in the cat room at 86x22, room intact.
- [x] R8 reactions/no off-pane — PASS (headless) — plans/ev16/r8_*.txt captured after `space` in both panes; nothing cut at the edges.
- [x] R9 — PASS — cargo test 96 passed (golden solo_seed_matches_old_build ok), clippy 0, fmt 0.
- [x] R10 — PASS — wiki 3efd672 on origin/master: Dog.md + dog-golden.png + dog-hosts-cat.png.
- [x] R11 — PASS — WORKER_NOTES "Show first" lists dog|cat live, live visit, then stills.

## Amended
- Seated dog level with the cat in same-size panes (user).
- No shrink when a guest visits the dog at split size; replaces R5's `target` shrink (user).

## User said
- "Yes, though the dog is much lower in the frame -- the dog should be level with the cat"
- "When the cat visits, both animals go way smaller for some reason. That's not what I want"
- "Works" (standing fetch dog)
