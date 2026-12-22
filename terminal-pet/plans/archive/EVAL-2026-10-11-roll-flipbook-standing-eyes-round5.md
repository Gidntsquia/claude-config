# Eval — 2026-10-11 — Revert squid eyes (narrow clamp); hand-drawn dog roll-over; standing dog matches seated
Verdict: replan

## Fix next
1. Roll-over poses wrong: frame 3 of wiki/images/dog-roll-flipbook.png has all four legs straight up; user wants it based on how real dogs roll. Live `p` loop still "doesn't look right yet".
2. Standing/walking profile: no nose on the side-view head; legs look like sticks (dog-seated-vs-standing.png, right panel).
3. Squid guest in the dog yard "doesn't look quite right" (wiki Dog page, dog-hosts-squid.png).

## Criteria
- [x] R1–R3 squid eyes revert — PASS — `git diff --numstat 1621956 HEAD -- src/art.rs` = 75 added / 0 removed; golden asserts 5248091251924366442 and passes; user (40-col live squid): "Works". elapsed 6.24 s (answer -> shown); question emitted 18:42:28.197 ET (shown -> question 4.42 s)
- [x] R2 same-size identical — PASS — `eye_tests::clamp_leaves_normal_sizes_alone` passes; art.rs only adds lines. Byte-diff vs 1621956 not re-run (worker's example uncommitted).
- [ ] R4 roll-over flipbook — FAIL — user: "The dogs legs should never be all four up like in frame 3. Research online what a dog rolling actually looks like". elapsed 6.65 s (answer -> shown); question emitted 18:43:06.631 ET (shown -> question 4.50 s)
- [ ] R5 / Ask, live roll loop — FAIL — user: "Doesn't look right yet. We need to look into this more". elapsed 10.35 s (answer -> shown); question emitted 18:44:42.181 ET (shown -> question 3.46 s)
- [ ] R6 standing matches seated — FAIL — user: "Dog nose is missing in side profile. The lefs also look unnatural (like sticks) instead of dog legs". elapsed 2.88 s (answer -> shown); question emitted 18:43:59.338 ET (shown -> question 3.30 s)
- [x] R7 head turns with movement — PASS — user (live fetch loop): "Works". elapsed 2.98 s (answer -> shown); question emitted 18:45:34.213 ET (shown -> question 3.00 s)
- [ ] R8 only legs below belly, all breeds — not checked this round (worker claim only).
- [ ] R9 seated between actions — not decided: 36 captures of `--seed 1 --solo` taken (plans/ev6_r9_*.txt), not classified.
- [x] R10–R11 wiki re-shot — PASS — wiki 8e8e36d on origin/master, no dog-*.png older than PLAN.md, Dog.md links both comparison images; user on Dog page: "Everything else looks fine" (squid guest aside). elapsed 3.57 s (answer -> shown); question shown -> question time not logged for the last item
- [x] R12 visits — PASS — user (dog-hosts-cat, dog-hosts-squid, dog-visits-cat): "Works". elapsed 2.96 s (answer -> shown); question emitted 18:45:57.510 ET (shown -> question 3.01 s)
- [x] R13 cat identical — PASS — `git diff aef612a HEAD -- src/cat.rs src/cat_art.rs` empty; worker's same-tick cmp output in WORKER_NOTES (not re-run).
- [x] R14 ascii / NO_COLOR — PASS — both 120x40 runs alive after 12 rounds of p, space, f, c; 39 non-blank rows.
- [ ] R15 lying dog clear of doghouse — not checked separately (roll poses being replaced).
- [x] Checks — PASS — cargo test 80 passed, clippy clean, fmt-ok.

## User said
- "The dogs legs should never be all four up like in frame 3. Research online what a dog rolling actually looks like"
- "Dog nose is missing in side profile. The lefs also look unnatural (like sticks) instead of dog legs"
- "Doesn't look right yet. We need to look into this more"
- "Actually, the squid doesn't look quite right when it visits the dog. Everything else looks fine"
