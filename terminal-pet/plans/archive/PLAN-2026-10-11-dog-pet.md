# Spec: add a backyard dog pet and a `Pet` trait + checklist so new pets follow one process

## Ask
"I want to add a dog pet. I also want to standardize the process for adding new pets, since I'm thinking I'll want to add more in the future"

Answers:
- Dog: "Backyard dog" — full-screen ASCII dog in a yard: fence, grass, doghouse, a tree; `f` tosses a biscuit it catches, `space` throws a ball it fetches, `p` makes it wag and roll over, `c` cycles breeds. Drag = scratch, click = boop (head tilt), scroll = ruffle (shake off).
- Visits: "Dog sends a Bark, cat/squid react" — `space` with a guest nearby sends `Msg::Bark`: the cat arches and puffs its tail, the squid jets away then returns. Incoming toy mouse: dog chases it; incoming ink: dog shakes it off.
- Process: "Pet trait + checklist doc" — a `Pet` trait (poses, draw, reactions, visit messages, breed/color list) implemented per pet in `src/<pet>.rs` + `src/<pet>_art.rs`; `Kind`-specific `if` branches in app.rs/social.rs replaced by trait calls; `wiki/Adding-a-pet.md` checklist (files, CLI, wiki page, golden test, README) that the dog is the first to follow.
- Verify: "Squid golden test still passes", "Cat looks and acts the same" (headless tmux captures before/after match for the same `--seed`), "Live run of dog + cat + squid visiting" (three terminals, `v`, screenshots into the wiki), "tests + clippy + fmt clean".
- Breeds: "8 breeds" — golden, lab (black), husky, corgi, dalmatian, beagle, poodle (white), german shepherd; default random; `--breed <name>` and `c` to cycle, like the cat.
- Idle: "Sniff, dig, nap, scratch, chase tail, bark at nothing" — short trips across the yard, pauses to sniff the grass, digs a hole that fills back in, naps in the doghouse, scratches an ear, spins after its tail, one bark with a `Woof!` message.
- Docs: "Wiki Dog page + README + screenshots" — `wiki/Dog.md` like `Cat.md`, a dog row in `Breed-Gallery.md`, README hero gets a dog image (`docs/dog-pet.png`), `--help` lists dog, wiki pushed.
- Default: "Squid stays default, squid code untouched" — squid keeps its own code path exactly as is; the trait only routes cat and dog.

## What to build
Add `terminal-pet --pet dog`: a third full-screen pet, a dog in a backyard, with 8 breeds, its own idle behaviors, feed/pet/play reactions, mouse touch, and visits that exchange a new `Bark` message with the cat and squid. Do it by first extracting a `Pet` trait that the cat implements (with no visible change to the cat or squid), then implementing the trait for the dog, so the `if self.kind == Kind::Cat` branches in `app.rs`/`social.rs` become trait calls for non-squid pets. Document the steps in `wiki/Adding-a-pet.md`, which the dog is the first pet to follow, and ship a Dog wiki page, a Breed-Gallery row, README image, and `--help` entry.

## Facts
- `Kind` is `{Squid, Cat}` in `src/app.rs:23`; `Kind::Cat` is branched on 17 times in `app.rs`, 17 in `social.rs`, 6 in `lib.rs`, 5 in `cat.rs`, 2 in `art.rs` (grep, 2026-10-11).
- `src/lib.rs:84` parses `--pet` from "squid, cat"; `--breed` uses `cat::breed_list()`; `help()` at line 330; `pet.unwrap_or(Kind::Squid)` at line 104.
- `src/link.rs` `Msg` has `Arrive(u8)` / `ArriveCat(u8)` (`ARR` / `ARRC` wire tags), `Fish`, `Ink`, `Mouse`, `Bubbles(f32)`; `social.rs:310-341` picks `Msg::Mouse` for cats and `Msg::Ink` for squids on `space`.
- Squid golden test lives in `src/art.rs:893` `mod golden`. AGENTS.md: never touch the squid rng stream from non-squid code.
- Wiki is a gitignored clone at `wiki/` (branch `master`): `Cat.md`, `Squid.md`, `Breed-Gallery.md` (sections `## Cats`, `## Squid colors`), `Visits.md`, `Controls.md`, `Development.md`, `Home.md`, `images/`.
- Headless testing: `tmux -L x new-session -d -x 120 -y 40 ./target/release/terminal-pet --pet cat` + `capture-pane -p`; `scripts/ansi2png.py` renders captures to PNG. Two pets together need a short `XDG_RUNTIME_DIR`.
- Old plan (remove squid-pet binary) moved to `plans/archive/PLAN-2026-10-08-remove-squid-pet-binary.md`; no `plans/EVAL.md` existed.

## Requirements
1. (user) `terminal-pet --pet dog` runs a full-screen dog in a backyard: fence along the bottom, grass, a doghouse on one side, a tree on the other; redrawn to fit on resize like the cat's room. `--ascii` and `NO_COLOR` variants draw without Unicode / color.
2. (user) 8 breeds: golden, lab (black), husky, corgi, dalmatian, beagle, poodle (white), german shepherd. `--breed <name>` picks one (unknown name → error listing them), default random; `c` cycles with a message like the cat's ("I'm a corgi today!"). Each breed has a distinct fur palette and the corgi is visibly shorter-legged. (default) `--breed` is accepted for the dog as well as the cat; passing it for the squid stays an error as today.
3. (user) Idle: short walks across the yard; sniff the grass (nose down, pause); dig (a hole appears under it and fills back in after it leaves); nap in the doghouse (dog goes inside, only head/tail visible, eyes closed); scratch an ear with a hind leg; spin after its tail; one bark showing `Woof!`. (default) Also blinks, pants with tongue out when warm after play, and idle durations use `App::idle_duration` timings.
4. (user) `f` tosses a biscuit in an arc; the dog tracks it and catches it in its mouth (or picks it off the grass if it lands). `space` throws a ball; the dog runs after it, brings it back, drops it, and wags. `p` makes it wag hard and roll over, with hearts floating up. Reactions stack like today (pressing them together or repeatedly layers them).
5. (user) Mouse: click = boop (head tilt + message, e.g. `Arf?`); drag = scratch (wag, lean into the pointer, hearts); scroll = ruffle (whole-body shake-off). `--no-mouse` disables all three.
6. (user) Visits: dog pressing `space` while a guest is present sends a new `Msg::Bark` (wire tag `BRK`). A cat receiving a bark arches and puffs its tail; a squid jets away off-screen then returns. A dog receiving a toy mouse chases it across the yard; a dog receiving ink shakes it off (splat appears then is shaken away). Dog guests arrive via a new `Msg::ArriveDog(u8)` (`ARRD`, breed index). Dog joins chase, high-five and tag like the other pets. (default) Older builds that get an unknown tag ignore it, as today.
7. (default) Pressing `v`, the 20-30 minute visit timer, `--solo`, `--seed` determinism, and `q` behave for the dog exactly as for the cat.
8. (user) A `Pet` trait in the shared engine covers: pose/behavior set and timers, draw (pet + scene), key reactions, touch reactions, visit messages sent/received, breed-or-color list and names, messages shown on screen. `src/cat.rs`+`src/cat_art.rs` and `src/dog.rs`+`src/dog_art.rs` implement it. Every `if self.kind == Kind::Cat` in `app.rs`, `social.rs`, `lib.rs`, `art.rs` becomes a trait call or a `Kind::Squid` vs non-squid split; no cat- or dog-specific code remains in the shared files.
9. (user) The squid's code path and rng stream are untouched; the `golden` test passes byte-for-byte. The squid does not go onto the trait and stays the default pet with no `--pet`.
10. (user) The cat is visibly unchanged: for the same `--seed`, `--solo` and terminal size, a headless tmux capture at a fixed frame count before and after the refactor is identical. The worker records the before-capture before changing any code.
11. (user) `wiki/Adding-a-pet.md`: a numbered checklist for adding a pet — files to create (`src/<pet>.rs`, `src/<pet>_art.rs`), trait methods to implement, `Kind` variant, `--pet`/`--breed` wiring and `--help`, `Msg::Arrive<Pet>` and any new visit message with its wire tag, reactions to every existing message, headless capture check, golden test, wiki page + Breed-Gallery row + README image, AGENTS.md note. The dog follows every step and the page says so; `Development.md` and `Home.md` link to it.
12. (user) Docs: `wiki/Dog.md` structured like `Cat.md` (keys, mouse, what it does, visits); a `## Dogs` section in `Breed-Gallery.md` with one image per breed; `docs/dog-pet.png` added to the README hero row and the README feature list mentions the dog, bark, 8 breeds and `--pet dog --breed <name>`; `Controls.md`/`Visits.md` mention the bark; `--help` lists dog and dog breeds. Wiki committed and pushed on `master`.
13. (user) Live verification: three terminals (dog, cat, squid) with a short `XDG_RUNTIME_DIR`, `v` pressed from each; the dog visits both and both visit the dog; the bark, incoming mouse and incoming ink reactions are all seen; screenshots of these go into `wiki/images/` and `Dog.md`.
14. (default) AGENTS.md is updated to name the dog modules, the `Pet` trait and the checklist page.

## Constraints
- Rust with crossterm + ratatui + rand 0.9, as the repo uses; no new crates unless one is needed and named in Facts.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` must pass.
- Only `plans/`-external edits are the source, docs, README, AGENTS.md and the wiki clone.

## Acceptance criteria
- [ ] R1: `terminal-pet --pet dog` in a 120x40 tmux shows fence, grass, doghouse, tree and a dog; `--ascii` and `NO_COLOR=1` variants render without panic.
- [ ] R2: `--breed` accepts all 8 names, rejects `--breed sphinx` with the list, and `c` cycles through 8 with a message.
- [ ] R3: a `--seed 1 --solo` run captured over several minutes shows sniff, dig (hole then grass again), doghouse nap, ear scratch, tail spin and `Woof!`.
- [ ] R4: `f`, `space`, `p` each produce the described sequence; pressing all three together layers them.
- [ ] R5: click, drag and scroll produce boop, scratch and shake; `--no-mouse` produces none.
- [ ] R6: unit test encodes/decodes `BRK` and `ARRD`; social test: dog `space` with a guest enqueues `Msg::Bark`; cat and squid handlers react to `Msg::Bark`; dog reacts to `Msg::Mouse` and `Msg::Ink`.
- [ ] R7: `v` triggers a visit from a dog; `--solo` dog never links.
- [ ] R8: `grep -n "Kind::Cat\|Kind::Dog" src/app.rs src/social.rs src/lib.rs src/art.rs` returns only `Kind` definition, `--pet` parsing and arrive-message mapping (no behavior branches).
- [ ] R9: `cargo test golden` passes; `git diff` of squid rng calls in `app.rs`/`art.rs` is empty.
- [ ] R10: before/after `capture-pane -p` of `--pet cat --seed 7 --solo` at the same frame are byte-identical (`diff` empty), recorded in `plans/WORKER_NOTES.md`.
- [ ] R11: `wiki/Adding-a-pet.md` exists with the listed steps, linked from `Development.md` and `Home.md`; each step points at a dog file/line that did it.
- [ ] R12: `wiki/Dog.md`, `## Dogs` gallery section with 8 images, `docs/dog-pet.png` in README, `--help` output lists dog; `git -C wiki log origin/master` includes the commit.
- [ ] R13: screenshots in `wiki/images/` show dog hosting a cat, dog hosting a squid, cat/squid reacting to a bark, dog chasing a mouse, dog shaking off ink.
- [ ] R14: AGENTS.md names `src/dog.rs`, `src/dog_art.rs`, the `Pet` trait and `Adding-a-pet.md`.

## Amendments
- 2026-10-11 "Doesn't look right. It's not in the same style as the cat and the squid. The proportions also just look off" / "The roll over just looks weird. The whole thing just doens't quite look right, and again it doesn't fit with the style of the other two"
  - [ ] (user) Seen next to `--pet cat` and the squid at the same terminal size, the dog and its yard are drawn in the same art style as those two (same kind of shading, outline and level of detail), and the dog's body, head and legs are in believable dog proportions.
  - [ ] (user) The `p` roll-over reads clearly as a dog rolling onto its back and back up.
    Replaces: nothing; adds to R1 and R4.
- 2026-10-11 "Roll over needs in between frames, and the belly shouldn't be such a different color. Also, on second look, the proportions still aren't quite right. The dog doesn't look super cute"
  - [ ] (user) The `p` roll-over shows in-between frames (going onto the back and coming back up), not a jump between poses.
  - [ ] (user) The dog's belly is close to its fur color, not a sharply different color, in every breed.
  - [ ] (user) The dog's proportions look right and the dog looks cute, next to the cat and squid at the same terminal size.
    Replaces: nothing; tightens the 2026-10-11 amendments above.
- 2026-10-11 "Smooth, but it looks weird. Like the dog is sitting down. The dog also still looks weird-- (see image). There's this weird thing hanging around." / "The dog is super tiny."
  - [ ] (user) Mid roll-over (`p`), the dog reads as lying on its side/back, not as a dog sitting down.
  - [ ] (user) Standing side view: no dark shape hangs below the belly between the front and back legs.
  - [ ] (user) In equal side-by-side panes (dog, cat, squid at the same pane size), the dog is drawn at a size comparable to the cat and squid, not tiny in a corner.
    Replaces: nothing; tightens the 2026-10-11 proportions amendment.
