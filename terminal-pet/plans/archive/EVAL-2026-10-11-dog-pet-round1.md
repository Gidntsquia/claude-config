# Eval — 2026-10-11 — Backyard dog pet + Pet trait + checklist
Verdict: rerun worker

## Fix next
1. The dog does not match the cat's and squid's art style, and its proportions look off (`--pet dog`, any seed).
2. The `p` roll-over looks weird.

## Criteria
- [ ] R1 — FAIL — headless 120x40, `--ascii` and NO_COLOR runs render without panic; user (live dog window): "Doesn't look right. It's not in the same style as the cat and the squid. The proportions also just look off". elapsed 2.26 s (answer -> shown); shown -> question 2.42 s
- [x] R2 — PASS — all 8 names accepted (no breed error), `sphinx` rejected with the list, squid `--breed` errors; user (Breed Gallery Dogs): "Works". elapsed 2.48 s (answer -> shown); shown -> question 2.08 s
- [ ] R3 — FAIL — asked together with R1 in the same window; user: the same "Doesn't look right..." answer as R1 (idle poses not judged separately).
- [ ] R4 — FAIL — user (keys sent automatically): "The roll over just looks weird. The whole thing just doens't quite look right, and again it doesn't fit with the style of the other two". elapsed 1.99 s (answer -> shown); shown -> question 2.22 s
- [x] R5 — PASS — user (mouse events sent automatically): "Works". `--no-mouse` was not checked. elapsed 2.63 s (answer -> shown); shown -> question 2.18 s
- [x] R6 — PASS — msgs_round_trip, dog_space_with_neighbor_sends_bark_not_ink, cat_arches_at_bark, squid_jets_off_at_bark_and_returns, dog_chases_mouse_and_shakes_off_ink all pass.
- [x] R7 — PASS (partly) — solo test `nothing_sent_without_neighbors_or_when_solo` passes; `v` was only checked live by the worker; 20-30 min timer not checked.
- [x] R8 — PASS — grep finds only social.rs:432-433 arrive-message mapping.
- [x] R9 — PASS — `cargo test golden` ok; 3 rng lines left app.rs/art.rs since 2fd8f67 (worker says moved cat code); golden byte match passes.
- [x] R10 — PASS — 3 side-by-side runs of the old and new binary (`--pet cat --seed 7 --solo`, 8 s): `diff` empty in all 3.
- [ ] R11 — FAIL — file exists, linked from Development.md and Home.md; user, asked the Ask on the Adding-a-pet page: "The dog doesn't quite look right yet. Also, it doesn't fit with the style of the others yet". elapsed 2.02 s (answer -> shown); shown -> question 2.20 s
- [x] R12 — PASS — Dog.md, `## Dogs`, docs/dog-pet.png in README, `--help` lists dog, wiki 7fc44cc on origin/master; user (README): "Works". elapsed 0.99 s (first try opened 2 windows, so it was reopened with a new title); shown -> question 2.28 s
- [x] R13 — PASS — 6 dog visit images in wiki/images and Dog.md; user (Dog wiki Visiting): "Works". elapsed 1.93 s (answer -> shown); shown -> question 2.79 s
- [x] R14 — PASS — AGENTS.md names dog.rs, dog_art.rs, Pet trait, Adding-a-pet.md.
- cargo test (76 pass), clippy -D warnings, fmt --check: clean.

## Amended
- 2026-10-11: the dog must match the cat/squid art style with believable proportions, and the roll-over must read clearly (both user-judged).

## User said
- "Doesn't look right. It's not in the same style as the cat and the squid. The proportions also just look off"
- "The roll over just looks weird. The whole thing just doens't quite look right, and again it doesn't fit with the style of the other two"
- "The dog doesn't quite look right yet. Also, it doesn't fit with the style of the others yet"
