# Spec: a seated side-view capybara that reads as a capybara, not a blob (capybara round 5)

## Ask
"Replan based on plans/EVAL.md" (round 4's side-view loaf failed: "This stinks. It doesn't look good at all", "It's even worse. I don't like it, redo it", "Stop sending me these. I don't like them").
- Start point: "I liked the old one, but it wasn't quite right. The form does not read as 'capybara'. Investigate." (the old one = the seated side view at 20e5261)
- Proportion: "You decide. It's just a big blob right now, which I don't like"
- Eye: "I don't care, you decide"
- Checkpoint: "Build everything, show at the end"
- What's off in 20e5261: "Body outline is a featureless slab, It looks too blocky"
- Fur: "Two tones with a dithered edge"
- Poses: "All of them, as small variations of the seated sprite"
- Judging: "One PNG: seated sprite beside a seated-capybara photo" (passes if someone who has never seen the app says "capybara" unprompted; fails if it reads as dog, bear, pig or box).
Round 1 (`PLAN-2026-10-24-capybara-riverbank-hot-spring.md`) and the round-2 hot spring (20e5261) still stand where not replaced below. Round 3 (front view) and round 4 (loaf, HEAD f885ea6) drawings are discarded.

## What to build
Redraw the capybara body in `src/capybara_art.rs` as a hand-authored seated side-view sprite (a fixed cell template scaled to the pane) rather than ellipse maths: the seated stance of 20e5261 kept, but with the silhouette cues that make a capybara: a big brick-shaped head about a third of the body length with a deep jaw and squared-off blunt snout, eye and ear at the top-back of the head, no neck, rump higher and rounder than the shoulders, a visible tucked haunch and short straight front legs, a curved not flat outline, two fur tones blending through dithered cells, every face feature a coloured block. All poses become small edits of that sprite. The worker builds everything, installs, re-renders docs, then shows one PNG of the seated sprite next to a seated-capybara photo.

## Facts
- Wikipedia "Capybara" (fetched 2026-10-24): 106-134 cm long, 50-62 cm at the withers; barrel body, broad head, blunt muzzle, eyes and ears near the top of the head, hind legs slightly longer than forelegs, vestigial tail, reddish-brown above turning yellowish-brown underneath.
- Round-4 worker notes: the canvas is fg-only, so any non-block glyph inside the body shows as a dark hole; cells are ~2:1 tall, so N cells wide x M tall looks like N:2M on screen.
- Why 20e5261 reads as a blob (my analysis of `capy-r2-before-after-96x22.png`): the body is a straight-sided slab with a `▒` grey rim; the head is small, pointed and dog-like with a `▬▬` eye hole; no haunch, no neck step, no belly curve; legs are 1-2 cell stubs. Searched the web for side-profile drawing rules (clip-studio tips 8415 and others, 2026-10-25): nothing concrete beyond "oval body, smaller round head, short legs", so the silhouette rules below are my defaults from the photo and Wikipedia, unverified.

## Requirements
Body (replace round-4 R1-R6 and round-1 R2-R3)
1. (default) Hand-authored sprite: a seated side view, facing the pool (left), stored as a cell template (rows of tone indices, at least 36 cols x 16 rows at 1x) in `src/capybara_art.rs`; drawn by nearest-neighbour scaling to the target height (round-1 size rule: feet on the cat's paw row, body 70-81% of the pane height, never shorter than the cat, never clipped at 60x20, 86x22, 96x22, 120x40). Screen aspect of the seated sprite about 1.4-1.6:1 wide:tall (cells about 2.9-3.2:1).
2. (default) Head: a brick, length about 1/3 of the total sprite width, height about 55% of the body height; top flat; front edge vertical and blunt with the bottom front corner squared (deep jaw); it sits forward of and above the chest with no neck taper: the head's back-bottom edge merges straight into the shoulder.
3. (default) Face, all block cells: eye = one dark `█` cell on the head's top row, about 40% back from the snout, with one lighter cell directly behind it (highlight); ear = one dark `▀` cell on the row above the head at the back corner; nostril = one dark `▄` cell at the top front corner of the snout; a lighter 1-row chin strip along the bottom of the head. No `· ‿ n o -` inside the body in any pose; `--ascii`/`NO_COLOR` keep the silhouette.
4. (user: "featureless slab", "too blocky") Outline: no straight vertical side longer than 3 rows and no straight horizontal top longer than 1/3 of the width; rump a rounded arc higher than the shoulders by 1-2 rows; belly a gentle convex curve; a lighter haunch disc (tucked hind leg) on the rear third, about 1/3 of the body height; chest drops to the ground in front of the haunch; two front legs as 2-cell-wide straight columns with a darker foot row; one hind foot pad showing under the haunch. No tail. No `▒` grey rim: the outline is the colour change against the background.
5. (user) Fur: two tones per `c` look (colour tables unchanged): back tone on the top ~55%, belly tone below, with a 1-2 row transition of `▓`/`▒` cells in the back tone over the belly tone; the haunch and chin use the belly tone.
Idle motion
6. (default) Blink: eye cell takes the fur tone for ~0.3 s every 4-8 s (no rng draw, as round 4). Breathing: the back's top row rises a half-cell for ~0.8 s every ~3 s. Ear flick: the ear cell shifts one column for one frame every 10-20 s.
Poses (replace round-4 R9; triggers from round-1 R5-R13 unchanged)
7. (user: all of them) Each pose is a small edit of the sprite: graze = head rows shift down 1 and a green sprig cell at the snout; nap = eye cell fur tone, sprite dimmed, `zzz` above the head outside the body; bird perches on the rump; melon (`f`) = slice cell at the snout, chin strip alternates 2 rows; chin scratch (drag) = head shifts up 1 and toward the hand, hearts outside the body; mud roll (`space`) = sprite rotates in 4-6 frames onto its back and returns, `▒` mud specks after; soak = sprite lowered so only the head and top of the back are above the water line, yuzu beside the nose; drips after. Eye, ear, nostril stay attached to the head in every frame.
Carried over
8. (user) Round-1 R1, R4-R21 (keys, idles, variants, splash visits, golden/cat byte-identity, tests, docs) and round-2 hot spring/bank (R6-R11) unchanged; round-1 R18 visit rules kept (guests never overlap the capybara). Round-4 `CAPY_LOAF` env var removed; `CAPY_IDLE=` kept.
9. (user: build everything, show at the end) No mid-build checkpoint. The worker finishes poses, tests, docs/wiki PNGs and `cargo install --path .`, then renders `plans/stills/capy-r5-seated-96x22.png` and a seated-capybara photo (public URL recorded in `plans/WORKER_NOTES.md`) into one side-by-side PNG and opens that single PNG in Firefox. Nothing else is shown.
10. (default) Size test updated to the sprite's rules (R1); a test asserts no non-block glyph inside the body bounding box for seated, graze, nap, melon, soak frames.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara.rs` and `src/capybara_art.rs` only, via the `Pet` trait; squid rng stream untouched; `--pet cat --seed 7 --solo` capture identical to HEAD. `. ~/.cargo/env`; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check`.

## Acceptance criteria
- [ ] R1: 96x22 seated capture: feet row = 3+0.68*rows; height 70-81% of the pane and >= cat height; cell bbox w/h between 2.8 and 3.3; no clipping at 60x20, 86x22, 120x40.
- [ ] R2: head columns = 30-36% of the sprite width; leftmost column a vertical run from the head's top row to the jaw's bottom row; no column between head and shoulder narrower than the head's bottom row.
- [ ] R3: exactly one dark `█` eye cell with a lighter cell behind it on the head's top row; one `▀` ear cell above; one `▄` nostril at the snout's top front; `grep` of the body region for `· ‿ n o -` finds none in every pose frame.
- [ ] R4: no straight vertical outline run > 3 rows; top row run <= 1/3 width; rump top 1-2 rows above the shoulder top; a lighter haunch region on the rear third; two 2-wide leg columns with a darker bottom row; no `▒` in the back tone's colour along the rim.
- [ ] R5: `src/capybara.rs` colour tables unchanged in `git diff`; `-e` capture shows two fur tones with `▓`/`▒` cells between them.
- [ ] R6: 40 one-second captures: eye cell changes >= 2 times, back top row changes >= 5 times, ear column changes >= 1 time.
- [ ] R7: forced `CAPY_IDLE` and key frames (graze, nap, bird, melon, drag, roll, soak, drip): eye/ear/nostril adjacent to head cells in each.
- [ ] R8-R10: `cargo test` green incl. golden; cat seed-7 diff empty; clippy/fmt clean; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet`; wiki pushed; `plans/stills/capy-r5-seated-96x22.png` beside the photo as one PNG, photo URL in WORKER_NOTES; user verdict "capybara".
