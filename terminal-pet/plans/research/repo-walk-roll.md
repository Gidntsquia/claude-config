# Repo facts: capybara walk and roll (researcher, 2026-12-09, about 2:22 PM ET)

## Which code draws each state
- At rest the capybara is seated: `Sil::Sit` is the default (`src/capybara.rs:115-122`); its art is the hand-made `SEATED` `[&str; 93]` grid at `src/capybara_art.rs:527`.
- Every other pose is a `Tpl` in `TEMPLATES` (`src/capybara_frames.rs:20`), keyed `(from, to, quarter, walk frame, stretch, kick, head_down, chin)`. Nothing is blended at run time: `Frame::key`/`find` pick one template and fall back to the rest key (`capybara_art.rs:840-880`).
- Idles (`CAPY_IDLE` values, `capybara.rs:279-293`): walk, graze, lie, nap|flop, soak, bird, stretch, shiver, turn, shake|ears, yawn.
- Walk: 8 templates, keys `(1,1,0,0..7)` (`capybara_frames.rs:949-1374`), picked by `step` mod 8.
- Roll: starts on `space` ("Mud roll!", `capybara.rs:956`); the pet waddles to the mud, then plays the 6-pose flipbook `ROLL_POSES` (Crouch, Tip, Back, Kick, Right, Up), `ROLL_STEP` 0.55 s each (`capybara.rs:124-143`). `sil()` maps those 6 poses to only 4 templates: Stand `(1,1)`, Stand->Back half `(1,4,2)` (`capybara_frames.rs:1584`), Back `(4,4)` and Back+kick (`capybara_frames.rs:2115, 2177`). It is already a belly-up roll onto the back and up again, not a full turn (`capybara_art.rs:753-758`).
- Drawn by `draw_sprite` (`capybara_art.rs:1360`) and `draw_sprite_extra` (`1634`).

## Generator
`scripts/capy_roto.py` ("round 10") writes the walk and standing body into `src/capybara_frames.rs`, rotoscoped off `plans/r8/ref/028.jpg` (`splice` at `capy_roto.py:701, 851, 901, 1105`). The header at `capybara_frames.rs:8` still credits `capy_walk.py`; that is stale. `scripts/capy_lying.py` edits the lying/soak templates in place. `capy_walk.py --splice` takes 4+ min (`plans/WORKER_NOTES.md:64,75`); no time is recorded for `capy_roto.py`.

## Colours
One shared path: every sprite stores fur bands 0-9, which `tone_at` (`capybara_art.rs:1338`) dithers onto the 5 colours from `tones(coat, variant)` (`capybara_art.rs:1326-1334`). Legs below `LEG_BAND` 0.6 get a 6th tone, `LEG_TONE` (`1356-1357`). Coats are the `VARIANTS` table: BROWN #9A663C, LIGHT #C8986C, DARK #5A3A22 (`capybara.rs:46-66`). The difference between poses is in the band data: `SEATED` bands were drawn by hand; the roto bands are ranked photo brightness (`capy_roto.py:8-11`).

## Forcing an animation headlessly
- `CAPY_IDLE=<name>` replays an idle a second after the pet sits back down (`capybara.rs:348, 383, 766`). `--solo`, `--seed N` (`src/lib.rs:98,101`). Keys: f, p, space (roll), c, v, q.
- `scripts/capy_judge.sh:21`: `tmux -L $sock new-session -d -x 96 -y 22 "CAPY_IDLE=$idle ./target/release/terminal-pet --pet capybara --solo --seed 7"`, then `capture-pane -e -p` and `scripts/ansi2png.py`.
- `scripts/capy_gif.sh:8`: the same with `env $env_idle` and optional `send-keys "$keys"`.

## The judge call today
`cd /tmp && timeout 300 claude -p --model opus --effort medium --allowedTools Read --output-format text "$prompt"` (`capy_judge.sh:47`). The PNG is handed over only as a path in the prompt ("Read the image ... with the Read tool"). Nothing proves the image was read: the log lines hold plausible verdicts but quote no image-only detail and the tool transcript is not logged.

## Reference material on disk (`plans/r8/ref/`)
028.jpg (+_small): standing/walking side view, Giles Laurent, CC BY-SA 4.0. 055.jpg (+_small): swimming, same. 073.jpg: standing alert, same. kilby.jpg (+_small): lying on its belly, Eric Kilby, CC BY-SA 2.0. berlin.webm and `berlin/f###.png` (173 frames, 10 fps, CC0): rear three-quarter view of a grazing animal, not side view. Nothing shows a capybara belly-up or rolling.

## Tests on moving frames (`src/capybara.rs`)
- `walk_has_eight_distinct_frames_a_bob_and_no_flicker` (2395): 8 frames differ, each step changes under 40% of body cells, there is a bob.
- `the_walk_stays_in_the_pane_and_out_of_the_pool_{60x20,86x22,96x22,120x40}` (2474-2489).
- `standing_body_has_real_proportions_and_room_to_walk` (2304); `every_rig_frame_body_cell_is_a_sextant_or_block` (2437); `pose_changes_have_no_pop` (2352).
- `roll_flipbook_has_every_pose` (1904) checks only the 6 silhouette tuples; `space_waddles_to_the_mud_rolls_and_comes_back_muddy` (1876); `drag_is_a_scratch_and_never_rolls` (1936).
- Seated sprite: `seated_sprite_size_matches_the_cat_and_fits` (1398), `the_eye_is_a_sideways_slit...` (1450), `seated_head_is_rounded...` (1501), `body_is_all_block_glyphs_in_every_still_pose` (1649), `sit_stand_and_lie_keep_the_size_rule...` (2264), `mirrored_sprite_keeps_eye_ear_and_nostril_on_the_head` (2536).
- No test compares the look of a moving frame with the seated one (colour, head or feet).
- Unverified: test count and green at HEAD; `CARGO_BUILD_JOBS=2 cargo test` in the researcher's sandbox failed with "no matching package named `crossterm` found" (offline, no crate cache).

## Why the moving frames look like a different animal
Captures at 96x22, seed 7 (rest, walk, roll Tip):
- At rest: seated, faces left, about 17 rows by 17 columns, many dithered tones from a pale cream bib (~#E8C8A0) to dark brown, a round head with a domed brow and a short nose.
- Walk frame: about 10 rows by 44 columns, a flat slab of 2-3 flat browns (~#B07040 mid, #8A5A30 top patch, a pale belly stripe) with almost no dither; the head is a separate flat-topped rectangle with an eye dot; the legs are near-black-brown (~#5A3A22) rectangular posts with no foot shape.
- Roll Tip frame: a lumpy blob, the head a detached box to the left, a lighter belly patch.
- Cause: all frames use the same `tones()`/`tone_at` path; the band data differs (hand-shaded `SEATED` against photo-rank bands from `capy_roto.py`), plus the dark-leg override `LEG_TONE`. The head is the seated head refitted per template (`head` tuple, `capybara_frames.rs:12-13`) but re-traced (`HEAD_PHOTO`/roto), so its shape changes.

## Approaches that exist in the code
1. Shared palette and shading (`tones`/`tone_at`): present; the colour gap is inconsistent band data.
2. Landmark blending with mean-value-coordinate coat transfer: `change_frame` in `scripts/capy_walk.py`; `capy_roto.py` also lerps the seated head and fades tones patchwise (`plans/WORKER_NOTES.md:113`).
3. Rigid parts: `capy_roto.py` swings legs cut below the belly as rigid pieces (`capy_roto.py:12-13`); the renderer reuses the seated head transform (`HEAD_PIVOT`, `capybara_art.rs:786`).

Researcher's recommendation: build every walk and roll frame from rigid pieces cut from one template (one head, one body and coat bands; legs and head rotated or translated; the roll as a rotation of the whole body), because colour, head and feet are then identical by construction, while photo-rank re-tracing gives each pose its own bands and outline.
