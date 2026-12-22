# Spec: generalize squid-pet into terminal-pet and add a cat pet with breeds

## Ask
"This app is great. Now, I want to make generalize it; the repo should be terminal-pet, and I want to add a "cat" pet. Instead of different colors, it should be different breeds. I want petting, ruffling, and booping and all the other features from the squid, too"

Answers:
- Pet select: "terminal-pet --pet cat" (one binary `terminal-pet`; `--pet squid|cat`, default squid; `squid-pet` keeps working as an alias/symlink)
- Cat scene: "Cozy room" (rug/windowsill; dust motes or sunbeam instead of bubbles; plant or curtain at the edge instead of seaweed; cat walks sideways to new spots)
- Breeds: "Classic set" (tabby, black, calico, siamese, orange, tuxedo, gray, white — coat color and markings) AND "Shape differences too" (Maine Coon bigger/fluffier, Sphynx hairless, Scottish Fold ears down, Persian flat face)
- Right result: "Reads as a cat at a glance", "Every squid feature has a cat twin", "Squid unchanged", "Breeds visibly distinct"
- Cat actions: "Treat, laser dot, zoomies" (`space` shows a red dot the cat pounces at and misses, then zoomies across the screen; idle: stretch and groom)
- Cat touch: "Purr, slow blink, ear flick" (pet/stroke: eyes close, "Purrrr ♥", hearts, leans into hand, tail curls toward pointer; boop: nose scrunch + "Mrrp?", one heart; scroll: fur ruffles under pointer, ears flick, "Mrow~")
- Cross visits: "They visit each other" (cat in the squid's tank and vice versa; play moves adapt; each drawn in its own kind and breed/color)
- Naming: "Rename everything" (crate `terminal-pet`, README retitled with cat screenshot, docs/Development.md and AGENTS.md updated; user renames the GitHub repo/directory)

Last eval (2026-10-08, mouse petting round 3): verdict ship, nothing unmet.

## What to build
Turn squid-pet into terminal-pet: one Rust binary that runs either the existing squid or a new cat, chosen with `--pet`. The cat lives in a cozy room, comes in twelve breeds that differ in coat, markings and body shape, and has a cat version of every squid feature: feed, play, pet, mouse boop/stroke/ruffle, idle behaviors, breed cycling with `c`, visits and messages between pets on the same computer (including cat↔squid), stacking, `--ascii`, `--solo`, `--no-mouse`, `--seed`, `NO_COLOR`. The squid's look and behavior do not change.

## Facts
- Read `src/app.rs` (1337 lines): `App` holds squid-specific state (tentacle curl, puff, ink, bubbles) plus generic state (reactions, `Touch`, `msg`, presses, position); `PRESETS` is a flat list of 8 squid palettes; `Key::{Feed,Pet,Play}` with `msg()`; `pointer()` handles boop/stroke/ruffle with hit cells from the last frame.
- Read `src/art.rs` (816 lines): `render` → `draw_world` (seaweed, waves), `draw_bubbles`, `draw_fx`, `draw_squid`; `geo_s` sizes the body to ~80% of the window; golden tests `solo_seed_matches_old_build`, `fills_about_80_percent_and_centered`, 48 tests total.
- Read `src/social.rs` (1402 lines): visits, play moves (chase, tentacle high-five, ink tag, color flash chat), messages (fish toss, bubble stream, ink puff), shared-window layout; discovery is local, no network.
- `Cargo.toml`: package `squid-pet` 0.1.0, edition 2024, crossterm 0.29, rand 0.9, ratatui 0.30.2. README promises `cargo install --path .` puts `squid-pet` on PATH and Linux x86_64 release binaries.

## Requirements
Selection and naming
1. Crate and default binary are `terminal-pet`; `terminal-pet --pet squid|cat` picks the pet, default `squid`; `--help` lists it. A second binary target `squid-pet` behaves exactly like `terminal-pet --pet squid` (flags pass through). (user)
2. `--pet cat --color X` is an error naming `--breed`; `--pet squid --breed X` is an error naming `--color`. `--breed random` picks a breed at launch and respects `--seed`. (default)
3. README retitled "terminal-pet" with a cat screenshot (`docs/cat-pet.png`, captured at 120×40) next to the squid one, cat commands and a breed list; docs/Development.md and AGENTS.md describe the new layout (shared engine + per-pet modules). Release notes mention both binaries. (user)

Cat look and scene
4. The cat is drawn procedurally to fill ~80% of the window, sitting facing the viewer, with ears, eyes, nose, whiskers, front paws and a visible tail; it redraws on resize and at 120×40 and 300×90 the silhouette is unmistakably a cat with no clipped ears or tail. Below the minimum size it shows the same "too small" message as the squid. (user)
5. Scene: a rug the cat sits on, a windowsill/window at the top edge with a sunbeam, dust motes drifting slowly up through the beam in place of bubbles, a potted plant at one side and a curtain at the other in place of seaweed. The cat rests, then walks sideways in short trips to a new spot (tail and legs animate while walking). (user; default: prop placement)
6. Idle: blinks; slow-blinks now and then; ears flick; tail tip twitches; every so often it stretches (body lengthens, back arches), grooms (paw to face, several strokes) or looks around. Idle timing matches the squid's cadence. (user; default: timing)

Breeds
7. `--breed` accepts: tabby (default), black, calico, siamese, orange, tuxedo, gray, white, maine-coon, sphynx, scottish-fold, persian, random. `c` fades to the next breed in that order and shows "I'm a <breed> today!" like the squid's color line. (user)
8. Each breed is distinct side by side: tabby = brown with dark stripes and an M on the forehead; black = all black, green eyes; calico = white with orange and black patches; siamese = cream with dark mask, ears, paws, tail, blue eyes; orange = orange with lighter stripes; tuxedo = black with white bib, paws and muzzle; gray = solid gray; white = all white with blue eyes. Shape breeds: maine-coon = ~15% larger, shaggy outline, ear tufts, bushy tail; sphynx = hairless skin tone, wrinkle lines, no fur edge, large ears; scottish-fold = ears folded down, rounder head; persian = flat face, long fur outline, small ears. Shape breeds use their natural coats (maine-coon brown tabby, sphynx pink, scottish-fold gray, persian white). Markings must survive `--ascii`, 256-color and `NO_COLOR` (stripes/patches drawn with glyphs, not only color). (user; default: coat for shape breeds, eye colors)

Keys
9. `f`: a treat drops from the top; the cat watches it, bats it down with a paw when it lands in reach, eats it and puffs up (cheeks/body) like the squid. "Yum!" line. (user)
10. `space`: a red laser dot appears and darts around the screen; the cat crouches, wiggles, pounces and misses, then does zoomies (several fast dashes across the screen, tail puffed) before settling. "Wheee!" line. (user)
11. `p`: eyes close, purr line "Purrrr ♥", hearts float up, slight lean; same duration and stacking as the squid's `p`. Idle ink puff twin: an occasional sneeze (head jerk, "Achoo!"-style puff of motes). (user; default: sneeze)
12. Feed, pet and play stack with the same caps as the squid. `q`, Esc, Ctrl-C quit; `c` cycles breed; `v` visits. (user)

Mouse
13. Click on the cat = boop: nose scrunch, head bobs back, one heart from the clicked cell, "Mrrp?". Drag = stroke: hearts under the pointer, eyes close with blush, body leans toward the pointer column, tail curls toward the pointer, "Purrrr ♥". Scroll = ruffle: fur under the pointer ruffles (outline/texture glyphs jitter) and ears flick, "Mrow~", no hearts. Hit area = any cell drawn as cat; misses do nothing. Same frame latency, caps, resize-mid-drag and `--no-mouse` behavior as the squid. (user)

Social
14. Pets of either kind find each other; a cat visits a squid's tank and a squid visits a cat's room, each drawn in its own kind and breed/color. Play moves adapt: chase; high-five (paw↔tentacle); tag (ink from squid, pounce from cat); color/breed flash chat. Messages: fed pet tosses a fish/treat; squid bubble stream ↔ cat sends a mote stream; play sends an ink puff / a yarn-less pounce flash. Visit timing, `v`, and the 10‑minute cooldown unchanged. Guests react to mouse gestures in their own kind. (user; default: specific adapted moves)

Unchanged
15. With `--pet squid` (and `squid-pet`) every frame for a given `--seed` is identical to the current build; all existing tests pass unchanged. (user)
16. `--ascii`, `--solo`, `--no-mouse`, `--seed`, `NO_COLOR`, truecolor/256 fallback and the feelings line work the same for the cat. (user)

## Constraints
- Rust, crossterm 0.29, ratatui 0.30, rand 0.9 (existing stack). `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` must pass.
- Shared engine (terminal loop, Canvas, social, Touch, stacking) with per-pet modules for drawing, state and strings; no duplicated event loop.
- No network; discovery stays local as today.

## Acceptance criteria
- [ ] R1: `cargo install --path .` yields `terminal-pet` and `squid-pet`; `terminal-pet --help` lists `--pet` and `--breed`; `squid-pet --seed 42` and `terminal-pet --pet squid --seed 42` give identical tmux captures.
- [ ] R2: `terminal-pet --pet cat --color red` exits non-zero mentioning `--breed`.
- [ ] R3: README shows `docs/cat-pet.png`, breed list; docs/Development.md and AGENTS.md mention the per-pet layout.
- [ ] R4: tmux at 120×40 and 300×90 with `--pet cat`: ears, whiskers, tail visible, nothing clipped; user says it reads as a cat.
- [ ] R5: capture shows rug, window/sunbeam, plant, curtain, motes; over 2 minutes the cat changes x position.
- [ ] R6: over 3 minutes of capture at `--seed 1` a stretch, a groom and an ear flick each occur.
- [ ] R7/R8: 12 captures (one per breed) are pairwise different; `--ascii` and `NO_COLOR=1` tabby still shows stripes; `c` shows "I'm a black today!" after tabby.
- [ ] R9–R11: after `f`, `space`, `p` the capture shows treat/eat, laser dot + zoomies, closed eyes + hearts with the stated lines.
- [ ] R12: unit test: press caps for cat equal squid's.
- [ ] R13: unit tests for click/drag/scroll on cat cells give "Mrrp?", "Purrrr ♥", "Mrow~"; off-cat does nothing.
- [ ] R14: two tmux sessions, one cat one squid, `v` in one shows the guest in the other within 10 s drawn in its own kind.
- [ ] R15: golden seed test for the squid passes byte-for-byte; all 48 prior tests pass.
- [ ] R16: `--pet cat --ascii` capture has no non-ASCII glyphs; `NO_COLOR=1` capture has no color escapes.
