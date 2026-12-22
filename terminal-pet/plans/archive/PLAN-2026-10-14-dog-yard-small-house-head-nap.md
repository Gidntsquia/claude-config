# Spec: dog yard scaled back down with the doghouse as a small background prop; nap shows only the dog's dimmed head low in the door

## Ask
Replan from plans/EVAL.md (round 10, verdict replan). Unmet from last round: yard sizes (R1, R3–R5) and the nap in the door (R2). The user said:
- "The dog house should be in the background, and the dog shouldn't go inside of it except to maybe sleep. The environment is in general now a bit too big"
- "Dog shouldn't be visisible except for maybe it's head, and it shold be darkened, lowered, and more clearly sleeping"
- "I can't see it, it's giving an error" (pausing the live app with a job-stop broke the terminal; judge the nap from a still)

Answers this round:
- House: "Small, behind, far left" (≈2/3 the seated dog's height, drawn before the dog, door no longer sized to fit the dog)
- Yard size: "Back to ~previous scale +25%" (tree, fence, bush, sun, clouds about a quarter larger than before round 10; tree crown still above the dog's head; fence ≈ a third of the dog's height)
- Nap: "Head in the door, low, dimmed, eyes closed + Zz"
- Nap walk: "Dog shrinks as it walks back" (scales down with distance, like the 0.8 guest scale, so the head fits the door; wakes and walks back to full size)
- Movement: "Dog passes in front of the house" (chase/fetch may cross the house area; dog always drawn over it)
- Dimming: "About half brightness"
- Distrust: "Props clipped at small sizes", "House overlapping the idle dog"
- Verify: "Live dog at my window size (122x56)", "Stills in Firefox of idle + nap", "Also 80x24 and 60x20 stills"

## What to build
Rescale the dog's backyard in `src/dog_art.rs` so it reads as a background behind a large chibi dog: the doghouse becomes a small prop at the far left (about two thirds of the seated dog's height) drawn under the dog; tree, fence, bush, sun and clouds go back to about 1.25× their size before round 10 (commit 6c0df5b). The nap changes: the dog walks toward the house shrinking with distance until its head fits the door, then only its head shows low in the door opening at half brightness with closed eyes and Zz drifting above the roof; on waking it walks back to full size. The stats card and everything else from round 10 stay as shipped.

## Facts
- Round-10 build (`plans/ev10_nap_frozen.txt`, 120x40): house ≈27 rows × 49 cols, wall = seated height + 1, seated dog ≈24 rows × 30 cols; tree ≈24 rows; fence 12 rows; clouds ≈25 cols. Before round 10 (6c0df5b): house 10 rows × 24 cols; tree ≈18 rows; fence 4 rows; bush 6; sun 3.
- `src/dog_art.rs`: `seat_dims`, `house` (x0=1, hw = door width + 2t, wall = dh + 1), `door`, `in_door`, `house_covers` (hides what is behind wall/roof), `door_x`, `tree`, `fence` (fh = 0.5 × seated height), `draw_yard`. Guest visit scale is 0.8 (`Pet::visit_scale`). `DogPose::seated`; nap walk ends in the door via `door_x`.
- Old plan → `plans/archive/PLAN-2026-10-14-dog-yard-scaled-stats-card.md`; eval → `plans/archive/EVAL-2026-10-14-dog-yard-scaled-stats-card-round10.md`.

## Requirements
Yard
1. (user) Doghouse height (wall + roof) ≈ 2/3 of the seated dog's height (≈16 rows at 120x40), width in proportion (≈ 2/3 of the seated width); it stays at the far-left edge, 1 col in. The door is only as big as the shrunken nap head needs (R8), not the dog.
2. (user) The house is drawn before the dog: the dog, ball, biscuit and guest are always drawn over it. `house_covers` is used only for the napping dog's hidden body (R9). Fetch, chase and bark paths may cross the house area (user: "Dog passes in front of the house").
3. (user) Tree ≈1.25× its 6c0df5b size (crown ≈22 rows at 120x40, trunk ≥2 cols); crown top above the seated dog's head; never overlaps the dog's idle seat or the house.
4. (user) Fence pickets ≈ 1/3 of the seated height (≈8 rows at 120x40, 1.25× of the 6c0df5b 4 rows is the floor: use the larger of the two but never more than 1/3 of the dog); still behind everything; ground line and dirt strip unchanged.
5. (user) Bush ≈8 rows, sun ≈4 rows, clouds ≈1.25× the 6c0df5b width (≈15–20 cols at 120x40). Nothing other than the tree is as tall as the seated dog.
6. (user) The dog's idle seat is fully clear of the house at every size 60x20 and up. At 80x24 and 60x20 every prop fits inside the pane uncut, keeps the same proportions to the seated dog, and never hides the dog or the footer.
Nap
7. (user) Nap walk: the dog walks from its seat toward the house and shrinks with distance, from 1.0 down to the scale where its head width fits the door opening (never below 0.4); the walk uses the existing side-view walk, scaled. Waking plays the same in reverse: the dog comes out, grows back to 1.0 and sits.
8. (user) Asleep: only the head is visible, at the bottom of the door opening (chin on the house floor row), body hidden behind the wall. Eyes drawn as closed lines (`‿`/`-`, `-` in `--ascii`); every coat/eye/nose color at ≈50% brightness (`shade(c, 0.5)`); a `z`/`Z`/`z` drifts up from the roof top, cycling every ~1.5 s, as the current nap Zz does.
9. (default) The nap still runs on the dog's existing nap timer and is interrupted by the same events as today (feed, play, click, drag); on interruption the dog wakes per R7 before responding.
Unchanged
10. (carried) Dog poses, timers, breed art, seated front view and side `Rig` at scale 1.0 are untouched except for the nap. Cat room and squid tank unchanged; squid golden hash 5248091251924366442 still passes; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean.
11. (carried) Stats card, footer age, drag words (round-10 R8–R14) unchanged. Visits: a guest sits beside the dog on the lawn, clear of the house and tree, at 0.8 scale.
12. (default) Wiki `Dog.md` yard and nap screenshots re-shot (`scripts/ansi2png.py`), committed and pushed on `master`. `plans/WORKER_NOTES.md` "Show first" lists: live dog at 122x56 in its own terminal window, then stills (Firefox, one window each) of idle and nap at 120x40, 80x24 and 60x20. Never pause the live app with a job stop; make the nap still from the `snap_poses` nap frame.

## Constraints
Rust, crossterm + ratatui + rand 0.9 as in the repo; engine code never matches `Kind::Cat`/`Kind::Dog`; squid off the trait and byte-identical; no new dependencies. Rust via `. ~/.cargo/env`.

## Acceptance criteria
- [ ] R1, R2: `tmux -L x new-session -d -x 120 -y 40 ./target/release/terminal-pet --pet dog --solo`; house ≈16 rows at the left edge, shorter than the dog; trigger fetch (`space`) toward the left: dog drawn over the house.
- [ ] R3–R5: same capture: tree crown above the head, fence ≈8 rows, bush ≈8, sun ≈4, clouds ≈15–20 cols; only the tree is as tall as the dog.
- [ ] R6: captures at 80x24 and 60x20 and 122x56: no prop cut off, none over the dog or the footer; idle seat clear of the house.
- [ ] R7, R8: wait for (or `snap_poses`) the nap: in the still only the head shows at the bottom of the door, colors dimmed, eyes closed, Zz above the roof; live at 122x56 the walk-in shrinks and the walk-out grows back.
- [ ] R9: `f` during a nap: the dog walks out, grows, then eats.
- [ ] R10: `git diff HEAD -- src/cat.rs src/cat_art.rs src/art.rs` empty; `cargo test` (golden passes), clippy, fmt clean.
- [ ] R11: `i` card still works on the dog; two terminals (short `XDG_RUNTIME_DIR`): cat guest sits beside the dog, clear of the house.
- [ ] R12: wiki origin/master updated; WORKER_NOTES lists the show order.

## Amendments
- 2026-10-14 "Eyes look empty instead of closed-- it looks like a horror movie" / "the eyes need to look more like they're closed instead of simply empty and weird"
  - [ ] (user) In the nap still (120x40, 80x24, 60x20) the sleeping head's eyes clearly read as closed eyelids (e.g. a curved lash line), not blank or empty eye holes.
    Replaces: R8 "Eyes drawn as closed lines (`‿`/`-`)" where that renders as empty sockets.
- 2026-10-14 "The dog is a little too high in the frame now with the current enviornment-- it looks like its floating right now"
  - [ ] (user) At 120x40, 80x24, 60x20 and live 122x56 the seated dog's paws rest on the yard's ground line, so the dog reads as sitting on the lawn, not floating above it.
