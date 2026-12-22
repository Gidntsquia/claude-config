# Capybara sit-up: the block under the jaw
Answers: what the "dark rectangle under the head" in the capybara's sit-up is, which code draws it, which in-between shapes were tried, how to record and compare the frames, which checks miss it.

Research ran 2026-12-12, 11:05-11:47 PM ET, on commit 22cbcf5 (three researchers). Pictures: `plans/research/rect/`.

## Which shape the owner means
- Shown `plans/research/rect/situp-candidates.png` (frames 10.29, 10.35, 10.42 s enlarged, shapes lettered A-F), the owner said: "E; that's not a throat. I'm not even sure what it is", then "It was E", then confirmed "Yes, that hanging block".
- E is the block of fur under the jaw in front of the chest: pane cells cols 53-65, rows 11-14.5 at 10.29 s; cols 56-67, rows 10-13.5 at 10.42 s (96x22). Colour about #6B503F against the face #725B4C and the flank #7E5B45. Flat bottom edge, near-straight slanted front: a parallelogram.
- The researcher's own ranking had put A first; the owner's answer overrides it.

## Legend of the other shapes (not the complaint)
- A: background showing between the chest's underside and the foreleg lying forward, cols 57-68, rows 13.5-16.5, only at about 10.23-10.42 s. The owner: "I have no issue with that. Stop bringing it up".
- B: darker lower-leg and sole blocks near the ground (cols 62-69 and 71-83, rows 16-18), present lying and seated.
- C: black notch with a dotted post at the ground between forefoot and hind foot, about 3.5x1 cells, row 17. The post is a mud cell showing through.
- D: the mud patch, `draw_bank` in `src/capybara_art.rs:304-318` (`mud_x` at :172): '▒' in `MUD_D` on row feet+1, '░' `MUD` end cells, and scattered '░' cells on the feet row. Fixed scenery, same in every frame.
- F: the chest's lower edge above A, same colour as E.

## What draws block E
Measured with a tagged copy of `render` (`scripts/capy_parts.py:1185-1233`), lie->sit in-betweens (2to0):
- q4: 218 px = 51% throat fill (band 4.06), 33% barrel neck/chest (4.30), 17% near foreleg upper arm (4.53).
- q5: 230 px = 50% throat (3.93), 36% barrel (4.28), 13% foreleg (4.39).
- q6: 210 px = 54% throat (3.72), 36% barrel (4.33), 10% foreleg (4.25).
- Face band 4.23-4.36; the throat fill is the darkest part of E, 0.3-0.6 band under the face. `NECK_DARK` darkens the barrel's part by 0.24-0.37 band. `head_jaw` adds no pixels under the jaw.
- Outline: the slanted front is the fill's start (3 px behind the chin) and slope (1.3 px down per px back); the flat bottom is the fill's cap, 16 px under the level jaw (`SEAT_THROAT` (3.0, 1.3, 16.0) at :2069, `throat_points` :1125-1162, `THROAT_UP` 6.0).
- SEATED has no block: its chest front is right under the jaw's back, so the fill there is a 5-10 px wedge (band 3.19) sloping into the chest. Lying has no fill (0 px).
- What is new in mid-change: the full-depth fill hanging in front of a chest that has not yet moved under the jaw.
- Picture: `plans/research/rect/e-parts.png` (seated, q3-q6, lying; parts tinted, E outlined).

## History of the block
- 0b91570 (before the phasing fix): q4 151 px, 7-8 px deep; q5 173 px.
- 797d7ef: q4 135 px, 7-8 px deep at the front deepening to 15 at the chest; q5 163 px, 9-10 px deep; a step under the jaw.
- 22cbcf5 (now): 15-16 px deep with a flat bottom (213-230 px). The block was in every revision; 22cbcf5 made it deeper.

## Variants tried (in-between throat only; SEATED and lying byte-identical)
E's size in px at q3/q4/q5/q6. Picture: `plans/research/rect/e-variants.png`, one row per variant.
- Row 1, now: about 218/230/210 at q4-q6, flat-bottomed block.
- Row 2, "A drop", no throat fill when the throat weight w < 1: 51/107/114/89 px. E becomes the barrel's own neck, a wedge 2 -> 15 px deep from behind the chin to the chest. q3-q4 show an open wedge of background under the jaw. **The owner picked this row.**
- Row 3, "B", slope x w with cap x max(w, 0.3): about 797d7ef's shape, 7-15 px block, still flat-bottomed.
- Row 4, "C", slope x w with the full cap: 213/230/204 px, hardly differs from now.
- Row 5, "D", today's shape in the face's band (4.29-4.32): lighter, same shape.
- Untried: clipping the fill under a straight chin-to-chest line.
- Every variant returns the original fill when w >= 1, so SEATED keeps its fill.

## Where the in-betweens are built
- `changes()` `scripts/capy_parts.py:2401-2431`: 2to0 and 0to2 are `blend(..., f=q/8)` (2to0 q3 f=0.34, 0to2 q5 f=0.66); 2to0 q(n) is the same template as 0to2 q(8-n).
- `blend` :2199-2261; throat weight w = 1 - head fraction at :2225-2231; jaw shadow fade in `render` :1210-1214; `planted` :2278-2374.
- In-between-only code: the `throat_points` w<1 branch and the jaw-shadow fade (only blended poses carry a 4th throat value; the seated throat is a 3-tuple).
- Not in-between-only (change SEATED, lying or every template): `SEAT_THROAT`, `LIE_FORE_BANDS`, `LIE_HIND_BANDS`, `SEAT_HIND_BANDS`, `SEAT_FORE`, `SEAT_FAR`, `LIE_ELBOW`/`LIE_WRIST`/`LIE_TOE`, `POCKET_MAX`, `tidy`.
- Rust side: `SIL_T` 0.8 s (`src/capybara.rs:429`); `sil_q` swaps the whole template at q = floor(smooth(k)*8+0.5) (`src/capybara_art.rs:670-680`); `Sprite::new` places each silhouette by its interpolated middle (:989-1019); the `LIE_DRY` coat mix is uniform over the tone table. Nothing in Rust darkens a block of cells in mid-change.

## Recording and lining frames up
- Sheet layout: `plans/stills/capy-motion-situp.png` is 1824x1210, 30 frames (5 x 6) at 9.05-10.79 s; each picture shows pane cols 24-95, rows 2-19 at half scale (`scripts/capy_record.py:172-197`).
- `plans/r8/venv/bin/python -I scripts/capy_record.py situp [--window A B] [--out DIR] [--ansi DIR] [--size 96x22]`: seed 7, breed brown, `CAPY_IDLE=lie`, 12 s a run. Frame content repeats run to run; which 62 ms tick is caught does not (q3-q5 last 68 ms each), so match frames by content or by step, not by timestamp.
- Unverified: 10.29 s is about q4, 10.35 s about q5, 10.42 s about q6 of lie->sit (worked back from `sil_q`, seated first drawn at 10.54 s); the captures were not compared against the templates.
- `dump_panel` (`src/capybara.rs:3272`, runs with `CAPY_PANEL` set) dumps the live cells at 96x22 with 8 steps per change for getup, situp and liedown: steps by number, no timing luck.

## The worker's unshipped patch
`plans/rect-attempt/knee-and-slot-fill.patch` (`fill_slots`, knee clamp) aims at shape A and the leg blocks, not at E. On a scratch copy: seated, lie and 2to0 q1-q3 byte-identical; q5's foreleg merges into the chest. Picture: `plans/research/rect/patch-before-after.png`.

## Checks today
- `pose_changes_have_no_pop` (`src/capybara.rs:2984`): fails only when 40% or more of the body cells change between steps.
- `motion_*` (:2546, :2625, :2815, :2846): planted foot, frame rate, stillness, edge movement.
- `measure` `posture` (`capy_parts.py:2970`) and `phase` (about :3060): spine, hip, hock, knee.
- None looks at a fill under the jaw or at colour.

## Practices from earlier research
- Apply: record live with one tmux control client and timed sheets (`plans/research/capybara-live-motion.md:42-44,67`); show the owner the exact frames, enlarged at full resolution; prefer a mechanical count to a model judge.
- Do not apply: judge panels (`plans/research/critical-judge.md`; a zoomed check passed twice while the owner still saw the fault); `plans/research/repo-walk-roll.md`'s frame counts (stale: 16 walk templates, 7 in-betweens, `SIL_T` 0.8 today); `capy_gif.sh` (false timing).
