# Eval — 2026-10-25 — Photo-traced sextant capybara that walks, stands, lies down and soaks (capybara round 6)
Verdict: replan

## Fix next
- The in-between frames (SDF morph between seated/standing/lying) look wrong; see `plans/stills/capy-r6-idle.gif` at each pose change.
- All the animations (walk, graze, lie, soak, roll, stretch) still don't look right to the user; same GIF.

## Criteria
- [ ] Ask (realistic capybara that walks, stands, lies, soaks; judged on the GIF) — FAIL — user: "The in between frames look weird and not right. All the animations in general aren't quite right". GIF opened in Firefox at the right; `elapsed 6.02 s (answer -> shown)`; `question emitted 23:26:27.038 ET (shown -> question 6.71 s)`
- [x] R1 — PASS — 96x22 `-e` capture: 61 sextant cells in the body (`plans/ev6/cap96.txt`); half/ascii paths covered by tests
- [x] R2 — PASS — `scripts/trace_capy.py` exists; SOURCES lists one URL per template (SEATED, STAND, LIE, SOAK; on-back has no photo, by the worker's note). The tracer was not re-run.
- [x] R3 — PASS — the size tests at 60x20/86x22/96x22/120x40 are green (part of 140 passed)
- [x] R4 — PASS — 24 distinct truecolour fg values in the 96x22 capture (pool, plants and 5 fur tones)
- [x] R5-R8 — PASS (command, not re-captured) — the tests cover these; the worker's `plans/r6/accept.sh` 14/14 was not re-run. The user's verdict on the motion is the FAIL above.
- [x] R9 — PASS — `grep next_idle src/capybara.rs`: none
- [x] R10-R12 — PASS — `cargo test` 140 passed / 0 failed; clippy clean; `cargo fmt --check` clean; `cmp` installed vs target/release identical; wiki master is up to date with origin/master (47d4fe4, 23:19 ET); GIF 40.0 s, 786x376. The cat seed-7 diff was not re-run.

## User said
- "The in between frames look weird and not right. All the animations in general aren't quite right"
