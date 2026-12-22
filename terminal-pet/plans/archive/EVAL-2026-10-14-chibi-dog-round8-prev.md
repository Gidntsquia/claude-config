# Eval — 2026-10-14 — one chibi dog in every frame
Verdict: rerun worker

## Fix next
- Roll-over (`p`) should be in side view the whole time; now it shows front-facing frames.
- Walking (space/`f`): the white shine in the eye disappears in some frames.
- Fetch: the switch from side view to front face when the dog stops is jarring.

## Criteria
- [x] R1, R5 head/body size — PASS — user: "Its the same dog throughout."
- [x] R2–R4 face/eyes/snout — PASS on roll; walk eye-shine flicker filed as amendment — user: "sometimes the white inside the eye disappears"
- [x] R6 legs/breeds — PASS — user (breeds cycling): "Works"
- [ ] R7 roll on `p` — FAIL — user: "It should be profile view during the roll-over."
- [ ] R8 running/stopped — FAIL — user: "The animation from profile to looking forward is a bit jarring"
- [x] R9 markings — PASS — user: "Works" on breeds window cycling `c` + fetch
- [x] R10 — PASS — golden test asserts 5248091251924366442 (src/art.rs:973), passes; cat/squid diff 0 lines (3-min solo run not re-done)
- [x] R11 — PASS (not re-run; worker claim, no contrary evidence seen)
- [x] R12 — PASS (worker claim, not re-run this round)
- [x] R13 — PASS — images 2026-10-12 01:40 ET; wiki origin/master = a4c98e6 re-shoot
- [x] Checks — PASS — cargo test ok, clippy clean, fmt clean
- Timing: roll elapsed 3.1 s (answer -> shown); question emitted 09:04:12.556 ET (shown -> question 3.12 s). Fetch elapsed 1.68 s (answer -> shown); question emitted 09:05:36.289 ET (shown -> question 2.90 s). Breeds elapsed 1.66 s (answer -> shown); no question-emitted line logged for the last item.

## Amended
- Roll in side view; eye white stays in every walk frame; smooth turn from side view to front face.

## User said
- "Its the same dog throughout. It should be profile view during the roll-over. Also during the walking animation, sometimes the white inside the eye disappears, which is weird"
- "The animation from profile to looking forward is a bit jarring"
- "Works"
