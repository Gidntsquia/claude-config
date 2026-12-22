# Spec: a realistic, photo-traced sextant capybara that walks, stands, lies down and soaks (capybara round 6)

## Ask
"Replan based on plans/EVAL.md" (round 5 failed: "No, it doesn't. The front snout looks too blocky and not similar the real capybara"; "Yes, but it doesn't move the needle much for me" (two fur tones); "I don't like these small change poses. I want the capybara to move more"; installed binary differed from target/release at byte 25).
- Snout: "I want it to look as realistic as possible"
- Motion (all four): "Walks along the bank", "Stand up / lie down transitions", "Big action poses", "Head and body wiggles"
- Cadence: "Whatever is standard across other pets"
- Judging: "Animated GIF"
- Resolution: "Sextants, 2x3 per cell"
- Source: "Trace several photos"
- Shading: "4-5 tones with dithered gradients"
- Checkpoint: "Show the seated sprite first"
Round 1 (`archive/PLAN-2026-10-24-capybara-riverbank-hot-spring.md`) keys, idles, variants, visits and round-2 hot spring (20e5261) still stand where not replaced below. The round-5 seated sprite (HEAD 5d94368) and its "small edit" poses are replaced.

## What to build
Replace the capybara's hand-drawn template with photo-traced sextant sprites: a script turns public-domain/CC capybara photos (seated side view, standing side view, lying flat, swimming/soaking) into tone-indexed pixel templates at 2x3 pixels per cell, rendered with Unicode block sextants (quadrant/half-block fallback when the font lacks them) in 4-5 fur tones with dithered gradients. The capybara then lives on the bank like the other pets: on the shared 10-25 s idle timer it gets up, walks (leg cycle, flipped sprite to turn), grazes with its head down, lies flat, soaks with its own half-submerged drawing, rolls in the mud with a full-body on-its-back drawing, and does small wiggles (head turn, ear shake, shiver, stretch/yawn) in between. The worker stops after the seated sprite for the user's verdict, then builds the rest and hands over an animated GIF.

## Facts
- Sextants are U+1FB00-U+1FB3B (Unicode 13, "Symbols for Legacy Computing"); Cascadia Code added them in 2404.23 (Apr 2024, devblogs.microsoft.com/commandline/cascadia-code-2404-23); older Cascadia/Windows Terminal fonts show boxes. Separated sextants U+1CE51-U+1CE8F are Unicode 16, far less supported: do not use.
- Shared idle cadence (`src/app.rs` 369, 979, 1000): `next_idle = t + rng.random_range(10.0..25.0)`, per-behavior `idle_duration` (1.4-3 s for the squid). That is "standard".
- Seated photo already used: commons.wikimedia.org/wiki/File:Capybara_Sitting_Sideways_(18114724916).jpg (Eric Kilby, CC BY-SA 2.0). Candidates from Category:Hydrochoerus_hydrochaeris (names only, not viewed): `Capibara_tomando_el_sol.jpg`, `CAPIVARA_TOMANDO_SOL.jpg` (lying), `158_Capybara_jumping_in_the_river_..._Giles_Laurent.jpg` (water), `Capybara_(Hydrochoerus_hydrochaeris)_grazing_..._48116597516.jpg` (standing). Unverified; the worker picks clean side-view photos and records each URL + licence in `plans/WORKER_NOTES.md`.
- Tooling: `ffmpeg` is installed; Pillow is not (`scripts/ansi2png.py` cannot run); round 5 made PNGs via ANSI->HTML->Playwright (`plans/phone/`). No asciinema/agg.
- Canvas is foreground-only (round 4 notes): any gap glyph shows the terminal background, so every body cell must be a block/sextant glyph.

## Requirements
Sprites (replace round-5 R1-R5)
1. (user: sextants) Body drawn from a pixel template at 2 px wide x 3 px tall per cell using U+1FB00-U+1FB3B plus `▌▐█` and space for the all/half cases; colour per cell = the tone that covers most of its pixels (default). `--ascii` draws `#`/`%` per cell as now; a `--blocks` flag or `TERM_PET_BLOCKS=half` env (default) falls back to the round-5 half-block sampler of the same template (my default name; squid/cat/dog untouched).
2. (user: trace several photos) `scripts/trace_capy.py` (stdlib only, `python3 -I`) or an ffmpeg pipeline turns a photo into a template: silhouette by thresholding against the background, 4-5 tone bands by luminance, output as the `[&str; N]` rows pasted into `src/capybara_art.rs` (seated, standing, lying, soaking, on-back templates; a `SOURCES` comment with each photo URL). Hand-cleaning allowed; the committed templates are what ships, the script is kept.
3. (user: realistic) Seated sprite judged against the seated photo: head rounds into the back with no right-angle corner anywhere on the outline; muzzle drops in a curve below the eye line with the nose at the lowest front point; eye, ear and nostril are dark cells placed from the photo; haunch and front legs read as in the photo. Size rule from round 1 kept: feet on the cat's paw row, body 70-81% of the pane height, never shorter than the cat, never clipped at 60x20, 86x22, 96x22, 120x40.
4. (user: 4-5 tones) Per `c` look, 5 tones: back (darkest), flank, belly (light), highlight (rump/head top), shadow (under-belly, legs); blends between bands dithered over 1-2 rows (`▓▒░` or sextant checker patterns). Colour tables in `src/capybara.rs` may change; each existing look keeps its name and hue family. `NO_COLOR`/`--ascii` keep the silhouette.
Motion (replace round-5 R6-R7; round-1 triggers kept)
5. (user: walks) Walk: the capybara stands (seated -> standing, 2-3 transition frames), walks with a 4-frame leg cycle at ~6 cells/s along the bank between the pool edge and the right margin, turns by mirroring the sprite, and sits back down. Picked by the shared idle timer; also used to reach the pool before a soak and to come back after.
6. (user: transitions) Three rest silhouettes: seated, standing, lying flat (from the lying photo); every change between them is 2-3 frames; nap uses lying flat with the lid cell dark and `zzz` outside the body.
7. (user: big poses) Graze = standing with the head-down variant (traced or 2-frame head drop) and a sprig; soak (`space`-free idle, round-1 trigger) = the soaking template half-submerged at the water line, yuzu by the nose, drips on exit; mud roll (`space`) = 5-7 frames: standing -> on-back template -> standing, `▒` specks after; melon (`f`) and chin scratch (drag) keep round-5 behaviour on whichever rest silhouette is current.
8. (user: wiggles) 2-4 frame micro-animations, each a `Behavior` on the shared timer or inserted between idles: head turn toward the viewer (head cells shift/eye moves), ear shake, shiver after a soak (whole sprite jitters 1 col for 1 s), stretch + yawn (standing, front legs forward, mouth cell open). Blink every 4-8 s and breathing stay (no rng draw, as round 4/5).
9. (user: standard cadence) Idle picks go through `pick_idle` on the shared `next_idle` 10-25 s timer; `idle_duration` per behaviour: walk 4-8 s, graze 4 s, lie/nap 8 s, soak 10 s, wiggles 1-2 s (defaults). `CAPY_IDLE=walk|graze|lie|nap|soak|bird|stretch|shiver|turn` forces one for captures.
Carried over
10. (user) Round-1 R1, R4-R21 (keys, variants, splash visits, guests never overlap, golden/cat byte-identity, tests, docs) and round-2 hot spring R6-R11 unchanged; cat seed-7 96x22 capture identical to HEAD.
11. (user: checkpoint) Stage 1: seated sprite only (R1-R4), opened in Firefox as one PNG beside the seated photo, then stop and ask. Stage 2 after the user says "capybara": R5-R9, tests, wiki, `cargo install --path .`, then one animated GIF (`plans/stills/capy-r6-idle.gif`, 40 s at 96x22 with `CAPY_IDLE` cycling walk, graze, lie, soak, roll, stretch; frames via the Playwright HTML route, assembled with ffmpeg) opened in Firefox, plus the seated-vs-photo PNG. `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` must be identical at hand-over.
12. (default) Tests: size rule at the four pane sizes for seated, standing, lying; every body cell in every template frame is a sextant/block glyph; walk never leaves the pane or enters the pool; mirrored sprite keeps eye/ear/nostril on the head.

## Constraints
Rust, crossterm + ratatui + rand 0.9. Changes in `src/capybara.rs`, `src/capybara_art.rs`, `scripts/trace_capy.py`, tests and wiki only, via the `Pet` trait; squid rng stream untouched; `--pet cat --seed 7 --solo` capture identical to HEAD. `. ~/.cargo/env`; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check`. Photos must be CC/public domain with attribution in WORKER_NOTES and the wiki.

## Acceptance criteria
- [ ] R1: `-e` capture at 96x22 contains U+1FB00-U+1FB3B glyphs in the body; `TERM_PET_BLOCKS=half` capture has only `▀▄█`; `--ascii` only `#`/`%`.
- [ ] R2: `scripts/trace_capy.py` exists, runs with `python3 -I` on the seated photo and prints rows matching the committed seated template's silhouette; `SOURCES` comment lists one URL per template.
- [ ] R3: seated-vs-photo PNG: no 90° corner on the outline; nose lowest front point below the eye row; size test green at 60x20, 86x22, 96x22, 120x40.
- [ ] R4: `-e` capture shows 5 distinct fg colours in the body with dither rows between bands; `NO_COLOR` silhouette intact.
- [ ] R5: `CAPY_IDLE=walk` 1 s captures: x position changes >= 4 times, leg cells differ between consecutive frames, sprite mirrored after the turn, ends seated.
- [ ] R6: `CAPY_IDLE=lie` and `nap` show the lying template; transition captured at 10 fps shows >= 2 intermediate frames.
- [ ] R7: graze/soak/roll/melon/drag frames each use the stated template; roll shows the on-back template in at least one frame.
- [ ] R8: `CAPY_IDLE=turn|shiver|stretch` each change >= 2 cells over 1 s; 40 one-second seated captures: eye changes >= 2 times, back row >= 5.
- [ ] R9: `grep next_idle src/capybara.rs` finds no override; forced idles via `CAPY_IDLE` all run.
- [ ] R10-R12: `cargo test` green incl. golden; cat seed-7 diff empty; clippy/fmt clean; wiki pushed; stage-1 stop happened; GIF at `plans/stills/capy-r6-idle.gif` opened; `cmp` identical; user verdict "capybara".
