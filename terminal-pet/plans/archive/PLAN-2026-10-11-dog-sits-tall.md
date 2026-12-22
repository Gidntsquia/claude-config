# Spec: dog sits tall and fills its pane like the cat and squid; squid eyes fit a narrow head; roll-over and chest fixed

## Ask
"Replan based on plans/EVAL.md" — EVAL round 3 (2026-10-11) left open: squid eye size bug in a ~1/3-width pane; dog tiny in a 1/3-width pane next to cat and squid; mid roll-over the dog looks like it is sitting; a dark shape hangs under the dog's belly between the legs.

Answers:
- Squid eyes: "Eyes too big for the narrow head" — eyes sized from head height while the head is squeezed in width.
- Dog size: "the dog should be in a different pose that allows it to fill the space like the cat and the squid-- maybe sitting?"
- Roll-over frames: "Lying on its side, legs out sideways" — standing → side, legs out horizontally → on back, four legs up, belly showing → side → up; no upright torso at any frame.
- Belly shape: "Just feels like a weird thing hanging from the chest, which I don't like. This should be fixed with the previous fix anyway, though"
- Sit when: "Sitting is the default idle pose, everywhere" — gets up to walk, sniff, dig, fetch, roll over, then sits again.
- Facing: "Facing the viewer" — front view like the cat: head, chest, two front paws, tail curling out to one side; eyes follow look direction; tongue when panting.
- Squid safety: "Any size may change, golden updated" — "but the eyes need to work still at all sizes-- in other words, I don't want to see regression on that"
- Verify: "Three equal panes side by side" + "Headless captures compared to the cat" + "It should be full height, not full width for the dog. It should be like the squid and the cat."

## What to build
Redraw the dog so its default idle pose is a tall, front-facing sitting dog whose height scales from the pane rows (like `geo_cat`/`geo_s`), so in a 1/3-width pane it has the same visual weight as the cat and squid; the dog stands up (side view) only for walking, sniffing, digging, fetching and rolling, and that side view no longer has a dark shape under the chest. Rework the `p` roll-over in-between frames so the body stays horizontal (on its side, then on its back) and never reads as sitting. Fix the squid's eye sizing so eye size follows head width as well as head height, at every terminal size, re-recording the golden file once. Everything else from the archived dog plan (R1–R14 and the earlier amendments, all passed) stays as built.

## Facts
- `src/dog_art.rs:44 geo_dog`: `maxw = w*0.17*scale` clamped 6..34 — width-driven; `src/cat_art.rs:13 geo_cat`: `total = h*0.68*scale`, `maxw = min(w*0.27, total*0.8)`; `src/art.rs:226 geo_s`: `total = h*0.8*scale` — both height-driven (read 2026-10-11).
- Reproduced in a 40x40 tmux pane: dog ~10 columns wide x 7 rows; squid fills the pane; squid eye ring is `rx = hh-1` columns wide (`src/art.rs:625`), from head height only, with `hwh = maxw*0.7` from width.
- Golden test: `src/art.rs:878 mod golden`, `solo_seed_matches_old_build`; AGENTS.md forbids touching the squid rng stream from cat/dog code (drawing-only changes do not touch rng).
- `~/.cargo/bin/terminal-pet` was older than `target/release`; run `cargo install --path .` before hand checks.
- Old plan → `plans/archive/PLAN-2026-10-11-dog-pet.md`; eval → `plans/archive/EVAL-2026-10-11-dog-pet-round3.md`.

## Requirements
1. (user) Default idle pose is a sitting dog facing the viewer: head, chest, two front paws, haunches, tail curling out to one side. Drawn in the cat's flat shaded style with the breed palette; eyes follow `look`; tongue shows when panting; blink and ear scratch happen seated.
2. (user) Dog geometry scales from pane height like the cat: seated dog total height ≈ 0.6–0.7 of the rows above the fence, width derived from height and capped by pane width. In a 40x40 pane the dog's drawn height is within 15% of the cat's drawn height in the same pane; in 120x40 it is not smaller than today. The doghouse, tree and fence shrink or move aside so the dog is never hidden behind them.
3. (user) The dog gets up into the side-view standing pose only for walking, sniffing, digging, chasing/fetching the ball and biscuit, chasing a toy mouse, tail-spinning and rolling; it sits back down when the action ends. (default) The standing side view is scaled from the same geometry so it is roughly the seated dog's height.
4. (user) Standing side view: nothing is drawn below the chest/belly line between the front and back legs except the legs themselves; belly underline in fur color; far-side legs, if drawn, are in fur color one column offset, not a dark block.
5. (user) `p` roll-over frames in order: standing → lying on its side with legs pointing sideways → on its back with all four legs up and belly showing → on the other/same side → standing → sitting. The spine stays horizontal and the head at belly height in every in-between frame; no frame shows an upright torso.
6. (user) Squid eyes: eye ring width and height derive from both head width (`hwh`) and head height, so each eye is at most ~1/4 of the head width and both fit inside the head at any pane size from 20x10 to 300x80; closed/blink/shine variants fit the same box. The golden file is re-recorded once after the change; no other squid behaviour or the rng stream changes.
7. (user) No squid regression at other sizes: headless captures at 120x40, 80x24, 40x40 and 200x50 show eyes inside the head, symmetric, with ring, centre and shine visible when open.
8. (default) Guest sizing (`Pet::guest_fit`) and visits still place cat/squid guests sensibly next to the taller seated dog; dog guests in the cat room and squid tank use the seated pose.
9. (default) `--ascii` and `NO_COLOR=1` variants of the seated dog, side view and roll-over render without panic.
10. (default) Wiki `Dog.md` and `Breed-Gallery.md` dog images are re-shot with the seated dog; `docs/dog-pet.png` in the README is replaced; wiki pushed on `master`.
11. (user) Verification evidence: one terminal split into three equal ~1/3-width tmux panes (dog, cat, squid) plus a full-width dog, screenshots into `wiki/images/`; headless 40x40 captures of all three pets with measured drawn heights recorded in `plans/WORKER_NOTES.md`.
12. (default) Cat remains byte-identical: `--pet cat --seed 7 --solo` 120x40 capture before/after is identical.

## Constraints
- Rust, crossterm + ratatui + rand 0.9, as in the repo; no new crates.
- Engine never matches `Kind::Cat`/`Kind::Dog`; dog changes live in `src/dog.rs`/`src/dog_art.rs`; squid eye change only in `src/art.rs` drawing code.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` pass.

## Acceptance criteria
- [ ] R1: 120x40 `--pet dog --solo --seed 3` capture after 2 s shows a front-facing seated dog with paws, tail and eyes.
- [ ] R2: 40x40 captures of dog and cat: dog drawn height within 15% of the cat's; 120x40 dog not shorter than the pre-change build (height counted from captures, numbers in WORKER_NOTES.md).
- [ ] R3: a `--seed 1 --solo` run over several minutes shows the dog standing for walk/sniff/dig and seated between them.
- [ ] R4: standing-pose capture has only leg columns below the belly line (no dark block between legs), in every breed via `c`.
- [ ] R5: frame-by-frame captures during `p` show side → back (four legs up) → side; none has an upright torso.
- [ ] R6: new test asserts squid eye width ≤ head width / 4 and inside the head at 40x40, 80x24, 120x40, 200x50; `cargo test golden` passes against the re-recorded file.
- [ ] R7: 4-size squid captures reviewed, eyes correct in each.
- [ ] R8: a cat visiting the dog and a dog visiting the cat are both fully visible in 120x40 captures.
- [ ] R9: `--ascii` and `NO_COLOR=1` dog runs through `p`, `space`, `f` without panic.
- [ ] R10: `git -C wiki log origin/master` has the re-shot images commit; README image updated.
- [ ] R11: three-pane screenshot and full-width screenshot in `wiki/images/`, linked from `Dog.md`.
- [ ] R12: cat before/after `diff` empty.
