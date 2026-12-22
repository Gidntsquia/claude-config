# Eval — 2026-10-08 — cat sends a toy mouse, tail sweeps smoothly, docs move to a GitHub wiki
Verdict: ship

## Fix next
- Nothing breaks a criterion.

## Criteria
- [x] R1/R2: PASS. user: "Works" (live: ~o mouse runs to the visiting squid, no ink); `grep '=\*!\*=' src` empty; `cat_play_sends_mouse_never_ink` passes.
- [x] R3: PASS. user: "Works" (squid jumps, puffs, shows '!'); `squid_startles_at_mouse` passes.
- [x] R4: PASS. user: "Works" (live squid tank: splat, "Pfft!", sneeze on the guest cat). Ink tag with a cat was not triggered live this round.
- [x] R5/R8: PASS. 64 tests pass, including `solo_seed_matches_old_build` (golden).
- [x] R6/R7/R9 + tail amendments: PASS. user: "Works" for host cat and guest cat (smooth sweep, stays on its side); `tail_sweeps_without_jumping_during_a_drag` passes.
- [x] R10: PASS. user: "Works" for docs/cat-toy-mouse.png and docs/cat-tail-drag.png.
- [x] R11: PASS. All 7 wiki pages return 200; Breed-Gallery.md has 20 images (12 cat, 8 squid).
- [x] R12/R13: PASS. README is 71 lines and links all 7 pages; docs/Development.md is gone; `/wiki/` is in .gitignore under the wiki comment.
- [x] R14: PASS. Tests, clippy -D warnings and fmt --check are clean; ~/.cargo/bin binaries are byte-identical to target/release.
- [x] Amendment "cats don't glow": PASS. user: "Works".
- [x] Ask: PASS. user: "Works".

## User said
- Asked to re-run everything though nothing changed since the last eval. Every answer was "Works".
