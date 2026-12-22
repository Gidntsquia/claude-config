# Spec: capybara animations drawn frame by frame, no morph, checked against real video (capybara round 7)

## Ask
"Replan based on plans/EVAL.md" (round 6 failed: "The in between frames look weird and not right. All the animations in general aren't quite right").
- Transitions: "Hand-drawn keyframes"
- What's wrong: "Too few frames / jerky", "Shapes don't read as a capybara"
- Judging: "Real capybara video" and "The dog and cat's feel"
- Scope: "All six" (walk, graze, lie, soak, roll, stretch)
- Walk: "8-frame cycle at 10 fps"
- Shapes: "Standing/walking body re-traced", "Soak body sits in the water", "Smaller standing sprite", "Graze head stays a head", "Pool needs to be increased in size"
- Reference: "Wikimedia Commons capybara clip"
- Hand-over: "One GIF per animation, in order"
Round 6 R1-R4 (sextant sprites, tracer, seated sprite, tones) and R9-R12 stand; round-1 keys/variants/visits and round-2 hot spring stand. Round 6 R5-R8 motion is replaced below. The SDF morph is removed.

## What to build
Replace the capybara's computed in-between frames with drawn ones: every frame the pet shows is a hand-made (traced or hand-cleaned) sextant template that looks like a capybara on its own. Standing/walking gets a re-traced body with the head attached and short legs, no taller than the seated sprite; the walk is an 8-frame stride at 10 fps along a bank with a bigger pool; graze keeps the head a head; soak sits in the water with the water line over the body; roll and stretch are drawn frame sets. Each animation is checked beside frames from a CC capybara video and judged for the same clarity and snap as the dog and cat; the worker hands over one GIF per animation and waits for the user's verdict before the next.

## Facts
- Round 6 GIF (`plans/stills/capy-r6-idle.gif`, viewed as a 40-frame sheet): seated→standing and graze frames show blobs (a lump on the back, a bear-like head), the standing sprite is ~80% of the pane wide at 96x22 and the walk range is 6 columns (turn once a second), the soaking body stands above the pool rim with only the muzzle in the water.
- `src/capybara_art.rs` 1221 `fn sdf`, 1345 morph between `Sil` pairs; `RigPose` (945) draws legs on the standing torso (573, "head cut off at the neck"). These are what the plan removes.
- Shared idle cadence `src/app.rs`: `next_idle = t + rng.random_range(10.0..25.0)`; draw rate is the app's existing tick (worker checks it supports 10 fps frame stepping; if not, frame index = floor(t*10) inside the behaviour).
- Commons video: a search found no walking `.webm`; the only Commons capybara video surfaced was a 2009 Ueno Zoo `.ogv` (CC BY-SA 3.0, yawning). Unverified; the worker searches Commons `Category:Videos of Hydrochoerus hydrochaeris` (and Muybridge's PD "Capybara walking" plate as fallback for the walk) and records URL + licence in `plans/WORKER_NOTES.md` and the wiki.
- `ffmpeg` installed (frame extraction, GIF assembly); PNGs via the Playwright HTML route (`plans/r6/shot.js`); `scripts/ansi2png.py` draws sextant cells.

## Requirements
Frames (user: hand-drawn keyframes; shapes)
1. (user) Every drawn frame of the capybara is a template from a fixed set in `src/capybara_art.rs` (or a template plus a whole-sprite offset/mirror). No runtime blending, SDF, warp or morph between silhouettes; `sdf`, `head_follow`/`NECK_FADE` and the `RigPose` leg compositor are deleted. A template may be produced by `scripts/trace_capy.py` from a photo or video frame, then hand-cleaned; what ships is the committed rows.
2. (user: re-traced) Standing/walking template: head attached to the body with a continuous back line from crown to rump, blunt square muzzle, short legs (leg height <= 1/3 of body height), traced from a standing side-view photo or a video frame. Standing height = seated height (same feet row, same top row ±1 cell); width <= 1.5x the seated width; at 96x22 the standing sprite is <= 45% of the pane width.
3. (user: pool bigger) Pool spans >= 45% of the pane width at every size (60x20, 86x22, 96x22, 120x40), still running past the left edge; the walk range on the bank (pool edge to right margin) is >= 2 sprite widths at 96x22 so a stride can be seen without a turn.
4. (user: soak) Soaking template is drawn so the water surface row crosses the body: only the head (eyes, ears, nose) and the top of the back show above the water line; the water glyphs are drawn over the submerged part; nothing of the body is above the pool rim row except that. Enter/exit: 3 drawn frames each (wade in: standing at rim → half down → soaking; out reversed with drips).
5. (user: graze) Graze = 3 drawn head-down frames (standing → head half down → muzzle at grass) with ear, eye and muzzle each in their place in every frame; the back slopes to the head with no lump; chew = alternate the last two frames at 2 fps with the sprig.
Pose changes (user: hand-drawn; too few frames)
6. (user) seated↔standing: 3 drawn in-betweens (front legs straightening, rump rising) shown at 10 fps (~0.4 s total). standing↔lying: 3 drawn in-betweens (front legs fold, chest down, hind legs out). seated↔lying goes through standing. Nap = lying frame with the lid row and `zzz` (as round 6).
Motion (user: 8-frame, 10 fps; all six)
7. (user) Walk: 8 templates per stride (each leg swings through: contact, pass, lift for both pairs), played at 10 fps, body bobs 1 sextant row on frames 3 and 7; ~1 stride/s; speed 4 cells/s (default); turn = mirror + 1 frame standing; the capybara walks the whole bank (R3) before turning; ends seated via R6.
8. (user) Roll (`space`): 7 drawn frames at 10 fps: standing → leaning → side → on-back → side → leaning → standing, every frame a capybara with legs visible; `▒` specks after (round 6). Stretch: 4 drawn frames (standing → front legs forward, rump up, mouth open → hold → back), then return.
9. (default) Wiggles kept from round 6 (turn, shiver, ear shake, yawn, blink, breathing) but each as 2-4 drawn frames or whole-sprite offsets; none uses a morph.
10. (user: standard cadence, round 6 R9 kept) Idles via `pick_idle` on the shared 10-25 s timer; durations: walk 6-10 s, graze 5 s, lie/nap 8 s, soak 10 s, wiggles 1-2 s; `CAPY_IDLE=walk|graze|lie|nap|soak|stretch|...` forces one.
Judging (user: real video + dog/cat feel)
11. (user) For walk, graze, lie, soak the worker extracts 8-12 frames from a CC/PD Commons capybara video (or the Muybridge plate for the walk) and makes a sheet: reference frames on top, sprite frames below, same count, `plans/stills/capy-r7-<anim>-ref.png`. The sprite's leg phase order and body line follow the reference. Roll and stretch (no video expected) get a sheet of sprite frames only.
12. (user: feel) Each animation reads at a glance like the dog's and cat's: no frame holds a pose a capybara cannot take; nothing flickers between frames (consecutive frames differ by < 40% of body cells except on a turn/cut).
Carried over
13. (user) Round 6 R1-R4, R10 (keys, variants, splash visits, guests, golden/cat byte-identity, tests, docs) and R12 tests remain; sextant/half/ascii paths all draw from the same templates.
14. (user: one GIF per animation, in order) Order: walk, pose changes (seated↔standing↔lying), graze, soak, roll, stretch. After each: tests green, GIF `plans/stills/capy-r7-<anim>.gif` (96x22, 10 fps, 8-12 s) plus its R11 sheet opened in Firefox, then stop and ask; continue only on the user's yes. After the sixth: wiki, `cargo install --path .`, `cmp` identical, and one combined 40 s GIF `plans/stills/capy-r7-idle.gif`.
15. (default) Tests: no `sdf`/morph symbol in `src/`; every frame of every animation is one of the committed templates (sextant-only body cells); standing size rule R2 at the four sizes; pool width R3; walk range R3; soak water line R4 (no body cell above the rim row other than head/back cells); frame-difference R12.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara.rs`, `src/capybara_art.rs`, `scripts/trace_capy.py`, tests and wiki only, via the `Pet` trait; squid rng stream untouched; `--pet cat --seed 7 --solo` 96x22 capture identical to HEAD. `. ~/.cargo/env`; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` (`CARGO_BUILD_JOBS=2` on the busy machine; clean tmux sockets). Video/photos CC or PD with attribution in WORKER_NOTES and the wiki.

## Acceptance criteria
- [ ] R1: `grep -n "sdf\|morph\|NECK_FADE\|RigPose" src/capybara*.rs` empty; a 10 fps capture of any transition shows only frames found in the template set (test).
- [ ] R2: standing capture at 96x22: top row within 1 of seated's, same feet row, width <= 1.5x seated and <= 43 columns; head outline continuous (no blank column between head and body).
- [ ] R3: pool width >= 45% of pane at 60x20, 86x22, 96x22, 120x40; `CAPY_IDLE=walk` 1 s captures: >= 2 s between turns at 96x22.
- [ ] R4: soak capture: body cells above the rim row only in the head/back block; water glyphs drawn across the body row(s); 3 wade-in and 3 wade-out frames at 10 fps.
- [ ] R5: graze 10 fps capture: 3 distinct head-down frames; ear/eye/muzzle cells present in each; no body cell above the back line behind the head.
- [ ] R6: seated→standing and standing→lying at 10 fps: exactly 3 in-between frames each; seated→lying passes through standing.
- [ ] R7: walk: 8 distinct frames per stride at 10 fps, bob rows differ on frames 3/7, mirrored after turn, x advances ~4 cells/s, ends seated.
- [ ] R8: `space`: 7 distinct frames incl. on-back; stretch 4 frames with mouth open and rump up.
- [ ] R9-R10: wiggle captures show no morph frames; `grep next_idle src/capybara.rs` empty; all `CAPY_IDLE` values run.
- [ ] R11: six `plans/stills/capy-r7-<anim>-ref.png` sheets exist; video/plate URL + licence in WORKER_NOTES and wiki.
- [ ] R12: frame-difference test green; user verdict on each GIF.
- [ ] R13-R15: `cargo test` green incl. golden; cat seed-7 diff empty; clippy/fmt clean; six checkpoint stops happened in order; wiki pushed; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` identical; `capy-r7-idle.gif` opened.

## Amendments
- 2026-10-28 "No, our capybara looks too compressed." / "the capybara proportions were changed and now don't look right. The pool is an appropriate size, though"
  - [ ] (user) The standing/walking capybara has the proportions of the Muybridge Plate 746 capybara: body clearly longer than it is tall (about 2:1 from nose to rump vs back height), a long, nearly flat back, and legs visibly longer than stubs; side by side with the plate frames on the walk sheet it reads as the same animal, not a squat loaf. The pool size stays as it is.
    Replaces: R2's "standing height = seated height", "width <= 1.5x the seated width", "<= 45% of the pane width / <= 43 columns" and "leg height <= 1/3 of body height".
- 2026-10-28 "No, and it also needs to read as the same capybara in the sitting animation, which it doesn't. This is totally wrong."
  - [ ] (user) Shown next to the seated capybara at the same pane size, the standing/walking capybara is recognisably the same animal: same head (shape, eye, ear, muzzle), same coat colours and shading, same overall size; and beside the Muybridge Plate 746 frames it reads as the same animal as the photos.
