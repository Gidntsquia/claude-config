# Eval — 2026-10-08 — pet the squid with the mouse
Verdict: rerun worker

## Fix next
1. Boop and stroke feel the same to the user. Click the head, then drag across the body: there's no clear difference between them.
2. Ruffle has no visible effect. Scroll over the tentacles in a real terminal: no ripple/flutter shows (only "Hehe~" in headless capture).
3. Installed binary was the 2:38 AM pre-revert build; refreshed with `cargo install --path . --force` this round. Workers must reinstall after every commit.

## Criteria
- [x] R1 --no-mouse / selection — PASS — user: "Works"
- [x] R2 clean exit — PASS — user: "Works"
- [x] R3 misses do nothing — PASS — tmux: click on water and right-click/hover gave no hearts and no message
- [x] R4 drag hearts along path, none after 1 s — PASS — 10 hearts along a 20-cell drag, 0 at 1.3 s after release
- [ ] R5 boop — FAIL — tmux showed bounce (eye row 18→19→18), 1 heart, "Boop!"; user: "Boop and stroke feel the same"
- [ ] R6 stroke — FAIL — tmux: eyes closed, hearts; user: "Boop and stroke feel the same"
- [ ] R7 ruffle — FAIL — user: "ruffle doesn't have a visible effect"
- [x] R8/R9 drag off / right-click / hover — PASS — unit tests; right-click+hover did nothing in tmux
- [x] R10/R11 cap, `f` during drag — PASS — unit test caps 20 boops; `f` mid-drag gave "Yum!" in tmux
- [x] R12 guest — PASS — user: "Works"
- [x] R13 resize mid-drag — PASS — unit test
- [x] R14 seed frames unchanged — PASS — golden test passes
- [x] R16 large eyes — PASS — user: "Works, already fixed in a previous session"
- [x] Tests (47), clippy, fmt pass; installed binary byte-identical to target/release after reinstall

## User said
- Build: "Install current code"
- Gestures: "Boop and stroke feel the same, and ruffle doesn't have a visible effect"
- Big eyes: "Works, already fixed in a previous session"
