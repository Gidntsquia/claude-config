# Spec: dog sits on the lawn, not above it (yard horizon moves up behind a centered dog); nap eyes as dark u lids; --nap flag

## Ask
Replan from plans/EVAL.md (round 11 fix pass, verdict replan). Unmet: amend 2 (seated dog floats, live 122x56 and stills 120x40/80x24/60x20) and amend 1 (nap eyes still don't read as closed; "investigate how other ascii artists solve this problem online"). User said: "No, it still looks like the dog is floating"; "Same as previous; the dog still appears to be floating"; "Better, but not quite right yet. investigate how other ascii artists solve this problem online"; "Not yet, see previous".

Answers this round:
- Grounding: "Dog low in the lawn", "Shadow under the dog", "Grass in front of the paws"; then: "You decide. I just don't want the dog to look like its floating. The dog should still take up most of the space in the page. It's probably better to move everything up instead of moving the dog down so that the dog says centered like the other animals"
- Props depth: "Props stay on the back horizon"
- Closed eyes: "u shape"; size: "Scaled u: 2-3 cells wide"; where: "Nap only"
- Nap trigger: "CLI flag --nap"
- Verify: "Live at 122x56, then --nap live", "Stills idle + nap at 120x40, 80x24, 60x20"

## What to build
In `src/dog_art.rs` the yard's horizon (grass line, fence, house, tree, bush feet) moves up behind the dog so the dog sits in front of the lawn with grass behind it, a darker shadow patch under it and tufts over the bottom of its paws; the dog itself stays centered and as big as it is now, its paws resting a couple of rows above the message row. The sleeping head's eyes become dark `u`-shaped lid lines (2–3 cells wide at 120x40, one `u` at 60x20), nap only. A `--nap` flag starts the dog already asleep in the house so the nap can be checked at once. Everything else from rounds 10–11 stays as shipped.

## Facts
- Current layout (`ground()` in src/dog_art.rs): feet row = 70% of pane height, fence and all prop feet on that same row, a 9-row lawn strip of tufts below it at 120x40 (5 rows at 60x20). Seen in `plans/ev12/120x40/idle.ans`, `nap.ans`, `60x20/idle.ans`: the paws, house, bush and fence posts all end on the `░` line with the whole lawn below — this is why the dog reads as floating.
- Nap eyes today (dog_art.rs ~980): lid = `▆` block cells in fur/skin color with a gap on top (`-` in --ascii).
- Classic ASCII art convention (asciiart.eu dog gallery fetched 2026-10-14; kaomoji `-_-`, `u_u`, `^_^`): a closed eye is one thin line of the eye's dark color at the eye position (`-`, `u`, `^`, `~`), never a lighter block. Larger multi-row art keeps eyes as a single mark; no block lids.
- `lib.rs` has `cli()`; bin takes `--pet`, `--solo`, `--ascii`. Nap state machine: `DogPose`, NAP_SCALE, `door_x`; nap walk test `nap_walk_shrinks_and_feeding_wakes_the_dog_before_it_eats`.
- Old plan → `plans/archive/PLAN-2026-10-14-dog-yard-small-house-head-nap.md`; eval → `plans/archive/EVAL-2026-10-14-dog-yard-small-house-head-nap-round11-fix.md`.

## Requirements
Grounding
1. (user) The seated dog keeps its current size and horizontal centering ("take up most of the space", "centered like the other animals"); its paw row moves to 2 rows above the message row (pane h−4 at 120x40; at 60x20 at least 1 row above the message row). Dog height may grow to keep the head clear of row 0 and fill the pane as today's `seat_dims` ratio allows; never shrinks.
2. (user) The yard horizon (`░` grass line, fence bottom, house/tree/bush feet) moves up to about 55% of the pane height (default; ≥ 3 rows above the dog's paw row, never below the dog's belly), so the lawn tufts are drawn behind and around the dog, between the fence and the paws. Props stay on that back horizon; the dog is drawn over the lawn.
3. (user) Shadow: a patch of darker tufts (GRASS_D, denser `,`/`"`) under the haunches and paws, 1 row high, the seated width wide, drawn under the dog.
4. (user) Grass in front: the lawn's tuft row at the paw row (and one below) is drawn over the bottom row of the paws so they sink slightly into the grass; the paws remain recognizable.
5. (default) Standing, walking, fetch, dig, roll and bark poses use the same ground row (paws on the same line as the seated paws); the nap walk and the house door keep their current relation (head low in the door on the house floor row, house on the horizon).
6. (user) The house, tree, bush, fence, sun and clouds keep their round-11 sizes and proportions; nothing is clipped at 60x20, 80x24, 120x40, 122x56; no prop overlaps the idle dog or footer. At 60x20 the house may be as tall as the dog (round-11 relaxation stands).
Nap eyes
7. (user) The sleeping head's eyes are drawn as a dark `u` lid line in the eye color on the fur: 3 cells `╰─╯`-style (`\_/` in --ascii) when the sleeping head is ≥ 8 cols wide, 2 cells when 5–7, one `u` cell when narrower. No block/skin cells; nothing lighter than the fur in the eye area. Dimmed to 50% like the rest of the head.
8. (user) Only the nap uses the `u` eyes; blinks and other closed-eye poses are untouched.
Trigger
9. (user) `terminal-pet --pet dog --nap` starts with the dog already asleep in the house (nap timer at its sleeping state, Zz running); feeding/clicking wakes it as today. `--nap` with other pets is ignored (no error). Documented in README flags and wiki Dog.md.
Unchanged
10. (carried) Cat room and squid tank unchanged; squid golden hash still passes; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean. Stats card, footer age, drag words, visitor placement (guest beside the dog, clear of house and tree) unchanged, with the guest on the new ground row.
11. (default) Wiki `Dog.md` idle and nap images re-shot and pushed on `master`. `plans/WORKER_NOTES.md` "Show first": live dog at 122x56 in its own terminal, then `--nap` live at 122x56, then stills (Firefox, one window each) of idle and nap at 120x40, 80x24, 60x20 from `snap_poses`. Never pause the live app with a job stop.

## Constraints
Rust, crossterm + ratatui + rand 0.9 as in the repo; engine code never matches `Kind::Cat`/`Kind::Dog`; squid off the trait and byte-identical; no new dependencies. Rust via `. ~/.cargo/env`.

## Acceptance criteria
- [ ] R1, R2: `tmux -L x new-session -d -x 120 -y 40 ./target/release/terminal-pet --pet dog --solo`, capture: paw row = 36 (h−4), dog as tall as before (≈27 rows), horizontally centered; `░` line and fence bottom ≥ 3 rows above the paws with tufts visible behind the dog.
- [ ] R3, R4: same capture: darker tuft patch under the dog; tufts drawn over the bottom paw row.
- [ ] R5: press space (fetch) and wait for dig/bark: standing poses' paws on row 36; nap walk still ends with the head in the door.
- [ ] R6: captures at 60x20, 80x24, 122x56: no prop clipped, none over the dog or footer.
- [ ] R7, R8: `--nap` at 120x40: each eye a 3-cell dark `u` arc, no `▆`; at 60x20 one `u`; blink frame (`snap_poses` idle blink) unchanged from round 11.
- [ ] R9: `--nap` starts asleep with Zz; `f` wakes it; `--pet cat --nap` runs normally.
- [ ] R10: `git diff HEAD -- src/cat.rs src/cat_art.rs src/art.rs` empty; `cargo test` (golden ok), clippy, fmt clean; visitor test passes.
- [ ] R11: wiki origin/master updated; WORKER_NOTES lists the show order.
