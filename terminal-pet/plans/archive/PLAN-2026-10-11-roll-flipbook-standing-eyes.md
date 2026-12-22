# Spec: revert the squid eye change (narrow-pane clamp only); remake the dog roll-over as hand-drawn frames; standing dog matches the seated dog

## Ask
"Replan based on plans/EVAL.md" — EVAL round 4 (2026-10-11) left open: squid eye change rejected; roll-over "basically unchanged", remake from the ground up; standing/walking/rolling dog proportions don't match the seated dog the user likes; R8 (visits) and R12 (cat identical) blocked.

User said (eval):
- "Roll over looks weird still. It's basically unchanged from when I originally said it looks weird. It needs to be remade from the ground up"
- "Works, but the proportions don't look quite right-- the dog lookswrong when its walking / rolling over compared to when its sitting down (which I like)"
- "Eyes are totally wrong-- revert the change. The eyes were the correct size at all other sizes, and now they're wrong. A fix for this one obscure bug shouldn't mess up the eyes at all other sizes. The eyes also still don't look right at the particular size."

Answers:
- Squid eyes: "Revert + narrow-only clamp" — old formula untouched where it worked; shrink only when two old-size eyes cannot fit the head.
- Roll-over: "Hand-drawn flipbook frames" — 4–6 purpose-drawn poses scaled to the seated dog, head stays the seated dog's big face.
- Standing dog: "Same head, stocky body" — seated head at the same size, body ≈ 1.3× head width, legs ≈ half body height, total height ≈ seated height.
- Verify: "Flipbook capture" — all roll frames side by side plus seated-vs-standing at 120x40, in wiki/images, shown before the live loop. Distrust: any upright-torso frame or a head smaller than the seated head.
- Roll timing: "You decide, whatever looks natural. I'll have to see for myself"
- Side-view head: "Turn toward the goal" — front face when idle/sniffing, profile while walking or chasing a ball.
- Wiki: "Re-shoot all dog images"
- Blocked checks: "Both" (R8 visits, R12 cat identical).

## What to build
Put the squid's pre-9cec593 eye code back so every size that was right is byte-identical to before, adding only a clamp that engages when the head is too narrow for two old-size eyes (the ~40-column pane). Throw away the dog's rig-transformed roll-over and replace it with a set of hand-drawn lying poses derived from the seated dog's shapes and size, played as a flipbook with natural timing. Rebuild the standing side view so it reads as the same dog that was sitting: same head drawing and size, stocky body, short legs, equal total height, head facing the viewer when idle/sniffing and in profile when walking or chasing. Prove it with still comparison images before live loops, re-shoot every dog wiki image, and close the two blocked checks.

## Facts
- Commit 9cec593 (`src/art.rs`) replaced `rx = if g.hh <= 4 {2} else {g.hh-1}` and `inset = if ry==1 {hwh*0.95} else {hwh - rx*0.4}` with `eye_box()` (eye ≤ head_w/4) and changed the golden hash 5248091251924366442 → 633903244474675514. Reverting the eye code returns the old hash (verified by reading the diff 2026-10-11).
- `src/dog_art.rs`: `Rig` (side view, line 209), `draw_sit` (line 777, seated front view, height-driven: 0.68*h capped by rows above fence, width min(1.2H, 0.32w)), `draw_lying` (line 1032, roll-over built by flattening the Rig — this is what the user rejected). `DogPose.roll` 0..1 drives it from `src/dog.rs:659` (pet reaction, ease in/out over `r.dur`).
- Wiki images still showing the old standing dog per WORKER_NOTES: dog-hosts-squid, dog-bark-*, dog-chases-mouse, dog-shakes-off-ink.
- Old plan → `plans/archive/PLAN-2026-10-11-dog-sits-tall.md`; eval → `plans/archive/EVAL-2026-10-11-dog-sits-tall-round4.md`.

## Requirements
1. (user) Squid eyes: the pre-9cec593 eye formula (rx from head height, inset from hwh) is restored verbatim; `eye_box` and `eyes_fit_the_head_at_all_sizes` as written are removed.
2. (user) Narrow-only clamp: only when `inset + rx` would exceed the head half-width on the eye row does rx shrink (and inset move inward) until both eyes fit inside the head without touching. At 80x24, 120x40, 200x50 and 300x80 solo, rx and inset equal the pre-9cec593 values (unit test compares against those literals); at 40x40 the eyes are inside the head, symmetric, ring/centre/shine visible.
3. (user) Golden: the solo squid golden hash goes back to 5248091251924366442 and stays there (the clamp must not fire at the golden size). No change to the squid rng stream.
4. (user) Roll-over remade: `p` plays a flipbook of distinct hand-drawn poses, none produced by transforming the standing Rig: seated → tipping sideways → lying on side, legs out sideways → on back, four legs up, belly showing, head lolled → lying on the other side → seated. Every lying pose uses the seated dog's head drawing and size (big face, shiny eyes, blush, nose) and the seated dog's width/height scale; no frame has an upright torso or a head smaller than the seated head.
5. (default) Roll timing ≈ 4 s total: tip ~0.7 s, side ~0.5 s, belly-up ~1.5 s with legs wiggling and tongue out, side ~0.5 s, sit ~0.7 s; user will judge live and may change it.
6. (user) Standing side view rebuilt to match the seated dog: head is the seated head drawing at the seated size; body length ≈ 1.3× head width; legs ≈ half the body height, thick as today's; total standing height within 10% of the seated height in the same pane; breed palette and markings as seated.
7. (user) Side-view head faces the viewer (both eyes, blush, nose) when the dog is standing still, sniffing or digging; turns to profile (one shiny eye, muzzle toward travel direction) while walking, chasing a ball, biscuit or toy mouse, or tail-spinning. The switch follows movement direction, no snap mid-frame beyond one cell.
8. (carried) Standing view: nothing below the belly line between the legs except the legs; belly underline in fur color; far legs in fur color one column offset.
9. (carried) Default idle pose remains the seated front view; stands only for walk/sniff/dig/fetch/chase/spin/roll; sits back down after. Seated geometry unchanged.
10. (user) Comparison stills before live review: `wiki/images/dog-roll-flipbook.png` (every roll pose side by side, one capture per pose at 120x40 stitched) and `wiki/images/dog-seated-vs-standing.png` (seated, front-facing stand, profile walk side by side at 120x40). Both linked from `Dog.md`; paths listed in `plans/WORKER_NOTES.md` for the evaluator to show first.
11. (user) Wiki: every `wiki/images/dog-*.png` re-shot with the new drawings (including dog-hosts-squid, dog-bark-*, dog-chases-mouse, dog-shakes-off-ink, dog-three-panes, dog-full-width); `docs/dog-pet.png` re-shot; wiki committed and pushed on `master`.
12. (user, carried R8) Visits: a cat visiting the dog yard and a dog visiting the cat room, 120x40, both pets fully visible, dog guest drawn seated; the squid guest in the yard likewise.
13. (user, carried R12) Cat byte-identical: build commit aef612a (pre-dog-redraw) and current head, capture `--pet cat --seed 7 --solo` 120x40 at the same tick (same sleep after launch); diff empty; command and output in WORKER_NOTES.md.
14. (default) `--ascii` and `NO_COLOR=1` dog through `p`, space, `f`, `c` across all breeds: no panic, roll frames render.
15. (default) Guests: `Pet::guest_fit` still places guests next to the seated dog; lying dog does not overlap the doghouse at 120x40.

## Constraints
- Rust, crossterm + ratatui + rand 0.9, as in the repo; no new crates.
- Engine never matches `Kind::Cat`/`Kind::Dog`; dog changes in `src/dog.rs`/`src/dog_art.rs`; squid eye change only in `src/art.rs` drawing code; never touch the squid rng stream.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` pass; `cargo install --path .` before hand checks.

## Acceptance criteria
- [ ] R1–R3: `git diff 1621956 -- src/art.rs` shows only the clamp addition around the eye block; `cargo test golden` asserts 5248091251924366442 and passes.
- [ ] R2: unit test with literal pre-change (rx, inset) per size passes; 40x40 squid capture reviewed, eyes inside head with ring/centre/shine.
- [ ] R2: squid captures at 80x24, 120x40, 200x50 identical (`diff`) to captures from build 1621956 at the same tick.
- [ ] R4–R5: flipbook image reviewed: 5–6 distinct poses, horizontal spine in all lying frames, seated-size head; live `p` loop at 120x40 runs ~4 s.
- [ ] R6–R7: seated-vs-standing image reviewed; heights measured from captures within 10%; fetch loop shows profile head while running, front face when stopped.
- [ ] R8: standing capture in every breed via `c` shows only legs below the belly line.
- [ ] R9: `--seed 1 --solo` several minutes: seated between actions.
- [ ] R10–R11: `git -C wiki log origin/master -1` has the re-shoot commit; `ls -t wiki/images/dog-*.png` all newer than the plan; Dog.md links both comparison images.
- [ ] R12: two 120x40 visit captures, both pets fully visible.
- [ ] R13: diff output empty in WORKER_NOTES.md with the exact commands.
- [ ] R14: `--ascii` and `NO_COLOR=1` runs stay alive through the key sequence.
- [ ] R15: 120x40 `p` capture: lying dog clear of the doghouse.
