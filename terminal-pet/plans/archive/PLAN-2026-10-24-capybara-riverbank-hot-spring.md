# Spec: a capybara pet on a riverbank with a hot spring

## Ask
"I want to add a new pet; a capybara." / "It has to be cute and look good in my standard split screen terminal size"
- Scene: "Riverbank with hot spring"
- Idles: "Soak in the water, Flop and nap, Bird on head, Graze"
- Keys: "f melon, p scratch, space roll"
- Verify: "Live at 86x22 plus side-by-side stills", "Compare to dog/cat panes in a visit"
- Size: "It's whatever size this very tmux pane is" (measured: 96x22)
- Variants: "Option 1 plus option 3" (coat colors plus one special, and fun costumes)
- Visit message: "Mud splash: new Msg::Splash"
- Reactions: "Unbothered, but with tells"

## What to build
A fourth pet, `--pet capybara` (alias `capy`), built through the `Pet` trait like the dog, following `wiki/Adding-a-pet.md`. The capybara sits on a grassy riverbank beside a steaming hot-spring pool with reeds; it grazes, soaks, flops for a nap and hosts a small bird on its head. `f` tosses a watermelon slice it chews, `p` gives a chin scratch (blissed face), `space` rolls it in the mud at the pool's edge and sends a new `Msg::Splash` to neighbours, who each react. It is unbothered by what arrives but shows small tells. `c` cycles coat colors, one special and costumed variants that survive `--ascii` and `NO_COLOR`. It must be cute and fit cleanly, full size, in a 96x22 pane; squid and cat output stay byte-identical.

## Facts
- Pane measured with `tmux display -p '#{pane_width}x#{pane_height}'`: 96x22. The dog rounds were checked at 86x22; both sizes must look good.
- `Pet` trait in `src/pet.rs`; checklist `wiki/Adding-a-pet.md` (14 steps). `Kind` enum in `src/app.rs:32`; wire tags `ARRD`/`BRK` in `src/link.rs` (`encode` ~48, `decode` ~77); arrive mapping in `src/social.rs` ~433. `Behavior` enum in `src/app.rs:14` holds per-pet idles (dog: Sniff, Dig, Nap, EarScratch, TailSpin, Bark).
- Dog hints line: `[f] biscuit   [p] pet   [space] ball   [v] visit   [c] breed   [q] quit`. README line 25/36 list pets and breeds; line 46-49 feature list.
- Previous eval (archived `plans/archive/EVAL-2026-10-23-dog-rolls-only-on-p.md`) shipped; unfinished there: R8 guest-drag check, `cargo test/clippy/fmt` run, docs grep. User said "Make sure its installed" (`~/.cargo/bin/terminal-pet` must match `target/release` after the build).

## Requirements
Identity and scene
1. (user) `--pet capybara` (also `capy`) starts the capybara. `Kind::Capybara`; `Kind::ALL`, `Kind::pet()`, `--breed`, `help()` and the `i` card know it. Engine code never matches `Kind::Capybara`.
2. (user) Scene: a grass bank across the bottom, a hot-spring pool on one side (water surface with a few `~` ripples, steam wisps rising as motes), reeds at the pool edge, a floating melon rind or yuzu as a prop. The capybara's feet row is the cat's paw row (3 + 68% of rows), as the dog's is, so visit panes sit level.
3. (user) Cute: rounded barrel body, blunt boxy snout, small ears, half-closed content eyes, tiny nostrils, visible whisker dots; the resting face reads as a calm smile. The body is at least cat height and about 70-81% of the pane height seated, drawn over the props.
4. (user) At 96x22 and 86x22: nothing clips, the pool, reeds, capybara and footer all fit, hints line fits on one row. At 60x20 and 120x40 it scales like the dog (`geo` scale).
Idles (reuse `App::idle_duration` cadence; new `Behavior` values)
5. (user) Graze: head down, jaw moves, one or two slow steps along the bank, small grass motes.
6. (user) Soak: walks to the pool, settles so only head and back show above the water line, steam rises more, eyes close; climbs out after.
7. (user) Flop and nap: lies flat on its side on the bank, eyes closed, `z` motes drift up; wakes on any key or drag.
8. (user) Bird on head: a small bird (3-4 glyphs) lands on the head, sits for a while, hops once, flies off. Also yawn and look-left/right from the shared set.
Keys
9. (user) `f`: a watermelon slice arcs in from a side and lands at the mouth; the capybara chews it (jaw, crumb motes) with a "Mmm" style message. Hints `[f] melon`.
10. (user) `p`: chin scratch; head lifts, eyes close fully, blissed smile, hearts; message like "Chin scritch ♥". Repeated presses extend it. Card drag label "Scratched"; drag verb "scratch".
11. (user) `space`: it waddles to the mud at the pool edge and rolls (a short flipbook, back to seated, mud flecks on the coat for a few seconds), and sends `Msg::Splash` when social. Hints `[space] roll`.
12. (default) Click: boop, nose wiggle, message like "Mrrp?". Scroll: ruffle, fur puffs and settles.
13. (user) Drag: eyes close, slow blissed smile, hearts trail the pointer, "Scratched" seconds count on the `i` card; no roll.
Variants (`c` cycle, index is the wire value)
14. (user) In order: brown, tan, dark, grey, pup (smaller, rounder), yuzu (yuzu on head), snowy (white, closed eyes), hat, bow, scarf, glasses, flower crown. Each differs in glyphs, not only color, so `--ascii` and `NO_COLOR=1` tell them apart; costumes draw the accessory. `c` shows the variant name.
Visits
15. (user) New wire message `Msg::Splash` (tag `SPL`) in encode/decode with round-trip test; `Msg::ArriveCapybara(u8)` (tag `ARRC`). Old builds ignore unknown tags.
16. (user) Splash reactions: cat shakes a paw, disgusted face, message; dog rolls in it happily; squid gets a brown cloud it puffs away; a capybara host or guest sits unbothered with mud flecks.
17. (user) Incoming to the capybara: toy mouse: watches it pass, ears twitch; ink: a splat, then it sinks into the pool to wash off; bark: one ear flicks, no startle.
18. (default) Guests of other kinds stand on the bank (`stage`, `visit_scale` like the dog); a capybara guest in the cat's, dog's or squid's scene has `guest_body`/`guest_fit`, reacts locally to mouse/ink/bark via `Guest`, and a drag on it blushes and closes its eyes.
Engine and quality
19. (user) Squid golden test passes; `--pet cat --seed 7 --solo` capture identical before and after; squid rng stream untouched.
20. (default) Unit tests: variants in order and parse, `c` message, each key, each reaction (mouse/ink/bark/splash), nap wakes on drag, wire round trips. `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean. Then `cargo install --path .` so `~/.cargo/bin/terminal-pet` matches `target/release`.
Docs
21. (default) `wiki/Capybara.md`, Breed-Gallery section with one PNG per variant, `docs/capybara-pet.png` in the README row and feature list, Controls.md and Visits.md (splash), Home.md and Development.md links, Adding-a-pet.md still accurate, AGENTS.md note naming `src/capybara.rs`/`src/capybara_art.rs`. Wiki pushed on `master`.
Showing
22. (user) `plans/WORKER_NOTES.md` "Show first": live `--pet capybara` in a tmux pane sized 96x22 and again at 86x22 for the user to drive; one PNG of seated, soak, nap, bird, melon, p, roll side by side via `scripts/ansi2png.py`, opened in Firefox; then three terminals (capybara host, cat and dog visiting, short `XDG_RUNTIME_DIR`) with a still showing the panes level and sizes right.

## Constraints
Rust, crossterm + ratatui + rand 0.9, as the repo uses. New code in `src/capybara.rs` (child module of `app`) and `src/capybara_art.rs`; shared engine changes only through the `Pet` trait, `Behavior`, `Msg` and the splash handlers. Rust via `. ~/.cargo/env`.

## Acceptance criteria
- [ ] R1: `terminal-pet --pet capy --solo` and `--pet capybara` start; `--help` lists it; `grep -n "Kind::Capybara" src/app.rs src/social.rs src/lib.rs src/art.rs` shows only the arrive mapping and `--pet` parse.
- [ ] R2-4: `tmux -L x new-session -d -x 96 -y 22` capture shows bank, pool, reeds, steam, full capybara, footer; same at 86x22, 60x20, 120x40 with no clipped rows.
- [ ] R5-8: a 3-minute `--seed` capture loop shows each of graze, soak, nap, bird frames.
- [ ] R9-13: key and mouse scripts (`tmux send-keys`, mouse SGR) produce the melon, blissed face, roll flipbook + mud, boop message, and drag hearts; drag never sets roll.
- [ ] R14: `c` twelve times cycles the names in order; `--ascii` and `NO_COLOR=1` captures differ per variant.
- [ ] R15-17: `msgs_round_trip` covers `SPL` and `ARRC`; three-terminal visit shows each pet's splash reaction and the capybara's tells.
- [ ] R18: capybara guest appears and reacts in the cat, dog and squid scenes.
- [ ] R19-20: `cargo test golden` passes; cat seed-7 capture diff empty; full check command clean; `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet`.
- [ ] R21: wiki files exist and `git -C wiki status -sb` is clean and pushed; README shows the capybara.
- [ ] R22: user says the live pet looks cute and right at 96x22; stills opened in Firefox.
