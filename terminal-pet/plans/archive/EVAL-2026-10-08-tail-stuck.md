# Eval — 2026-10-08 — cat sends a toy mouse, tail sweeps smoothly, docs move to a GitHub wiki
Verdict: rerun worker

## Fix next
- The tail gets stuck behind the cat and never reaches the other side. In the code, the eased tail value stops moving on release, so a drag that ends mid-sweep leaves the tail behind the body. The test only checks a drag that ends on the side where the tail rests, so it doesn't catch this.

## Criteria
- [x] R1/R2, R3, R4, R10, R11, R12/R13: PASS, carried over from the last round (the user said "Works" or "Docs are fine"); not touched by commit 7869e8b.
- [x] R5/R8: PASS. 64 tests pass, including the golden test and `solo_seed_matches_old_build`.
- [x] R14: PASS. Tests, clippy -D warnings and fmt --check are clean, and ~/.cargo/bin has the latest build (21:16).
- [ ] R6/R7/R9 + amendment "tail stays on its side": FAIL. User: "Thge tail gets stuck behid the cat and never goes to the other side of it".

## Amended
- After any drag, the tail settles fully on one side, never behind the body, and a later drag the other way always reaches the other side.

## User said
- "Thge tail gets stuck behid the cat and never goes to the other side of it"
