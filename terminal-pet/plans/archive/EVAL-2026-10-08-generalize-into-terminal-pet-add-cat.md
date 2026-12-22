# Eval — 2026-10-08 — generalize squid-pet into terminal-pet and add a cat pet with breeds
Verdict: ship

## Fix next
Nothing unmet.

## Criteria
- [x] R1 — PASS — both binaries in ~/.cargo/bin (same build as target/release); `--help` lists `--pet` and `--breed`; `squid-pet --seed 42` and `terminal-pet --pet squid --seed 42` 120×40 captures byte-identical.
- [x] R2 — PASS — `--pet cat --color red` exit 2: "--color only applies to the squid (use --breed for the cat ...)".
- [x] R3 — PASS — README titled "terminal-pet", shows docs/cat-pet.png, breed list; Development.md and AGENTS.md describe cat.rs/cat_art.rs per-pet layout.
- [x] R4 — PASS — 120×40 and 300×90 captures show ears, whiskers, tail; user: "Works" (reads as a cat, nothing clipped).
- [x] R5 — PASS — capture shows window, plant, curtain, rug, motes; ear x moved 49→59→42→55 over 3 min at seed 1; user: "Works" on the room.
- [x] R6 — PASS — test idle_behaviors_all_appear_within_three_minutes (real App, seed 1, 180 s simulated) sees stretch, groom, ear flick; 180 live frames all different.
- [x] R7/R8 — PASS — 12 breed captures pairwise different (color captures); `--ascii` tabby shows `%` stripes; `c` after tabby shows "I'm a black today!".
- [x] R9–R11 — PASS — captures show "Yum!", "Wheee!", "Purrrr ♥" with 5 hearts; user: "Works" on keys and mouse.
- [x] R12 — PASS — test cat_press_caps_equal_squid_caps passes.
- [x] R13 — PASS — test click_drag_scroll_on_cat_and_misses passes; user: "Works" on click/drag/scroll in a real terminal.
- [x] R14 — PASS — cat `v` → squid tank showed "A tabby friend is here!" with a cat drawn, within 3 s.
- [x] R15 — PASS — solo_seed_matches_old_build and fills_about_80_percent ok; 58/58 tests, clippy and fmt clean.
- [x] R16 — PASS — `--ascii` capture 0 non-ASCII chars; NO_COLOR capture 0 color escapes.
- [x] Ask — PASS — user: "Works".

## User said
(no free text; all four questions answered "Works")
