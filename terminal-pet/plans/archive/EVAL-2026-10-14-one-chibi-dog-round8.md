# Eval — 2026-10-14 — one chibi dog in every frame (round 8)
Verdict: rerun worker

## Fix next
- Side-to-front turn (after fetch/catch and after the roll): only the head turns; the body should turn with it.
- That turn is too slow; it should be a quick in-between frame.

## Criteria
- [x] Amendment: roll in side view — PASS — user: "Yes" (Roll window, `p` every 5 s). Elapsed 2.13 s (answer -> shown); question emitted 09:31:39.394 ET (shown -> question 2.42 s)
- [x] Amendment: walk eye keeps its shine — PASS — user: "Works" (Walk window). Elapsed 1.95 s (answer -> shown); question emitted 09:33:14.104 ET (shown -> question 2.42 s)
- [ ] Amendment: smooth side-to-front turn — FAIL — user: "No, the turning of the head should happen with the body as well, and it's too slow in general..." (Turn window). Elapsed 1.93 s (answer -> shown); question emitted 09:33:33.070 ET (shown -> question 2.21 s)
- [x] Ask: same chibi dog in every animation — PASS — user: "Works" (All window: p, fetch, catch, `c`). Elapsed 1.77 s (answer -> shown); question emitted line not logged for the last item
- [x] R1–R9 — PASS in round 7/earlier; no contrary evidence this round
- [x] R10 — PASS — golden test asserts 5248091251924366442 (src/art.rs:973), passes; cat/squid/art diff 0 lines
- [ ] R10/R11 3-min `--seed 1 --solo` run — BLOCKED — still running at write time: `bash plans/ev8_checks.sh` (output plans/ev8_solo_*.txt)
- [x] R12 — PASS — `--ascii` (0 non-ASCII lines) and `NO_COLOR=1` alive through p/space/f + `c` ×11
- [x] R13 — PASS — wiki origin/master aaa1e82 (2026-10-14 09:21 ET) re-shoot, in sync
- [x] Checks — PASS — cargo test 87 passed, clippy clean, fmt clean

## Amended
- Side-to-front turn: body turns with the head, as a quick in-between frame.

## User said
- "Yes. Also, when transitioning from side to front, the whole body needs to transition from side to front, not just the head. Rught now, it looks a bit weird"
- "Works"
- "No, the turning of the head should happen with the body as well, and it's too slow in general. The speed of the turn should be fast still-- the turning is just a in-between frame to make it look more natural"
- "Works"
