# Eval — 2026-10-14 — Dog yard scaled back down, small background doghouse, head-only nap (round 11, fix pass)
Verdict: replan

## Fix next
1. Seated dog still looks like it floats above the lawn: live 122x56 and the idle stills at 120x40, 80x24, 60x20 (`SNAP_DIR=… cargo test snap_poses` + a tmux idle capture).
2. Nap eyes are better but still don't read as closed; the user wants it based on how other ASCII artists draw closed eyes (120x40/80x24/60x20 nap stills).

## Criteria
- [ ] Amend 2 (paws on the ground), live 122x56 — FAIL — elapsed 3.85 s (answer -> shown); question emitted 13:30:45.060 ET (shown -> question 2.39 s); user: "No, it still looks like the dog is floating"
- [ ] Amend 2, stills 120x40/80x24/60x20 idle — FAIL — elapsed 2.74 s (answer -> shown); question emitted 13:31:17.527 ET (shown -> question 2.60 s); user: "Same as previous; the dog still appears to be floating"
- [ ] Amend 1 (closed eyelids), nap stills at 3 sizes — FAIL — elapsed 2.67 s (answer -> shown); question emitted 13:31:34.447 ET (shown -> question 2.24 s); user: "Better, but not quite right yet. investigate how other ascii artists solve this problem online"
- [ ] Ask — FAIL — summary page (idle + nap 120x40); elapsed 2.65 s (answer -> shown); question emitted 13:32:02.080 ET (shown -> question 2.15 s); user: "Not yet, see previous"
- [x] R1–R8 — PASS last round (user "Works"); not re-asked this pass
- [x] R9 — PASS — nap_walk_shrinks_and_feeding_wakes_the_dog_before_it_eats ok
- [x] R10 — PASS — no diff in cat.rs/cat_art.rs/art.rs since 853f43c; cargo test 96 pass incl. golden; clippy rc 0; fmt rc 0
- [x] R11 — PASS — `i` card on the dog shows Age/Fed/Petted/Booped/Scritched; visitor test a_visitor_sits_beside_the_dog_clear_of_the_house_and_tree ok
- [x] R12 — PASS — wiki origin/master = local 1bb4330 (13:19 ET); WORKER_NOTES lists the show order

Note: ~/.cargo/bin/terminal-pet (11:08) is older than target/release (13:17); the live item ran target/release.

## User said
- "No, it still looks like the dog is floating"
- "Same as previous; the dog still appears to be floating"
- "Better, but not quite right yet. investigate how other ascii artists solve this problem online"
- "Not yet, see previous"
