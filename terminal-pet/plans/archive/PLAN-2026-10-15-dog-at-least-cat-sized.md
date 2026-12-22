# Spec: the dog is at least cat-sized at every pane size; guests on the dog's lawn stay large (about 3/4 of the dog)

## Ask
"The dog and everyone who visits are too small when they're in my 4 window split size. The dog should fill up the space like the other animals."
- Pane size: "Look at my screen now" (screen capture 2026-10-15 00:00 ET: the dog pane is about 86 columns by 22 rows; dog 12 rows tall, 17 wide)
- Dog size: "The dog should be at least as big as the cat"
- Visits: "Guests may stand in front of the props", "The other animals should be smaller than the dog since dogs are bigger than them"
- Verify: "Dog vs cat side by side", "A visit at split size", "Stills at 60x28, 80x24, 120x40", "Full-size unchanged" — then corrected: "The dog should be bigger at full pane size, too. I made a mistaken answer there"; full size: "Cat height, wider: ~38 rows"
- Yard props: "Props keep their size, dog draws over them"
- Guest size: "Guest about 3/4 of the dog's height"
- Other poses: "Standing poses grow too, nap unchanged"

## What to build
Change the dog's sizing in `src/dog_art.rs` (`seat_dims`, `geo_dog`) and the dog's visit layout in `src/dog.rs` (`visit_scale`, `stage`, `guest_x`, `guest_fit`) so the seated dog is never shorter or narrower than the cat would be in the same pane: about 68% of the pane height like `geo_cat`, with no cap tied to the old 70% feet row and a width cap of about 45% of the pane instead of 32%. The yard props keep their size and position; the dog is drawn in front of them. During a visit the lawn is the whole pane (guests may stand in front of the doghouse or tree), the host and guests shrink only as much as the cat room does, and a visiting cat or squid is drawn at about 3/4 of the dog's height. Standing poses scale with the seated dog; the nap-in-house is unchanged.

## Facts
- Measured headlessly (tmux 60x28, `--solo`, 2026-10-14): seated dog 17 rows by 19 columns; cat 22 rows by 27 columns. `seat_dims` clamps height to `0.70*h - 2` and width to `0.32*w`; `geo_cat` uses `0.68*h` and `0.27*w` capped at `0.8*total` (cat art is drawn wider than `maxw`).
- At 122x56: dog 36 rows by 43 columns; cat 38 rows by 33 columns (computed from the same formulas).
- Visit shrink (`src/social.rs` ~805): `target = min(1, w / (n * FOOT * maxw))`, then `Pet::visit_scale` lowers it until the dog and guests fit between `house_right` and `tree_left`, stepping down to 0.3. Guest size relative to host comes from `Pet::guest_fit` (cat returns `(1.0, 0.0)`).
- User's pane on screen: ~86x22. Old plan and eval archived as `plans/archive/PLAN-2026-10-15-dog-sits-on-lawn-nap-u-lids.md` / `EVAL-…`.

## Requirements
Solo size
1. (user) At every pane size the seated dog's drawn height is at least the cat's drawn height in the same pane (`geo_cat` total: about 68% of the pane rows) and its drawn width is at least the cat's drawn width; the dog stays horizontally centered with its paws two rows above the message row as today. At 86x22 the dog is at least 15 rows tall and 24 columns wide; at 60x28 at least 22 rows by 27 columns; at 122x56 about 38 rows tall and about 46 columns wide ("cat height, wider").
2. (user) Yard props (house, fence, tree, bush, sun, clouds, grass line, shadow and front tufts) keep their current sizes and rows; the dog is drawn in front of them, covering whatever is behind it. Nothing is clipped at 60x20, 60x28, 80x24, 86x22, 120x40, 122x56.
3. (user) Standing poses (walk, fetch, dig, roll, bark, pet, eat) scale with the new seated height (side view roughly as tall as the seated dog, as `geo_dog` does now); the nap keeps its current head-in-the-door size, house and `--nap` behavior.
4. (default) At 60x20 the dog never falls below today's minimum (6 rows) and the head never reaches row 0; the footer and message row are untouched.
Visits
5. (user) During a visit the dog's stage is the whole pane width (minus a 1-column margin); guests may stand in front of the doghouse or the tree. The dog and guests shrink only by the engine's `target` (as the cat room does), never by the extra house-to-tree fit; `visit_scale` returns `target`.
6. (user) A visiting cat or squid on the dog's lawn is drawn at about 3/4 of the dog's drawn height (via `guest_fit`), feet on the dog's ground row; its horizontal slot and drift keep it from overlapping the dog's body (a 1-column gap), overlapping props is fine.
7. (default) The dog visiting a cat or squid is drawn at the host's size rules (hosts decide), unchanged from today.
8. (default) Messages (mouse, ink, bark reactions), games, startle and splat keep working at the new sizes; no guest is placed off-pane.
Unchanged
9. (carried) Squid golden test still passes; cat room unchanged; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean. Existing dog tests are updated to the new dims rather than deleted; the yard-prop/dog overlap test is changed to allow the dog in front of props.
10. (default) README/wiki `Dog.md` sentence on visits updated (guests may stand in front of the props, guests about 3/4 of the dog's height); idle and visit wiki images re-shot and pushed on `master`.
11. (user) `plans/WORKER_NOTES.md` "Show first": two live terminals side by side at about 86x22 (the user's split pane), dog and cat; then a live visit (cat visits dog) at the same size; then stills (Firefox, one window each) of idle dog and dog with a cat guest at 60x28, 80x24, 120x40 and 122x56. Never pause the live app with a job stop.

## Constraints
Rust, crossterm + ratatui + rand 0.9 as in the repo; the engine never matches `Kind::Dog`; all dog sizing stays in `dog_art.rs`/`dog.rs` via the `Pet` trait. The squid rng stream must not be touched.

## Acceptance criteria
- [ ] R1: `tmux` captures at 86x22, 60x28, 122x56 (`--solo`) for dog and cat; count the dog's rows and columns; dog ≥ cat in both at each size, 122x56 dog ≈ 38 rows.
- [ ] R2: in the same captures the house, fence, tree and sun are at the same rows/columns as in `plans/archive` ev12 stills; dog cells cover prop cells where they meet; nothing cut at the pane edge at 60x20 and 60x28.
- [ ] R3: press `space` (fetch) and `p` at 86x22 — the standing dog is about as tall as the seated one; `--nap` at 120x40 matches the archived nap still.
- [ ] R4: 60x20 capture: dog ≥ 6 rows, row 0 is sky, footer intact.
- [ ] R5, R6: two 86x22 panes, cat presses `v`; in the dog's pane the guest cat is about 3/4 of the dog's height, feet on the grass, may overlap house/tree, does not overlap the dog; the dog is no smaller than the cat room's host at the same size.
- [ ] R7: dog presses `v` to a cat pane; the dog in the cat room looks as today.
- [ ] R8: during the visit press `space` in both panes; bark/mouse reactions show; no sprite off-pane.
- [ ] R9: `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` exit 0; golden test passes.
- [ ] R10: wiki `Dog.md` diff and new images on origin/master.
- [ ] R11: WORKER_NOTES lists the show order; the user sees dog vs cat side by side first.

## Amendments
- 2026-10-15 "Yes, though the dog is much lower in the frame -- the dog should be level with the cat"
  - [ ] (user) In side-by-side dog and cat panes of the same size, the seated dog's top and bottom rows are level with the cat's (not sitting noticeably lower in the frame).
- 2026-10-15 "When the cat visits, both animals go way smaller for some reason. That's not what I want"
  - [ ] (user) When a cat (or squid) visits the dog at the user's split size (~65-86 cols x 22-23 rows), the host dog stays its solo size and the guest is about 3/4 of that; neither shrinks when the visit starts.
    Replaces: R5 "The dog and guests shrink only by the engine's `target`"; `visit_scale` returns `target`.
- 2026-10-15 "For some reason, one of the eyes is smaller than the other at my standard terminal size."
  - [ ] (user) At the user's split pane size (~65-86 cols x 22-23 rows) the seated dog's two eyes are drawn the same size (mirror images of each other).
- 2026-10-15 "Also the sleeping animation wasn't quite right-- the eye merged into the nose"
  - [ ] (user) In the dog's nap (head in the doghouse door, `--nap`), the closed eyes stay separate from the nose with visible fur between them at every nap frame.
- 2026-10-15 "Dog eyes look wrong now, idk what changed: (see image)" (image: idle dog at the user's split size, each eye's white shine sitting in the eye's outer top corner)
  - [ ] (user) At the user's split pane size (~65-86 cols x 22-23 rows) the seated dog's eyes look natural to the user, as they did before the eye-size fix, while both eyes stay the same size.
