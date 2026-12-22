# Spec: a front-facing capybara that reads as a capybara (capybara round 3)

## Ask
"replan; the capybara still doesn't look quite right. Do more research before giving me more ideas"
- View: "Front view like cat/dog"
- Rendering: "Shaded fill like cat/dog"
- Face (all): "Wide flat nose block with two nostrils", "Long narrow half-closed eyes", "Small `n` ears at the top corners", "Flat calm mouth under the nose"
- Size: "Cat-sized, wider than tall"
- Judging (all): "Side by side with the cat and dog", "Next to a reference photo", "Live, driving it myself", "Flipbook of all poses"
- Poses: "All front-view variations"
- Coat: "Keep whatever is there now"
- Pool/bank: "Tone down the bank texture", "Soak should look like the classic bathing picture"
Previous specs (archived `PLAN-2026-10-24-cuter-capybara-relaxing-pool.md` and `PLAN-2026-10-24-capybara-riverbank-hot-spring.md`) still stand where not replaced below.

## What to build
Redraw the capybara in `src/capybara_art.rs` as a front-facing seated animal in the cat's and dog's style: a boxy head with two tiny `n` ears at the top corners, long narrow half-closed eyes high on the head and far apart, a wide flat lighter nose block with two nostril dots and a flat calm mouth, on a barrel body with stubby front feet, drawn in mixed `▓▒█` shaded cells with no grey edge. It is cat-sized and wider than tall. Every idle, key reaction and visit pose is a front-view variation of that one drawing. The bank's grass marks are thinned so the pet stands out, and the soak shows just the head above a flat `~~~~` water line with a yuzu beside it. Then the user judges it side by side with the cat and dog, against a reference photo, from a flipbook of every pose, and live.

## Facts
- Current 96x22 frame (seed 7, `plans/archive` ev22 and a fresh capture 2026-10-24): the body is a ~17-row near-square `█` slab with a `▒` edge, side view; eyes are two `·` under a `▬▬` bar at the top right, the `‿` mouth sits on a lower row away from the face, ears are a `▒▒` nub. The cat and dog at the same size face the viewer and are drawn in mixed `▓▒█` cells with large readable eyes and mouth. This is the gap the user sees.
- Capybara physical cues (Wikipedia "Capybara", 2026-10-24): "broad head", blunt muzzle with nostrils, "eyes and ears are near the top of their heads", "heavy, barrel-shaped" body, reddish-brown above turning yellowish-brown underneath, vestigial tail, hind legs slightly longer than forelegs, 4 front / 3 hind toes, slightly webbed. Japanese zoos give them hot-spring baths; birds perch on their backs.
- Drawing-tutorial cues (design.tutsplus.com "How to draw a capybara"; informal): "long, narrow eyes" are "necessary for that characteristic capybara look", "tiny round eyes at the top of the head", "narrow nose holes", "curved smile at the bottom of the muzzle", head much smaller than torso.
- Classic ASCII capybara (linguaholic.com ASCII animal generator): front face is `n_______n` ears on a rectangular head, `o     o` eyes, a `.---.`/`(_Y_)` nose block, `\_________/` jaw; bathing version is that head above `~~~~` lines. The one-line form `n[ o _ o ]n` shows the ears-rectangle-eyes-nose shorthand that reads as capybara.
- Engine anchors: feet row for all non-squid pets is the cat's paw row (3 + 68% of rows); `soak_shift` in `capybara_art.rs` sinks the body; `Pet::stage`/`visit_scale` in `capybara.rs`.

## Requirements
Body and face (replace round-2 R1-R5)
1. (user) Front view: head and chest toward the viewer, seated, same stance family as the cat and dog. Body is a barrel wider than the head; the head sits directly on it with no neck.
2. (user) Head is a rounded rectangle, wider than tall, about 55-65% of the body width; two `n`-shaped ears of 1 cell each at the top corners, in line with the eyes.
3. (user) Eyes: two long narrow half-closed eyes, each a 2-cell lid glyph over or beside a dark dot (e.g. `‾·` / `·‾` or `-·`), set high on the head (top third) and far apart (near the head's sides).
4. (user) Nose block: a lighter rectangle/oval 5-7 cells wide and 2 rows tall at the bottom of the head, with two nostril dots on its top row; a flat calm mouth (`‿` or `_`) directly under it; 1-2 whisker dots each side of the muzzle. Face parts never separate from the head in any pose.
5. (user) Shaded fill like the cat/dog: mixed `▓▒█` cells, darker back/top and lighter chest band and muzzle, outline shown by the colour change only; no `▒` grey edge cells. `--ascii`/`NO_COLOR` keep the shape and the glyph differences between looks.
6. (user) Size at 96x22: 13-14 rows tall, 22-26 columns wide, feet on the cat's paw row (3 + 68% of rows); never shorter than the cat in a visit; nothing clipped at 60x20, 86x22, 96x22, 120x40.
7. (default) Stubby front feet (`uu` pairs or `▓▓`) under the chest, hind feet hidden or peeking at the sides; no tail.
8. (user) Coat colours and the 12 `c` looks stay as they are now; only shapes change.
Poses (replace round-2 soak R11; all old idle/key requirements keep their triggers)
9. (user) Every pose is a front-view variation of the same drawing: graze = head dips 1-2 rows with a grass sprig at the mouth; nap = eyes become flat lids, `zzz` above the head, dimmed; bird = a small bird perches on the top edge of the head or back; chew (`f` melon) = melon slice at the mouth, jaw rows alternate; chin scratch (drag) = head tips toward the hand like the dog, hearts; mud roll (`space`) = body tilts and flips over 4-6 frames like the dog's roll, muddy `▒` specks after; guest startle/splat reactions kept.
10. (user) Soak: head only above a flat `~~~~` water line, the nose block and eyes visible, a yuzu `o` beside the head, steam above; the body is below the line (not drawn). It climbs out dripping (2-3 `.` motes) after the idle duration.
Bank and pool
11. (user) Bank grass marks (`, ' " \``) reduced to about a third of today's density so the pet stands out; the pool (stones, three yuzu, ripples, steam) stays as built last round.
Carried over
12. (user) Round-1 spec R1, R4, R5, R7-R10, R12-R21 (keys, idles, variants, splash visits, golden/cat byte-identity, tests, docs) unchanged; wiki/README PNGs re-rendered.
Showing
13. (user) Before asking for a verdict the worker produces: (a) one PNG of cat, dog and capybara side by side at 96x22 (`scripts/ansi2png.py`; needs Pillow, install via `uv`/pip if missing); (b) a reference photo of a seated capybara facing the camera opened beside that PNG in Firefox; (c) a flipbook PNG of every pose in R9-R10 plus the `c` looks; (d) the live pet at 96x22 in tmux for the user to drive, with each idle started on demand. Results and paths go in `plans/WORKER_NOTES.md`.
14. (default) `cargo install --path .` so `~/.cargo/bin/terminal-pet` matches `target/release`; the ev22 check sections re-run and their results read and recorded.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara.rs` and `src/capybara_art.rs`; shared engine only via the `Pet` trait, `Behavior`, `Msg`. Squid rng stream untouched; `--pet cat --seed 7 --solo` capture identical to before. `. ~/.cargo/env`; check `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check`.

## Acceptance criteria
- [ ] R1-4: 96x22 seated capture: two `n` cells on the head's top row at its corners; two lid glyphs with dots in the head's top third, at least 8 columns apart; a lighter 5-7 wide block with two nostril dots at the head bottom; a mouth glyph directly under it; whisker dots present.
- [ ] R5: `-e` capture of the body region has no `▒` grey-edge cells and uses at least two of `▓▒█`; `--ascii` and `NO_COLOR=1` differ per `c` look.
- [ ] R6-7: body bounding box 13-14 rows and 22-26 columns at 96x22, feet on row 3+0.68*rows; no clipping at 60x20, 86x22, 120x40; cat visit: capybara height >= cat height.
- [ ] R8: look colours in `src/capybara.rs` unchanged (git diff shows no colour-table edits).
- [ ] R9: flipbook PNG shows every pose with the same face parts attached to the head.
- [ ] R10: forced soak frame: head rows above a `~~~~` row, no body rows, a yuzu `o` adjacent, steam above; following frame dripping.
- [ ] R11: count of grass glyphs on the bank rows at 96x22 is at most 1/3 of today's (`plans/archive` ev22 capture).
- [ ] R12: `cargo test golden` passes; cat seed-7 diff empty; full check command clean; wiki PNGs pushed.
- [ ] R13: user sees the side-by-side PNG, the reference photo, the flipbook and drives it live, and says it reads as a capybara.
- [ ] R14: `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` identical; ev22 results in `plans/WORKER_NOTES.md`.
