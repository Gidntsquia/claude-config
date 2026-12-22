# Spec: real-dog roll-over flipbook, profile dog with muzzle and jointed breed legs, squid guest fits the yard

## Ask
"Replan based on plans/EVAL.md" — EVAL round 5 (2026-10-11): squid eyes, head-turn, wiki, visits, cat-identical and ascii all passed and stay. Open: roll-over poses, standing/walking profile, squid guest in the yard.

User said (eval):
- "The dogs legs should never be all four up like in frame 3. Research online what a dog rolling actually looks like"
- "Dog nose is missing in side profile. The lefs also look unnatural (like sticks) instead of dog legs"
- "Doesn't look right yet. We need to look into this more"
- "Actually, the squid doesn't look quite right when it visits the dog. Everything else looks fine"

Answers:
- Roll: "Real roll sequence" — seated → lies down on belly (sphinx) → drops onto one side, legs out to that side → twists onto back with legs loosely bent and tucked, never straight up, head tilted back → flops to the other side → stands → sits. No frame has all four legs pointing up.
- Profile dog: "Real dog profile" — head in profile with a muzzle sticking out ending in a dark nose, one eye, one floppy ear; legs with a bent joint (hock on hind legs, slight knee on front) and a paw at the bottom; chest deeper than the belly. Same height and coat as the seated dog.
- Squid guest: "Too small and cut off" — same relative size as in the cat room (about 60% of the dog's height), full tentacles visible, floating above the lawn next to the dog, nothing clipped.
- Verify: "Stills, then live" — flipbook image, seated/standing/walking comparison, dog-hosts-squid still, then live `p` loop and fetch loop at 120x40. Distrust: any frame with all four legs straight up, a side-view head without a nose, or straight stick legs.
- Back frame legs: "You decide based on research. I'll know if its right when I see it"
- Timing: "You decide, I'll know its right when I see it"
- Still head: "Front face when still, profile when moving" (last round's rule, kept)
- Legs: "Breed-dependent length" — jointed with paws, short legs for dachshund and corgi, long for shepherd/dalmatian/poodle.

## What to build
Replace the current six roll frames with a hand-drawn sequence that follows how a real dog rolls: it lies down first, flops onto one side, twists over its back with legs bent and tucked against the body, lands on the other side, gets up and sits. Redraw the side-view dog so it reads as a dog seen from the side: profile head with a protruding muzzle and dark nose, one eye and one ear, deeper chest than belly, and legs with joints and paws whose length depends on the breed, keeping the seated dog's height and coat; the front face is still used when the standing dog is not moving. Make the squid guest in the backyard as big and complete as it is in the cat room, floating on the open lawn beside the dog. Prove each with stills before live review and re-shoot the affected wiki images.

## Facts
- Real roll (AKC / Rover / fotp training guides, 2026-10-11): starts from a down (sphinx: belly on ground, front legs forward, hind legs tucked); nose turns toward the shoulder and the dog flops flat on its side; the hips follow and the dog passes over its back and onto the other side; then it rises. While on the back, legs are bent and held loosely near the body (front paws curled at the chest, hind legs bent at the hock), not extended upward. Leg detail was not in the guides; taken from how dogs are commonly seen lying belly-up.
- Current code: `src/dog_art.rs` `draw_sit` (line 775, seated front view), `Rig` side view (line 209), lying frames `draw_lying` (line ~1032) with `DogPose.roll` driven from `src/dog.rs:659`. The current flipbook (`wiki/images/dog-roll-flipbook.png`) has 6 frames; frame 3 shows four legs straight up (rejected).
- Squid guest in the yard: `src/dog.rs:1035` `guest_fit` returns `(0.4, h*0.3)` for `Kind::Squid`; in `wiki/images/dog-hosts-squid.png` the squid is ~8 rows tall against a 25-row dog, tentacles cut to one row, and it overlaps the doghouse roof. In the cat room (`docs/cat-toy-mouse.png`) the squid is about the cat's height with full tentacles.
- Old plan → `plans/archive/PLAN-2026-10-11-roll-flipbook-standing-eyes.md`; eval → `plans/archive/EVAL-2026-10-11-roll-flipbook-standing-eyes-round5.md`.

## Requirements
1. (user) Roll sequence on `p`: distinct hand-drawn frames in this order: seated → down on belly (sphinx: chest on ground, front legs forward, hind legs tucked, head up) → flat on one side, all legs out to that side → on the back, belly up, head tilted back → flat on the other side → standing (profile) → seated. At least one in-between frame between side and back each way (diagonal, back partly down) so the rotation reads as a twist, 7–9 frames total.
2. (user) No frame has four legs straight up. On the back: front paws curled down toward the chest, hind legs bent at the hock and splayed slightly outward, tail to one side; legs stay within the body's silhouette plus ~2 cells.
3. (user) Every roll frame uses the seated dog's head drawing at the seated size (profile head allowed in side frames; big face with shiny eyes, blush and nose otherwise), seated width/height scale, breed palette and markings; spine horizontal in all lying frames.
4. (default) Timing ≈ 4.5 s: down 0.6 s, side 0.5 s, twist 0.3 s, back 1.4 s with a small leg wiggle and tongue out, twist 0.3 s, other side 0.5 s, stand 0.4 s, sit 0.5 s; user judges live.
5. (user) Profile head (used while walking, chasing ball/biscuit/toy mouse, tail-spinning, carrying): muzzle protrudes ≥ 2 columns beyond the head toward travel direction and ends in a dark nose cell; one shiny eye; one floppy ear hanging at the back of the head; mouth line under the muzzle; head same height as the seated head.
6. (user) Front face when the standing dog is still (sniffing, digging, waiting): both eyes, blush, nose, as seated; switch follows movement direction with no snap beyond one cell.
7. (user) Profile body: chest deeper than the belly (belly line rises toward the hind legs by ≥ 1 row), back line slightly sloped, tail from the rump; body length ≈ 1.3× head width; total standing height within 10% of the seated height in the same pane.
8. (user) Legs in profile: 2 columns thick; hind leg angles back then down from a hock joint, front leg straight with a slight knee; each ends in a paw 3 columns wide; far legs in fur color one column offset; walking swings legs from hip/shoulder. Below the belly line only legs.
9. (user) Breed leg length: dachshund and corgi ≈ 0.3× body height; german shepherd, dalmatian and poodle ≈ 0.6×; others ≈ 0.45×; poodle legs keep their puff; body height adjusts so R7 total height holds.
10. (user) Squid guest in the yard: scale ≈ 0.6 of the dog's seated height (same ratio as cat room) with the whole squid (mantle, eyes, all tentacles) inside the pane, floating with a bob above the lawn, horizontally in the open lawn between the doghouse and the dog, never covering the doghouse or the dog, at 120x40 and 200x50. Reactions (startle on bark, ink) unchanged.
11. (user) Stills before live: `wiki/images/dog-roll-flipbook.png` (every roll frame side by side, 120x40, labeled), `wiki/images/dog-seated-vs-standing.png` (seated, front-face standing, profile walking) and `wiki/images/dog-hosts-squid.png` re-shot; paths in `plans/WORKER_NOTES.md` under "Show first".
12. (carried) Wiki: every `wiki/images/dog-*.png` showing a standing, walking or lying dog or a squid guest re-shot (dog-bark-squid, dog-chases-mouse, dog-shakes-off-ink, dog-full-width, dog-three-panes, breed images if they show standing); `docs/dog-pet.png` if it changed; Dog.md links the three stills; wiki committed and pushed on `master`.
13. (carried) Default idle is the seated front view; the dog sits back down after every action; seated geometry byte-unchanged; cat and squid drawing unchanged (`git diff HEAD -- src/cat.rs src/cat_art.rs src/art.rs` empty; squid golden hash 5248091251924366442).
14. (default) `--ascii` and `NO_COLOR=1`: `p`, space, `f`, `c` across all 11 breeds, no panic, every roll frame and profile renders.
15. (default) Lying and profile frames clear of the doghouse at 120x40; `guest_fit` for cat and dog guests unchanged.

## Constraints
- Rust, crossterm + ratatui + rand 0.9; no new crates.
- Dog changes only in `src/dog.rs` / `src/dog_art.rs` (squid guest placement is `Pet::guest_fit` in `src/dog.rs`); engine never matches `Kind::Cat`/`Kind::Dog`; never touch the squid rng stream.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` pass; `cargo install --path .` before hand checks.

## Acceptance criteria
- [ ] R1–R3: flipbook image reviewed: frames in the listed order, 7–9 frames, a sphinx frame first, no frame with four legs up, seated-size head in every frame, horizontal spine in lying frames.
- [ ] R4: live `p` at 120x40 runs ≈ 4.5 s and ends seated.
- [ ] R5–R6: comparison image: profile head has muzzle + dark nose + one eye + one ear; fetch loop shows profile while running, front face when stopped.
- [ ] R7–R8: comparison image: chest deeper than belly, jointed legs with paws, no straight 2-cell sticks; seated vs standing heights measured from captures within 10%.
- [ ] R9: `c` through all 11 breeds standing: dachshund/corgi visibly short-legged, shepherd/dalmatian/poodle long-legged, heights still within 10% of seated.
- [ ] R10: dog-hosts-squid 120x40 capture: squid ≈ 60% of dog height, tentacles fully drawn, not touching doghouse or dog; same at 200x50.
- [ ] R11–R12: three stills exist and are newer than this plan; `git -C wiki log origin/master -1` is the re-shoot commit; Dog.md links them.
- [ ] R13: `cargo test golden` asserts 5248091251924366442; `git diff` for cat/squid files empty; `--seed 1 --solo` 3 min captures: seated between actions.
- [ ] R14: `--ascii` and `NO_COLOR=1` runs stay alive through the key sequence.
- [ ] R15: 120x40 `p` capture and walk capture clear of the doghouse.
- [ ] Checks: cargo test, clippy, fmt clean.

## Amendments
- 2026-10-11 "The squid should be bigger, like 80% of the dog height"
  - [ ] (user) Squid guest in the yard is ≈ 0.8 of the dog's seated height, still whole (mantle, eyes, tentacles) inside the pane and clear of the doghouse and dog at 120x40 and 200x50.
    Replaces: R10 scale ≈ 0.6
- 2026-10-11 "The back legs when sitting down look much thicker than when its walking"
  - [ ] (user) The walking/standing dog's hind legs look as thick as the seated dog's hind legs in the seated-vs-standing still and live.
- 2026-10-11 "The amount of time in each pose isn't quite right, but the key frames look decent. The dog seems to pause in the middle for some reason"
  - [ ] (user) Live `p` roll flows without a visible stall in the middle; each pose's hold time looks natural to the user. Key frames stay as they are.
    Replaces: R4 timing numbers
- 2026-10-12 "Still feels like it stalls mid roll. Its not clear if it changed at all since last time"
  - [ ] (user) Live `p` at 120x40: the dog moves continuously from sphinx through the back to the other side with no pose held long enough to read as a pause; the user sees a clear difference from the round-6 roll.
    Replaces: the 2026-10-11 roll-stall amendment (not met)
