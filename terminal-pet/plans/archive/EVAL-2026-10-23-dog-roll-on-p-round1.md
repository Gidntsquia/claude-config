# Eval — 2026-10-23 — Dog rolls over only on `p`; a mouse drag is a plain scritch
Verdict: rerun worker

## Fix next
1. Drag across the live dog: it does not lean into the pointer like the cat and squid do (user). See amendment in PLAN.md.

## Criteria
- [ ] R13 live drag + p — FAIL — user: "I want the dog to lean into my click when I drag across it like the cat and the squid. It doesn't do that now. Otherwise it's good"
      elapsed 4.57 s (answer -> shown) / question emitted 20:55:13.743 ET (shown -> question 4.49 s). Window was the full right half, not exactly 86x22.
- [x] R13 side-by-side PNG — PASS — user: "Works"
      elapsed 7.37 s (answer -> shown) / question emitted 20:56:33.061 ET (shown -> question 83.80 s). First show failed (not topmost); reopened as DragVsRoll-28a9fa and shown via win.sh show.
- [ ] R5, R6 (lean) — FAIL — same user answer: no visible lean under the hand. Headless drag captures did not run (bug in my check script: octal "08"); unit test result below.
- [x] R1, R2 (live) — PASS — user said the p roll is good; triple-p headless: roll frame at ~1.5 s, seated front at ~9.6 s (plans/ev20/p3_*.txt).
- [ ] R1, R3, R5, R11 tests / R10 golden / R11 clippy+fmt — BLOCKED — `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` still running (plans/ev20_checks.out).
- [ ] R7 nap+drag — BLOCKED — headless check broke on the same script bug; `plans/ev20_checks.sh` nap section after fixing `10#` arithmetic.
- [ ] R4, R8, R9 — BLOCKED — not re-run this round; headless nap+p, guest drag, click, scroll captures.
- [ ] R12 docs — BLOCKED — `grep -n roll wiki/Dog.md README.md wiki/Controls.md; git -C wiki status -sb` (in ev20_checks.sh after tests).

## Amended
- Drag on the dog visibly leans it toward the pointer like the cat and squid (user).

## User said
"I want the dog to lean into my click when I drag across it like the cat and the squid. It doesn't do that now. Otherwise it's good"

Note: installed ~/.cargo/bin/terminal-pet (Oct 15) is older than target/release (Oct 23); the eval used target/release. Worker should `cargo install --path .`.
