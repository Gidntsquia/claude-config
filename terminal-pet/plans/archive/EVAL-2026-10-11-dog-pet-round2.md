# Eval — 2026-10-11 — Backyard dog pet + Pet trait + checklist (round 2)
Verdict: rerun worker

## Fix next
1. `p` roll-over jumps between poses; it needs in-between frames (`--pet dog`, press `p`).
2. The dog's belly is a very different color from the rest of its fur.
3. Proportions still not quite right; the dog does not look cute.

## Criteria
- [x] R1 — PASS — no-panic renders earlier; user (dog/cat/squid panes, live): "Works" on style. elapsed 2.75 s (answer -> shown); question emitted 13:58:55.791 ET (shown -> question 3.25 s)
- [x] R2 — PASS — passed round 1 (user: "Works"); not re-asked.
- [x] R3 — PASS — user (live beagle, `--seed 1 --solo`): "Works". elapsed 3.48 s (answer -> shown); question emitted 14:00:09.574 ET (shown -> question 2.52 s)
- [ ] R4 — FAIL — user (live dog, keys looped automatically): "Roll over needs in between frames, and the belly shouldn't be such a different color. Also, on second look, the proportions still aren't quite right. The dog doesn't look super cute". elapsed 3.22 s (answer -> shown); question emitted 13:59:06.912 ET (shown -> question 2.98 s)
- [x] R5 — PASS — round 1 (user: "Works"); `--no-mouse` not checked.
- [x] R6 — PASS — cargo test passes (unit tests incl. BRK/ARRD, bark reactions).
- [x] R7 — PASS (partly) — as round 1; 20-30 min timer not checked.
- [x] R8 — PASS — grep finds only social.rs:432-433 arrive mapping.
- [x] R9 — PASS — cargo test (incl. golden) passes.
- [x] R10 — PASS — round 1: 3 runs, diff empty; only dog_art changed since.
- [x] R11 — PASS — user, asked the Ask on the Adding-a-pet wiki page: "Works". elapsed 4.5 s (answer -> shown); shown -> question line missing from history (question emitted ~14:00:2x ET)
- [x] R12, R13, R14 — PASS — round 1.
- [x] Amendment: same art style — user: "Works" (pane view); proportions re-flagged in R4 answer.
- [ ] Amendment: roll-over reads clearly — FAIL — see R4.
- cargo test, clippy -D warnings, fmt --check: clean.
- Note: ~/.cargo/bin/terminal-pet is from Oct 9, older than target/release; run `cargo install --path .` before trying it by hand.

## Amended
- 2026-10-11: roll-over in-between frames; belly near fur color; proportions right and dog cute (all user-judged).

## User said
- "Roll over needs in between frames, and the belly shouldn't be such a different color. Also, on second look, the proportions still aren't quite right. The dog doesn't look super cute"
