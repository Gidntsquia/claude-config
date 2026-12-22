# Spec: a chill resting-loaf capybara in side view (capybara round 4)

## Ask
"Replan based on the worker notes" (round 3's front view was stopped: "This looks totally wrong"; the worker notes say the original side view at 20e5261 was the user's favourite and that bare glyphs show as black holes in the fur).
- Direction: "Side view— give me more options on how to make it more realistic"
- Face cells: "Coloured block cells only"
- Side fixes: "It needs to look like a chill capybara"
- Judging: "Next to a reference photo"
- Silhouette: "Resting loaf, 2.5:1"
- Head: "Long box, flat top, deep flat snout"
- Eye and ear: "Eye: one dark `▄` lower-half cell on the top row of the head", "Ear: one dark cell raised above the head's top back corner", "Slow blink every 4-8 s", "Lighter yellow-brown underside band"
- Show first: "Seated frame beside a side-view photo, then stop for a verdict"
- Reject-if list: "None of these" (no extra distrust rules beyond the above).
Round 1 (`PLAN-2026-10-24-capybara-riverbank-hot-spring.md`) and the round-2 hot spring/soak work in 20e5261 still stand where not replaced below. The round-3 front view (uncommitted diff in `src/capybara.rs`, `src/capybara_art.rs`) is discarded.

## What to build
Start from 20e5261 (`git checkout -- src/capybara.rs src/capybara_art.rs`) and redraw the capybara body in `src/capybara_art.rs` as a side-view resting loaf: a long low barrel about 2.5x wider than tall with the belly on the ground and only two front paw pads showing, a long box head with a flat top and a deep flat snout set level with the back, a half-cell slit eye and a one-cell ear high at the back, a lighter yellow-brown underside band, drawn entirely in coloured block cells so no bare glyph leaves a dark hole in the fur. It blinks slowly. The worker draws the idle frame first, opens it beside a side-profile capybara photo, and stops for the user's verdict before adapting any pose.

## Facts
- Wikipedia "Capybara" (fetched 2026-10-24): 106-134 cm long, 50-62 cm at the withers (about 2.2:1), "heavy, barrel-shaped body", "broad head", "muzzles are blunt, with nostrils", "eyes and ears are near the top of their heads", hind legs slightly longer than forelegs, tail vestigial, "reddish-brown fur on the upper part of its body that turns yellowish-brown underneath".
- design.tutsplus.com "How to draw a capybara" (fetched 2026-10-24): torso = big circle + spiral back + belly curve, head "much smaller than the torso", muzzle a smaller circle on the head, "long, narrow eyes are necessary for that characteristic capybara look", "narrow nose holes and a curved smile at the bottom of the muzzle"; no ear placement given.
- Worker notes round 3: the canvas is fg-only (`Canvas::put(x, y, ch, Rgb)`, no bg), so `·` `‿` `n` cells read as black holes; the 13-14 row x 22-26 col front view looked taller than wide at 2:1 cells. The user preferred the original side view (20e5261) over every redesign so far.
- 20e5261 at 96x22: side view, body a near-square `█` slab with `▒` edge, pointed head, `▬▬`/`·` eye, `‿` mouth on a separate row (`plans/stills/capy-r2-before-after-96x22.png`).

## Requirements
Body (replace round-1 R2-R3 and round-3 R1-R8)
1. (user) Side view, facing the pool (left), as at 20e5261. Resting loaf: body outline about 2.5:1 wide:tall in cells (at 96x22 about 30-34 cols x 12-13 rows incl. head; at 60x20 at least 18x7), belly on the ground row (the cat's paw row, 3 + 68% of rows), back a gentle arch highest over the shoulder, rump rounded down to the ground at the rear, no hind legs visible; two front paw pads (2 cells each, lighter) under the chest. No tail.
2. (user) Head: a long box, about 1/3 of the body length and the same height as the back, top line straight and level with the back (no dip), front edge vertical and flat (deep snout, no taper). Nose: a lighter 2x2 patch at the top front corner with one dark nostril cell. Chin: a 1-row lighter strip along the bottom front of the head.
3. (user) Eye: one dark `▄` lower-half cell on the head's top row, about 2/5 of the head length back from the snout; the cell's upper half is fur colour (half-closed slit). Ear: one dark cell raised one row above the head's top row at the back corner.
4. (user) Every body and face cell is a coloured block (`█ ▓ ▒ ▀ ▄`); no bare glyph (`· ‿ n - o`) sits inside the body outline in any pose. `--ascii` and `NO_COLOR` keep the silhouette and the glyph differences between looks.
5. (user) Colour: reddish/tan back (per `c` look, colour tables unchanged) and a lighter yellow-brown band on the bottom third of the body and the chin. Outline shown by colour change only; no `▒` grey edge.
6. (default) Size: 70-81% of the pane height is no longer required; the loaf is at most the cat's height and never clipped at 60x20, 86x22, 96x22, 120x40. In a visit guests never overlap it (round-1 R18 rules kept).
Idle motion
7. (user) Slow blink: every 4-8 s (rng in the capybara stream only) the eye cell becomes fur colour for one frame (~0.3 s) then returns.
8. (default) Breathing: the back's top row rises by a half-cell for one frame every ~3 s; nothing else moves while seated.
Poses (replace round-3 R9-R10; every trigger from round 1 R5-R13 unchanged)
9. (default) Each pose is a variation of the loaf: graze = head dips one row with a grass sprig cell at the snout; nap = eye slit closed, dimmed, `zzz` above the head (outside the body); bird perches on the back; melon (`f`) = slice cell at the snout, jaw strip alternates; chin scratch (drag) = head lifts one row toward the hand, hearts outside the body; mud roll (`space`) = loaf rocks onto its back over 4-6 frames, `▒` mud specks after; soak = head and top of the back above the water line as at 20e5261 with the yuzu beside the nose; dripping after.
10. (user) Order of work: idle frame first; the worker opens `plans/stills/capy-r4-seated-96x22.png` and a side-profile capybara photo (any public one; URL recorded) in two Firefox windows, writes both paths in `plans/WORKER_NOTES.md`, and stops for the user's verdict before any pose work. Poses follow only after approval.
Carried over
11. (user) Round-1 R1, R4-R21 (keys, idles, variants, splash visits, golden/cat byte-identity, tests, docs) and round-2 hot spring/bank (R6-R11) unchanged; size test adjusted to the new height; wiki/README PNGs re-rendered after approval.
12. (default) `cargo install --path .` so `~/.cargo/bin/terminal-pet` equals `target/release`; `CAPY_IDLE=` on-demand idles kept.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara.rs` and `src/capybara_art.rs` only, via the `Pet` trait; squid rng stream untouched; `--pet cat --seed 7 --solo` capture identical. `. ~/.cargo/env`; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check`.

## Acceptance criteria
- [ ] R1: 96x22 seated capture: body bounding box width/height >= 2.3 (cells); bottom row of the body is row 3+0.68*rows; no cells below it except paw pads; no column of fur cells below the belly line at the rear.
- [ ] R2: head rows' top row equals the back's top row; the leftmost body column is a full vertical run of head cells (flat snout); a lighter 2x2 patch with one dark cell at the top front corner.
- [ ] R3: exactly one `▄` eye cell on the head's top row; one dark cell one row above the head at its back corner.
- [ ] R4: `grep` of the captured body region for `· ‿ n o -` finds none in idle, graze, nap, melon, drag, roll and soak frames.
- [ ] R5: `src/capybara.rs` colour tables unchanged in git diff; `-e` capture shows two fur tones plus a lighter bottom band.
- [ ] R6: no clipping at 60x20, 86x22, 96x22, 120x40; capybara height <= cat height at 96x22.
- [ ] R7-8: 30 one-second captures show the eye cell change at least twice and the back's top row change at least five times.
- [ ] R9: forced `CAPY_IDLE` and key frames each keep the eye, ear, nose patch attached to the head.
- [ ] R10: `plans/WORKER_NOTES.md` has the still path and the photo URL, and the worker's notes record stopping before poses.
- [ ] R11-12: `cargo test` green incl. golden; cat seed-7 diff empty; clippy/fmt clean; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` identical; wiki pushed after approval.
