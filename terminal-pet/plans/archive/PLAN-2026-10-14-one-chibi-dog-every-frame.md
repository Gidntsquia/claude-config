# Spec: one chibi dog in every frame — roll and profile redrawn to the seated dog's head, face, body and leg proportions

## Ask
"Replan based on plans/EVAL.md" — EVAL round 7 (2026-10-12): roll timing passed, R9 breeds and fetch passed, R13 and checks passed. Open: the rolling/standing/walking dog is not the seated dog.

User said (eval): "Yes, the timing is right, but now I notice a number of issues-- the dog that rolls is not the same as the dog that sits. I like the dog that sits. I want it to be that dog the whole time. Across all animations, the dog should be the same cute, chibi dog"

Answers:
- Roll style: "The face needs to look the same (white in the eyes instead of just black dots), the legs should be the same proportions, the body as a whole should be the same proportions. The dog shouldn't shrink weirdly to do the roll"
- Walking: "Chibi profile" — side view stays, redrawn to match the seated dog exactly: same head size/shape/eyes, short snout, same body bulk and leg thickness.
- Profile head: "We can have the profile view, but it needs to be in the chibi style."
- Verify: "Live only" — `p`, space, `f`, `c` at 120x40.
- Size rule: "Seated head everywhere" — the head in every roll and profile frame is the exact seated head size; body as bulky as seated, a lying dog about as long as the seated dog is tall.
- Profile face keeps: big eye with white shine, blush cheek, short snout (1–2 columns, small dark nose), seated ears (floppy/upright per breed, same size).
- Legs: "Same thickness, breed length" — chunky like seated; dachshund/corgi short, shepherd/dalmatian/poodle long as now.
- Live checks: p roll, space / f fetch, c breeds, nap walk to doghouse.

## What to build
Redraw every non-seated dog frame (the nine roll frames, the standing front-face pose, the profile walk/run/carry pose and the nap walk) so it is unmistakably the seated chibi dog: the same head cells at the same size, eyes drawn white with a black pupil, blush, small nose, short snout in profile, the seated ears, the seated body bulk and the seated leg thickness. The roll sequence and its timing stay as they are (sphinx → side → twist → back → twist → other side → stand → sit, ≈2.5 s); only the drawing of each frame changes so the dog never shrinks, stretches or swaps to a different-looking dog. Breed leg length and the squid guest stay as they are.

## Facts
- `wiki/images/dog-roll-flipbook.png` (current): lying frames draw the head about 2/3 of the seated head's size with dot eyes, the body about 1.6× the seated height long; frame 7 (stand) and the walking pose use `draw_profile_head` (`src/dog_art.rs:1821`) with a long muzzle and a dot eye. The seated face (`draw_sit_head`, line 865) has white eyes with a black pupil and a shine, blush, nose.
- Seated drawing: `draw_sit` (`src/dog_art.rs:749`); standing/profile: `draw_stand` (line 2032), `Rig` (line 216); roll frames driven from `DogPose.roll` in `src/dog.rs`. Round-7 roll times 0.45/0.3/0.2/0.35/0.2/0.3/0.35/0.4 s passed.
- Old plan → `plans/archive/PLAN-2026-10-12-real-dog-roll-profile-squid.md`; eval → `plans/archive/EVAL-2026-10-12-real-dog-roll-profile-squid-round7.md`.

## Requirements
1. (user) Head: every frame of every animation (roll frames 1–8, standing still, walking/running, carrying, tail-spin, nap walk, shake-off, bark) draws the head with the same row and column count as the seated head in the same pane; the round head shape is the seated one.
2. (user) Eyes: in every frame each visible eye is the seated eye (white block with a black pupil and shine), never a single dark dot. Front-facing frames show both eyes; profile frames show one.
3. (user) Face: blush mark on each visible cheek and the small dark nose in every frame, as seated. Happy grin/tongue on the moving dog stays (earlier user choice).
4. (user) Profile head: snout protrudes 1–2 columns beyond the round head and ends in the nose; no long muzzle. Ears are the seated ears (floppy for floppy breeds, upright for prick-eared), same size, one visible.
5. (user) Body: the lying and standing body has the seated body's bulk: body width in profile within 10% of the seated body width; a lying dog's length (nose to rump) within 10% of the seated dog's height; no frame scales the dog down or up relative to seated.
6. (user) Legs: thickness of each leg in profile and lying frames equals the seated front leg thickness (columns), with the same rounded paw; length per breed as now (dachshund/corgi short, german shepherd/dalmatian/poodle long, others medium).
7. (user) Roll on `p`: frame order and the round-7 timing (≈2.5 s, no held pose) unchanged; only the artwork of each frame changes. On the back: belly up, legs bent and tucked, never four legs straight up, head tilted back with the seated face (upside-down is allowed).
8. (user) Walking/running (space, `f`, chase, nap walk): chibi profile per R1–R6, with the walk cycle swinging the chunky legs; front face when the standing dog is still (kept).
9. (default) Breed markings and palette (ear color, muzzle patch, spots, poodle puff) appear on the profile and lying dog where the seated dog shows them.
10. (carried) Default idle is the seated front view; the dog sits back down after every action; seated geometry byte-unchanged; cat and squid drawing unchanged (`git diff HEAD -- src/cat.rs src/cat_art.rs src/art.rs` empty; squid golden hash 5248091251924366442); squid guest placement (≈0.8 of dog) unchanged.
11. (carried) All frames clear of the doghouse at 120x40; nap walk still passes behind the house.
12. (carried) `--ascii` and `NO_COLOR=1`: `p`, space, `f`, `c` across all 11 breeds, no panic, every frame renders.
13. (carried) Wiki: `dog-roll-flipbook.png`, `dog-seated-vs-standing.png` and every `wiki/images/dog-*.png` showing a standing, walking or lying dog re-shot; Dog.md text matches; wiki committed and pushed on `master`. `plans/WORKER_NOTES.md` "Show first" lists the live key sequence (user verifies live only).

## Constraints
- Rust, crossterm + ratatui + rand 0.9; no new crates.
- Dog changes only in `src/dog.rs` / `src/dog_art.rs`; engine never matches `Kind::Cat`/`Kind::Dog`; never touch the squid rng stream.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` pass; `cargo install --path .` before hand checks.

## Acceptance criteria
- [ ] R1, R5: 120x40 captures of seated, standing, walking and each roll frame (same breed, `--seed` fixed): head rows/cols equal seated; body width and lying length within 10% of seated.
- [ ] R2–R4: the same captures: white-with-pupil eyes, blush and nose in every frame; profile snout ≤ 2 columns; seated-style ear.
- [ ] R6: leg column count in profile/lying equals seated front leg; `c` through 11 breeds shows short/medium/long lengths.
- [ ] R7: live `p` at 120x40: same order and ≈2.5 s as round 7, no four-legs-up frame, dog does not shrink.
- [ ] R8: live space/`f` at 120x40: chibi profile while running, front face when stopped.
- [ ] R9: golden/lab/dalmatian/poodle/husky walking captures show their markings.
- [ ] R10: `cargo test golden` asserts 5248091251924366442; cat/squid diff empty; `--seed 1 --solo` 3-min captures: seated between actions; dog-hosts-squid capture unchanged in squid size.
- [ ] R11: solo run reaches a nap; dog never over the doghouse.
- [ ] R12: `--ascii` and `NO_COLOR=1` runs stay alive through the key sequence.
- [ ] R13: re-shot images newer than this plan; `git -C wiki log origin/master -1` is the re-shoot commit.
- [ ] Checks: cargo test, clippy, fmt clean.

## Amendments
- 2026-10-14 "It should be profile view during the roll-over."
  - [ ] (user) Live `p` at 120x40: every roll frame shows the dog in chibi side view (one eye, short snout), not the front face. Replaces: R7 front-facing roll frames.
- 2026-10-14 "during the walking animation, sometimes the white inside the eye disappears, which is weird"
  - [ ] (user) Live space/`f`/nap walk: the eye keeps its white shine in every walk frame.
- 2026-10-14 "The animation from profile to looking forward is a bit jarring"
  - [ ] (user) Live space/`f`: turning from side view to front face when the dog stops looks smooth, not a sudden swap.
- 2026-10-14 "when transitioning from side to front, the whole body needs to transition from side to front, not just the head" / "the turning of the head should happen with the body as well, and it's too slow in general. The speed of the turn should be fast still-- the turning is just a in-between frame to make it look more natural"
  - [ ] (user) Live space/`f` and after `p` at 120x40: when the dog turns from side view to front, head and body turn together through the in-between (three-quarter) frame; the turn is quick, a brief in-between, not a slow slide. Replaces: the 0.6 s head-only turn from round 8.
