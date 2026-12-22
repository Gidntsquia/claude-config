# Eval — 2026-10-14 — Dog yard scaled back down, small background doghouse, head-only nap (round 11)
Verdict: rerun worker

## Fix next
1. Nap: the sleeping head's eyes look empty, not closed ("looks like a horror movie"). See the 120x40 nap still (`SNAP_DIR=… cargo test snap_poses`, nap.ans).
2. Seated dog sits too high above the ground and looks like it is floating (any size, idle).

## Criteria
- [x] R1, R2 — PASS — live 122x56 with fetch every 4 s; user: "Works" (elapsed 3.25 s (answer -> shown); question emitted 13:04:17.879 ET (shown -> question 2.41 s))
- [x] R3–R5 — PASS — 120x40 idle still; user: "Works" (elapsed 2.21 s; shown -> question 2.27 s)
- [x] R6 — PASS — 80x24 still user: "Works" (elapsed 2.12 s; shown -> question 2.10 s); 60x20 still user: "Works" (elapsed 2.16 s; shown -> question 2.25 s)
- [ ] R8 — FAIL — 120x40 nap still; user: "Eyes look empty instead of closed-- it looks like a horror movie" (elapsed 2.31 s; shown -> question 2.33 s)
- [x] R7 — PASS — live 122x56: first shown normally (elapsed 2.74 s; shown -> question 2.36 s), user: "Start it for me, it's taking too long"; reshown from a scratch copy whose only change makes every idle a nap (shown by hand with win.sh show, not in the watcher log); user: "Works"
- [x] R9 — PASS — test nap_walk_shrinks_and_feeding_wakes_the_dog_before_it_eats ok
- [x] R10 — PASS — no diff in cat.rs/cat_art.rs/art.rs since 853f43c; cargo test 96 pass incl. golden; clippy rc 0; fmt rc 0
- [x] R11 — PASS — `i` card on the dog shows Age/Fed/Petted/Booped/Scritched; visitor test a_visitor_sits_beside_the_dog_clear_of_the_house_and_tree ok (two real terminals not run)
- [x] R12 — PASS — wiki origin/master = local 3938b88 (12:54 ET); WORKER_NOTES "Show first" lists live 122x56 then stills
- [ ] Ask — FAIL — summary page (idle + nap 120x40), elapsed 2.12 s (answer -> shown); question emitted 13:06:22.100 ET (shown -> question 6.56 s); user: "The dog is a little too high in the frame now with the current enviornment-- it looks like its floating right now. Also, the eyes need to look more like they're closed instead of simply empty and weird"

## Amended
- Nap eyes must read as closed eyelids, not empty sockets (replaces R8 eye wording).
- Seated dog's paws rest on the ground line at every size; it must not float.

## User said
- "Eyes look empty instead of closed-- it looks like a horror movie"
- "Start it for me, it's taking too long"
- "The dog is a little too high in the frame now with the current enviornment-- it looks like its floating right now. Also, the eyes need to look more like they're closed instead of simply empty and weird"
