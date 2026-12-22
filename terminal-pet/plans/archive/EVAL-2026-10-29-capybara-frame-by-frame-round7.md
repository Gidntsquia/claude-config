# Eval — 2026-10-28 — Capybara round 7 (checkpoint 1 redo: walk)
Verdict: rerun worker
phone path

## Fix next
1. The redrawn standing/walking capybara still doesn't read as the animal in the Muybridge photos (01-walk-sheet.png: brown row vs photo row). User: "This is totally wrong."
2. It also doesn't read as the same capybara as the seated one (new amendment).
3. Checkpoints 2-6 (pose changes, graze, soak, roll, stretch) aren't built yet; they wait on the walk being accepted.

## Criteria
- [x] R1 — PASS (grep part) — `grep sdf|morph|NECK_FADE|RigPose src/capybara*.rs` finds nothing.
- [ ] R2 / amendment (Muybridge proportions) — FAIL — user: "No, and it also needs to read as the same capybara in the sitting animation, which it doesn't. This is totally wrong." (plans/phone/01-walk-sheet.png 780x1688)
- [x] R3 — PASS — pool unchanged since the user approved its size last round; worker reports 2 s between turns at 96x22.
- [ ] R4, R5, R6, R8, R9 — FAIL — not built yet (checkpoints 2-6).
- [ ] R7 — FAIL — user: "No, see previous" (plans/phone/02-walk-strip-p1.png 780x1688, -p2.png 780x1252).
- [ ] R10 — PASS (part) — no `next_idle` in src/capybara.rs (last round); not every `CAPY_IDLE` value was run.
- [ ] R11 — FAIL — only the walk sheet exists (1 of 6); worker says the Muybridge credit is in the wiki (commit 72c2c65), not checked.
- [ ] R12 — FAIL — user rejected the walk.
- [ ] R13-R15 — FAIL — `cargo test` 142 passed / 1 ignored, clippy and fmt clean, `cmp` identical; only 1 of 6 checkpoints done; no capy-r7-idle.gif yet.
- Ask — FAIL — user: "No, see previous"

## Amended
- Standing/walking capybara must read as the same animal as the seated one (head, coat, size) and as the Muybridge photos.

## User said
- "No, and it also needs to read as the same capybara in the sitting animation, which it doesn't. This is totally wrong."
- "No, see previous"
