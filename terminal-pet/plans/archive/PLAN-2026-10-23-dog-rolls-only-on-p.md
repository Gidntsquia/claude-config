# Spec: the dog rolls over only on `p`; a mouse drag is a plain scritch

## Ask
"I want the dog roll over action to come from the pet action rather than the drag to fall more in line with the other pets"
- Drag look: "Wag + lean + tongue out"
- Drag during a roll: "Roll finishes untouched"
- Repeated p: "One roll, extra presses add wag"
- p while busy: "Roll after the current action ends"
- Drag on a napping dog: "Wakes, wags, no roll"
- Other pets: "Untouched, squid byte-identical"
- Verify: "Live dog at 86x22, drag then p", "Headless test: roll is 0 during drag", "Docs match", "Stills of drag vs p side by side" at "86x22 only"

## What to build
Today the shared drag handler (`App::pointer`, `Ptr::Drag`) switches on the same `app.pet` reaction the `p` key uses, and the dog's `update` turns any `pet.on` into the roll flipbook (`roll_at`), so scritching the dog starts it lying down. Separate the two for the dog: the roll-over plays only from a `p` press (`Key::Pet` through `on_press`), while a drag across the dog is a seated scritch — hard wag, lean toward the hand, tongue out, hearts, "Scritched" seconds on the info card — that never starts or alters a roll. Squid and cat code paths and behavior are unchanged.

## Facts
- `src/app.rs` ~line 672: on a counted drag over the host, `self.pet` is set to `React { on: true, dur: 1.0 }` (or extended by 1 s). `src/dog.rs` ~line 977: `if self.pet.on { p.roll = roll_at(r.st); ... }`. `on_press(Key::Pet)` sets `pet.dur = max(dur, ROLL_LEN)` on a fresh press (~line 1262). So a drag shows roll pose 1 (Down) and part of SideA for its first second.
- `roll_at` (dog.rs ~388) already plays one roll per reaction and keeps the dog seated and wagging for the rest of `pet.dur`. `roll_never_runs_on_into_a_walk` test exists (~line 2112). Cat's `p` is `bump(k, 0.0)` + hearts; cat drag = wag/lean/purr from `touch` only.
- Docs: `wiki/Dog.md` line 13 (roll on `p`), line 29, line 33 (drag = scritch: wagging, lean, hearts); `wiki/Controls.md` line 24; `README.md` line 28. Wiki is its own repo in `wiki/`, branch `master`.
- Old plan and eval moved to `plans/archive/PLAN-2026-10-15-dog-at-least-cat-sized.md` / `EVAL-…`.

## Requirements
Roll-over
1. (user) The roll flipbook (`DogPose::roll > 0`) starts only from a `p` key press. A fresh `p` with the dog seated starts the full 8-pose roll (`ROLL_LEN` ≈ 2.55 s) ending seated facing front, as today.
2. (user) Extra `p` presses while a roll plays or while the dog wags afterwards add seated hard-wag time (3 s each) and hearts; they never queue a second roll or hold a pose. One roll per reaction, as `roll_at` does now.
3. (user) `p` while the dog is walking, fetching, digging, eating or spinning: the dog finishes that moment, then rolls; the roll never runs on into a walk (existing test stays green).
4. (default) `p` on a napping dog wakes it and plays the roll, as today.
Drag (scritch)
5. (user) A drag across the seated dog never sets `roll` above 0 and never changes `pet.dur` in a way that starts a roll. While the pointer is on the dog it wags hard (`wag` = 1), leans its head toward the hand (`touch.touch`/`dir` as today), shows its tongue with the mouth a little open, hearts trail the pointer, the "Scritched" message shows, and `stats.drag_left` counts seconds on the `i` card.
6. (user) Dragging during a roll: the flipbook keeps its timing to the sit; the drag only adds hearts and scritch seconds. After the roll the dog wags under the hand.
7. (user) Dragging a napping dog wakes it (as today) into the seated scritch look; no roll.
8. (default) A drag on a visiting guest dog is unchanged (`Guest.touch.stroke`: blush, closed eyes, wag). A drag on the dog's cat or squid guest is unchanged.
9. (default) Click (boop, "Arf?") and scroll (shake-off, "Brrrr!") are unchanged.
Engine
10. (user) The squid is byte-identical (golden test) and the cat's drag and `p` behavior are unchanged; the engine never matches `Kind::Dog` — the distinction between a key pet and a drag pet reaches the dog through `App` state or the `Pet` trait, not a kind check.
11. (default) `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean. New test: drive `Ptr::Down` then `Ptr::Drag` across the seated dog for 2 s of frames and assert `roll_pose()` is `None` throughout and `wag`/tongue are on; a `p` press still reaches every `RollPose`.
Docs and showing
12. (user) `wiki/Dog.md` (lines 13, 29, 33), `wiki/Controls.md` (line 24) and `README.md` (line 28) say: `p` = hard wag and one roll-over with hearts; drag = scritch: wag, lean toward the hand, tongue out, hearts, no roll. Pushed on `master` in `wiki/`.
13. (user) `plans/WORKER_NOTES.md` "Show first": a live dog in a terminal at about 86x22; the user drags across it (seated, wagging, tongue, hearts, no roll), then presses `p` (full roll). Then one PNG at 86x22 with a mid-drag frame beside a mid-roll frame (`scripts/ansi2png.py`), opened in Firefox. Never pause the live app with a job stop.

## Constraints
Rust, crossterm + ratatui + rand 0.9 as in the repo. Dog changes in `src/dog.rs`/`src/dog_art.rs`; any shared change in `src/app.rs`/`src/pet.rs` must not alter the squid's rng stream or the cat's behavior. Follow AGENTS.md checks.

## Acceptance criteria
- [ ] R1, R3: `cargo test` passes `snap_roll`-style pose coverage and `roll_never_runs_on_into_a_walk`.
- [ ] R2: headless (`tmux`, `--pet dog --solo`), press `p` three times within 1 s: one roll, then seated wag through ~9 s; no frozen pose.
- [ ] R5, R6, R11: new test passes; headless drag capture shows the seated dog with tongue and hearts, no lying frame.
- [ ] R7: `--nap`, drag: dog wakes, sits, wags; no roll frame in captures.
- [ ] R4, R8, R9: headless checks on nap+`p`, guest drag, click, scroll match today's captures.
- [ ] R10: golden squid test passes; cat tests unchanged and green.
- [ ] R11: test, clippy, fmt all clean.
- [ ] R12: `grep -n roll wiki/Dog.md README.md wiki/Controls.md` shows the new wording; `git -C wiki status` clean and pushed.
- [ ] R13: user sees the live drag and `p` at 86x22 and the side-by-side PNG, says it works.

## Amendments
- 2026-10-23 "I want the dog to lean into my click when I drag across it like the cat and the squid. It doesn't do that now. Otherwise it's good"
  - [ ] (user) In a live `terminal-pet --pet dog` at ~86x22, dragging across the seated dog visibly leans the dog (head and body) toward the pointer, moving with it as the cat and squid do; still no roll.
    Replaces: the "leans its head toward the hand" part of R5, which the user could not see.
