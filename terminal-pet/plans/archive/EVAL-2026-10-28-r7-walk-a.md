# Eval — 2026-10-28 — Capybara round 7 (checkpoint 1: walk)
Verdict: rerun worker
phone path

## Fix next
1. The standing/walking capybara looks squashed: its body is about as tall as it is long, with stub legs. Next to the Muybridge photos on the walk sheet it doesn't read as the same animal (see the amendment).
2. Checkpoints 2-6 are not done yet: the pose changes, graze, roll, stretch and wiggles still use frames from the old shape code (WORKER_NOTES).
3. `~/.cargo/bin/terminal-pet` differs from target/release (the `cmp` check fails), and the wiki has no Muybridge credit yet.

## Criteria
- [x] R1 — PASS (grep part only) — `grep sdf|morph|NECK_FADE|RigPose src/capybara*.rs` finds nothing. Worker says the other animations' frames still come from the old shape code.
- [ ] R2 — FAIL — user: "No, our capybara looks too compressed. Check for yourself" (plans/phone/01-walk-sheet.png 780x1688). The worker says the size limits in R2 force the loaf shape; they are replaced by the amendment.
- [x] R3 — PASS — user: "The pool is an appropriate size, though" (plans/phone/02-walk-strip-p1.png 780x1688, -p2.png 780x680). Worker reports 2 s between turns.
- [ ] R4, R5, R6, R8, R9 — FAIL — not built yet (checkpoints 2-6).
- [ ] R7 — FAIL — user: "No, the capybara proportions were changed and now don't look right" (02-walk-strip). 8 frames and 10 fps are present (GIF 100 frames at 10/1).
- [ ] R10 — PASS (part) — `grep next_idle src/capybara.rs` finds nothing. Not every `CAPY_IDLE` value was run.
- [ ] R11 — FAIL — only the walk sheet exists (1 of 6); wiki has no Muybridge/Plate 746 credit.
- [ ] R12 — FAIL — user said the walk GIF doesn't look right.
- [ ] R13-R15 — FAIL — `cargo test` passes (140 passed, 1 ignored), clippy and fmt are clean; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` differs; 1 of 6 checkpoints done; capy-r7-idle.gif doesn't exist yet.
- Ask — FAIL — user: "No, the capybara proportions were changed and now don't look right. The pool is an appropriate size, though"

## Amended
- Standing/walking capybara uses the Muybridge proportions (about 2:1 long body, flat back, longer legs); replaces R2's size limits.

## User said
- "No, our capybara looks too compressed. Check for yourself"
- "No, the capybara proportions were changed and now don't look right. The pool is an appropriate size, though"
