# Eval — 2026-10-08 — cat sends a toy mouse, tail sweeps smoothly, docs move to a GitHub wiki
Verdict: rerun worker

## Fix next
- Tail snaps back to its rest side when the drag ends; the user wants it to stay on the side it was dragged to (see Amendments).

## Criteria
- [x] R1/R2 — PASS — `grep '=\*!\*='` src empty; test `cat_play_sends_mouse_never_ink` passes; user: "Works". (Play key on the cat is `space`, `p` is pet.)
- [x] R3 — PASS — startle tests pass; user: "Works".
- [x] R4 — PASS — user: "Works" (splat, Pfft!, sneeze).
- [x] R5/R8 — PASS — all 64 tests pass, including the golden and `solo_seed_matches_old_build` tests.
- [ ] R6/R7/R9 — FAIL (amended) — the test bound was loosened from 3 cells to 20% of a swing; the user accepted the sweep ("Good") but wants the tail to stay on its side after release.
- [x] R10 — PASS — docs/cat-toy-mouse.png and docs/cat-tail-drag.png exist and show a mouse running and the tail mid-sweep; user: "Docs are fine".
- [x] R11 — PASS — all 7 wiki pages return 200; Breed-Gallery.md has 20 images; user: "Docs are fine".
- [x] R12/R13 — PASS — README is 71 lines and links all 7 pages; docs/Development.md is gone; /wiki/ is in .gitignore. The push to GitHub main was rejected (unrelated history); the user accepts that.
- [x] R14 — PASS — tests, clippy -D warnings and fmt --check are clean; both binaries were reinstalled during the eval.

## Amended
- On release, the tail stays on the side it was dragged to (replaces the R6 ease-back); the 0.4 s sweep is accepted (replaces the 3-cell per-frame limit).

## User said
- "Rebuild the app for me"
- Tail: "Good, but the tail should be left on the side it was. So when I drag to the left to bring th tail to the left, the tail should stay on the left"
- Docs: "See previous" → clarified: "Docs are fine"
