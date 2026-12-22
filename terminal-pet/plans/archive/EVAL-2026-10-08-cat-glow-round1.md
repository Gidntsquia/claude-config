# Eval — 2026-10-08 — cat sends a toy mouse, tail sweeps smoothly, docs move to a GitHub wiki
Verdict: rerun worker

## Fix next
- A cat visiting a squid tank still glows. Run `squid-pet`, press `v` in a `terminal-pet --pet cat` window, and look at the guest cat. Cats should not glow.

## Criteria
- [x] R1/R2, R3, R4, R10, R11, R12/R13: PASS. Carried over from earlier rounds (user said "Works" or "Docs are fine"); commit 2695cc8 only touches the tail.
- [x] R5/R8: PASS. 64 tests pass, including the golden test and `solo_seed_matches_old_build`.
- [x] R14: PASS. Tests, clippy -D warnings and fmt --check are clean; ~/.cargo/bin/terminal-pet matches target/release (both 21:40).
- [x] R6/R7/R9 + amendment "tail stays on its side": PASS. user (host): "Works"; user (guest): "Works".
- [x] Amendment "tail never stuck behind": PASS. The test drags left, releases mid-sweep, checks the tail ends fully left, then checks a drag right reaches the right; the guest cat uses the same Touch::update. user: "Works".
- [ ] Amendment "cats don't glow": new this round, not built yet.

## Amended
- A visiting cat is drawn with no glow; only squids glow.

## User said
- Guest tail: "Works, but the cat still glows when visiting-- cats don't glow"
