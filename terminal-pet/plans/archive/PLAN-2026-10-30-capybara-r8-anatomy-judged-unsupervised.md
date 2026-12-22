# Spec: capybara redrawn to one anatomy analysis, every pose traced from one photo set, judged unsupervised (round 8)

## Ask
"We're missing the mark on making the capybara look realistic. I want you to research what makes a capybara look like a capybara, and then bake it into the plan. I want all the existing data on what a capybara looks like to be superceded by this analysis of yours"
- Master: "Trace every pose from photos of one individual"
- Judging: "Blur / squint test at terminal size", "Side-by-side with the photo, unblurred", "I want a judge subagent to be run that checks the capybara against your analysis. I want the worker to run totally unsupervised and be able to iterate until the capybara looks right itself"
- Features: "It needs to look like a capybara. You decide the rest"
- Detail: "Photo-traced shading as now"
- Source: "You decide on the reference images here and now. Look through commons, and if that doesn't work then look on YouTube"
- Judge pass: "Every checklist item met + blur match"
- Budget: "Option 1 [until every pose passes, no cap]; I'll check in tomorrow. I want it to run totally unsupervised"
- Scope: "All poses and all six animations"
Round 7's plan (archived) is replaced; its mechanics that still hold are restated below. All earlier anatomy notes (`plans/CAPY_ANATOMY.md`, the Muybridge-proportion amendments, docstrings in `scripts/capy_walk.py` and `src/capybara_art.rs`) are superseded by the Anatomy section here.

## What to build
Redraw every capybara template (standing, seated, lying, soaking, graze, roll, stretch and all walk and in-between frames) by tracing the reference set below, so each one has the proportions in the Anatomy checklist and all of them read as the same animal, keeping the 5-tone photo-traced sextant shading. The worker then runs a draw -> render sheet -> judge-subagent -> fix loop per pose and per animation, with no user checkpoints, until the judge passes every checklist item on the unblurred and blurred side-by-side sheets; it stops early only on a stuck loop. It ends with GIFs and sheets in `plans/stills`, a rewritten `plans/CAPY_ANATOMY.md`, the wiki updated and the binary installed.

## Facts
Reference set (chosen now; all Wikimedia Commons, licences read from the API on 2026-10-29). Body, coat and still poses come from one set of one individual: Giles Laurent's Encontro das Aguas capybaras (same park, day, light, reddish coat), CC BY-SA 4.0:
- STAND/WALK body: `File:028 Capybara and Pink Ipê trees in Encontro das Águas State Park Photo by Giles Laurent.jpg` (8347x5565, pure side view walking, head low).
- SEATED: `File:046 Capybara by the river in Encontro das Águas State Park Photo by Giles Laurent.jpg` (7728x5155, side view sitting on its haunches, head up).
- SOAK: `File:055 Capybara swimming in Encontro das Águas State Park Photo by Giles Laurent.jpg`.
- STAND alert / GRAZE: `File:073 Capybara mother and baby in Encontro das Águas State Park Photo by Giles Laurent.jpg` (adult standing head up, juvenile grazing muzzle in grass).
- LIE: `File:Capybara Resting (21995770022).jpg` (Eric Kilby, CC BY-SA 2.0; side view lying flat, chin on the ground); recoloured to the Laurent coat.
- WALK gait: `File:Berlin zoologisk hage 2026-04-07 mov18.webm` (CC0, 1920x1080, 17.5 s, one capybara walking pure side-on left to right on a lawn; extract at 10 fps with ffmpeg and pick one stride). Muybridge Plate 746 is a secondary check only; it is foreshortened.
- ROLL/STRETCH: no photo allows derivatives; drawn from the STAND template per the Anatomy rules.
- Not usable: `Capybaras - Wasserschweine.webm` (CC BY-SA 4.0, 90 s) shows animals small and far; `Capybara Ueno Zoo 2009.ogv` is a yawn only. Commons MediaSearch was down; the API `list=search` worked.
Measured off 028 (nose tip = 0, rump end = 1.00 of body length L): shoulder height with legs 0.47 L; body depth (back to belly) 0.32 L; head nose-to-ear 0.25 L and 0.65 of the body depth tall; eye at 0.45 of the head back from the nose, in its top quarter; ear on the crown at the back of the head; visible leg below the belly 0.13 L (28% of shoulder height); back peaks over the hips at 0.75 L.
Shared engine facts carried over: idle timer `src/app.rs` 10-25 s; `cargo test` ~20 s; `ffmpeg` and the Playwright PNG route (`plans/r6/shot.js`) and `scripts/ansi2png.py` exist; `python3 -I scripts/trace_capy.py <name> PHOTO` traces a photo into a template.

## Anatomy (the checklist; supersedes all earlier notes)
A1 Head is a brick: nose-to-ear 1/4 of body length, 2/3 of body depth tall; top line slopes from ear down to the nose at ~25 deg when walking, level when seated. The nose is the most forward and lowest-forward point: tall, blunt, rounded, overhanging a mouth tucked under it; chin set back; deep jaw.
A2 Eye small, in the upper rear half of the head; ear small, round, on the crown at the back of the head; nostril at the top front of the nose. Eye, ear, nostril line up along the top of the head.
A3 No neck: the head's back line runs straight into the shoulders; the chest drops nearly vertically from the chin to the forelegs.
A4 Body a barrel ~3x as long as deep, ~2x as long as it is tall with legs; one smooth arch along the back rising to a peak over the hips (rear third), then a steep round rump, no tail.
A5 Legs short: visible leg under the belly ~1/4 of shoulder height; forelegs straight under the shoulder just behind the head; hind leg a thick thigh inside the rump angling down and back to a hock, shank below it; feet small. Legs are the darkest tone.
A6 Coat even reddish brown, a darker band along the back ridge, belly a shade paler, face slightly greyer, no bib or chest patch.
A7 Seated: sits on its haunches, hind thigh folded as a round mass on the rump, forelegs straight and vertical, head up and level, overall height ~0.7 of length; same head and coat as A1-A6.
A8 Lying: flat on the belly, chin on the ground, back a low arch, legs tucked or out behind.
A9 Soaking: only the top line of the head (ears, eyes, nostrils) and the top of the back show above the water.
A10 Walk: lateral-sequence four-beat walk, back level, head low and forward, short steps, legs swinging under the body, 3 feet down most of the time.

## Requirements
1. (user) Every template is traced from the reference set in Facts (video frames via ffmpeg at 10 fps), hand-cleaned, committed as rows; no runtime morph/SDF/warp (round 7 R1 kept). Scale: each pose at its photo's true size relative to the others (seated and standing share a feet row and the same head size in cells).
2. (user) Every pose and every animation frame meets A1-A10; standing and seated show the same head in shape (eye, ear, nose) and the same coat tones.
3. (user) Shading stays the 5-tone dithered photo-traced coat at 2x3 sextants per cell, with unicode/half-block/ascii paths all drawn from the same templates.
4. (user: all six) Animations as round 7 defined them: walk 8 frames at 10 fps (frames taken from the Berlin stride), seated<->standing and standing<->lying 3 drawn in-betweens, graze 3 frames + chew, soak with 3 wade-in/out frames and the A9 water line, roll 7 frames, stretch 4 frames, wiggles as drawn frames, idle cadence and `CAPY_IDLE` unchanged. Pool size unchanged (user approved it).
5. (user: judge subagent) For each pose and animation the worker renders `plans/stills/capy-r8-<name>-sheet.png`: row 1 the reference photo/frame cropped to the animal, row 2 the sprite at 96x22 scaled to the same height, row 3 both Gaussian-blurred (sigma = 1/15 of the height), plus the seated sprite beside the standing one. A judge subagent (fresh context, given only the sheet, the Anatomy checklist and the question "would you name this animal a capybara, unprompted?") returns met/not met per A-item with one sentence each, the yes/no, and the single biggest fix. A pose passes only with every applicable item met and a yes.
6. (user: unsupervised, no cap) Loop draw -> sheet -> judge -> fix per pose, order: standing, seated, lying, soaking, walk, pose changes, graze, soak in/out, roll, stretch, wiggles. No user checkpoints or questions. Stop early on one item only when the judge returns the same failing item with the same fix three rounds running; then move on and list it in the final report. Judge verdicts logged in `plans/JUDGE_LOG.md` (round, pose, items, fix).
7. (default) The worker commits after each pose passes (message names the pose and round), so a crash loses at most one pose.
8. (user: supersede) `plans/CAPY_ANATOMY.md` is rewritten to the Anatomy section here (old content deleted); `scripts/capy_walk.py`/`trace_capy.py` and `src/capybara_art.rs` docstrings cite only the Facts sources; `WORKER_NOTES.md` and the wiki list the sources with licences and attribution.
9. (default) Dripping, splash visits, guests, keys, looks/variants, stats card all keep working as before; capybara guests use the new templates.
10. (default) Tests: no `sdf|morph|RigPose` symbols; every frame shown is a committed template; standing/seated head cells identical in outline; soak body cells above the rim only in the A9 band; walk 8 distinct frames, bob on 3/7; frame-difference < 40% except turns; pool width >= 45%.
11. (default) Squid golden test and `--pet cat --seed 7 --solo` 96x22 capture stay byte-identical.
12. (carried) Hand-over at the end only: `plans/stills/capy-r8-<anim>.gif` for the six animations (96x22, 10 fps, 8-12 s) and one 40 s `capy-r8-idle.gif`; all sheets; `cargo install --path .`; wiki pushed; a final report section in `plans/WORKER_NOTES.md` listing every pose's pass round and any stuck items.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara*.rs`, `scripts/capy_walk.py`, `scripts/trace_capy.py`, tests, plans/ and wiki only, via the `Pet` trait; squid rng stream untouched. `. ~/.cargo/env`; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` (`CARGO_BUILD_JOBS=2` on the busy machine; clean tmux sockets). Downloads into their own directory; Python run with `-I`. Reference files CC/PD only with attribution. Judge is a subagent with a fresh context each call; it never sees the worker's reasoning.

## Acceptance criteria
- [ ] R1: `grep -n "sdf\|morph\|RigPose" src/capybara*.rs` empty; template-only frame test green.
- [ ] R2/A1-A10: every `capy-r8-*-sheet.png` has a logged judge verdict with all items met and "yes"; measuring the standing sprite at 120x40 gives head 0.22-0.28 L, leg 0.2-0.33 of height, length/height 1.8-2.3.
- [ ] R3: `--ascii` and `NO_COLOR` captures draw the same silhouettes.
- [ ] R4: 10 fps captures: walk 8 frames, 3 in-betweens per pose change, graze 3, soak 3+3, roll 7, stretch 4; `CAPY_IDLE` values all run.
- [ ] R5: sheets exist with three rows as specified; `plans/JUDGE_LOG.md` has one entry per round per pose.
- [ ] R6: git log shows one commit per passed pose; no question to the user before the final report.
- [ ] R8: `plans/CAPY_ANATOMY.md` equals the Anatomy section; `grep -n "Muybridge" scripts/capy_walk.py` mentions it only as secondary.
- [ ] R10-R11: `cargo test` green incl. golden; cat seed-7 diff empty; clippy/fmt clean.
- [ ] R12: six GIFs + idle GIF exist and open; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` identical; wiki pushed; final report present.
