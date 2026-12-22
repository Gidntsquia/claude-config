# Eval — 2026-10-08 — pet the squid with the mouse (round 2)
Verdict: rerun worker

## Fix next
1. Scrolling over the mantle/head does nothing; only scrolling over the tentacles ruffles. See the amendment in PLAN.md: mantle should wobble and the tentacles flutter.

## Criteria
- [x] R1 --no-mouse / selection — PASS — `--help` lists it; user confirmed last round
- [x] R2 clean exit — PASS — user confirmed last round
- [x] R3 misses do nothing — PASS — last round tmux; unchanged
- [x] R4 drag hearts along path — PASS — tmux: 10 hearts after a 25-cell drag
- [x] R5 boop — PASS — tmux: body dips and springs back over frames, 1 heart, "Boop!"; user: "Works"
- [x] R6 stroke — PASS — tmux: eyes closed, 10 hearts, lean, "Blub blub ♥"; user: "Works"
- [ ] R7 ruffle — FAIL — tmux over tentacles: ripple, 0 hearts, "Hehe~"; user: "Nothing happens when I ruffle the mantle. The tentacles work, though"
- [x] R8/R9 — PASS — unit tests; right-click/hover did nothing last round
- [x] R10/R11 cap, `f` during drag — PASS — unit tests
- [x] R12 guest — PASS — user confirmed last round
- [x] R13 resize mid-drag — PASS — unit test
- [x] R14 seed frames unchanged — PASS — golden test passes
- [x] R16 large eyes — PASS — user confirmed earlier
- [x] Tests (47), clippy, fmt pass. Installed binary is built from HEAD (1:05 PM ET, clean tree) but is not byte-identical to target/release (separate build).

## Amended
- Mantle scroll: mantle wobbles under the pointer and tentacles flutter, "Hehe~" (replaces R7's tentacles-only scope).

## User said
- Boop: "Works"
- Stroke: "Works"
- Ruffle: "Nothing happens when I ruffle the mantle. The tentacles work, though"
- Overall: "Not yet"
- Mantle scroll should do: "Both" (ripple the mantle and flutter all tentacles)
