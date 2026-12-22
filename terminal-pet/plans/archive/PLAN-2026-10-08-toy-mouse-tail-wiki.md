# Spec: cat sends a toy mouse instead of ink, tail sweeps smoothly on drag, docs move to a GitHub wiki

## Ask
"The cat shoots ink when it visits a squid. Also, when I drag, the tail changes sides on the cat too abrubtly"

Answers:
- Cat sends on `p` with a squid present: "Toy mouse" (a small `~o` mouse skitters across to the squid; cat's own laser/zoomies still play locally)
- Squid's reaction to the mouse: "Startles" (flinches away and puffs up briefly ('!'), mouse keeps going off-screen)
- Old `=*!*=` sparkle flyer: "Replace with toy mouse" (mouse is the only thing the cat sends on play)
- Squid ink at a cat: "Cat gets inked, sneezes" (dark splat on fur, cat sneezes and shakes it off ('Pfft!'); ink tag stays, cat's turn uses its toy)
- Tail: "Swing through smoothly" (sweeps continuously from one side to the other over ~0.4 s as the pointer crosses, passing behind the body; no jump)
- Guest cat in the squid tank: "Yes, same everywhere"
- Verify: "Watch it live + tests" and "Screenshots"
- Screenshots: "We should make a wiki"; wiki home: "GitHub wiki"; pages: "Home + per-pet pages", "Controls reference", "Development", "Breed gallery"
- README / Development.md: "Look at the /write-readme skill" (`~/.claude/skills/write-readme/SKILL.md`)
- Captures: "tmux capture rendered to PNG" (same way docs/cat-pet.png was made)

## What to build
Two engine fixes and a docs move. In `src/social.rs`, a cat pressing `p` while a squid is in the scene (host or guest) launches a toy mouse flyer instead of an ink puff and sends a new `Msg::Mouse` on the link; the squid that receives it startles. Ink from a squid still lands on a cat, which sneezes it off. In `src/cat_art.rs`/`src/cat.rs`, the tail's side is an eased value that sweeps across over ~0.4 s instead of a sign flip on `touch.dir`. Then follow the write-readme skill: clone the GitHub wiki into gitignored `wiki/`, split README/Development.md into the listed pages, add the two new screenshots, and shorten the README in the house style.

## Facts
- `src/social.rs:290` `Key::Play` pushes an `ink: true` flyer and `Msg::Ink` for any pet kind; `src/art.rs:475` draws a cat ink flyer as `=*!*=`. `Msg::Ink` is handled at `social.rs:392` (`In::Ink`); `Mv::InkTag` is a visit game (`social.rs:717,824,1083`).
- `src/cat_art.rs:337`: `sx = 1.0 - 2.0*touch*[dir<0]`; `touch.dir` is set from pointer column each frame at `src/app.rs:584`, so the tail mirrors the instant the pointer crosses the body centre.
- `src/link.rs:28` `Msg` enum has line format `"{pid} INK"`; adding `MOUSE` is one variant + parse arm.
- GitHub repo `Gidntsquia/squid-pet`, wiki enabled, but `git ls-remote …squid-pet.wiki.git` → "Repository not found" (checked 2026-10-08): no first page exists. Per the skill, the user must open https://github.com/Gidntsquia/squid-pet/wiki/_new and click Save page before the clone works.
- Existing docs: README.md (Quickstart, Features, The cat, Release notes, Documentation, License), docs/Development.md (Build, Release binary, Tests, Colors), docs/squid-pet.png, docs/cat-pet.png. No capture script is checked in; cat-pet.png came from a tmux capture rendered to PNG (commit 696b1cb).

## Requirements
1. (user) Cat `p` with a squid present (visiting guest, or the cat visiting a squid tank) sends a toy mouse: a `~o` glyph pair (facing its travel direction, `o~` leftward) runs along the floor from the cat's front toward the squid at the same speed as fish today; `Msg::Mouse` goes over the link to that squid.
2. (user) The cat never emits `Msg::Ink` and never draws an ink/sparkle flyer; `=*!*=` is removed. Laser dot and zoomies on `p` are unchanged.
3. (user) A squid receiving the mouse (local flyer arrival or `Msg::Mouse`) startles: jerks ~2 cells away from the mouse, puffs for ~0.6 s, shows `!` above its head; the mouse continues off-screen. Rate-limited by `SEND_GAP` like fish/ink.
4. (user) Squid ink still hits a cat: a dark splat on the fur at the hit point for ~2 s, caption "Pfft!", cat does its sneeze (`Behavior::InkPuff` pose) and a shake-off. Ink tag with a cat in the scene is kept; when it is the cat's turn to tag, it throws the toy mouse.
5. (default) A squid-to-squid play is unchanged: ink puff, `Msg::Ink`, same glyphs and timing as today.
6. (user) Cat tail side is a continuous value in [-1, 1] eased toward the pointer side at a rate that takes ~0.4 s for a full swing; the tail's x-mirror is interpolated (passes behind the body), so between any two consecutive frames the tail tip moves at most ~3 cells at 120×40. On release it eases back to its rest side over ~0.4 s.
7. (user) R6 applies to the host cat and to a guest cat drawn in the squid tank.
8. (default) No cat change alters the squid rng stream: `solo_seed_matches_old_build` / the squid golden test still pass byte-identical.
9. (user) Tests: cat `p` with a squid candidate drains only `Msg::Mouse` from `outbox` (never `Msg::Ink`); squid `on_msg(Msg::Mouse)` enters the startle state; a drag across the cat from left edge to right edge over 10 frames produces no per-frame tail-tip jump > 3 cells; `Msg::Mouse` round-trips through `Msg::to_line`/`parse`.
10. (user) Two screenshots, made with a headless tmux session (`tmux -L x new-session -d -x 120 -y 40 …`, `capture-pane -e -p`) rendered to PNG as docs/cat-pet.png was: one of the cat with a visiting squid mid-mouse-throw, one of the tail mid-sweep during a drag. Saved to `docs/cat-toy-mouse.png` and `docs/cat-tail-drag.png`.
11. (user) GitHub wiki at `Gidntsquia/squid-pet.wiki.git`, cloned into `wiki/` (gitignored, `# GitHub wiki clone (its own repo)`), with pages: `Home.md` (one line per page), `Squid.md` (keys, mouse, colors, squid-pet.png), `Cat.md` (keys, mouse, breeds, cat-pet.png), `Visits.md` (how pets find each other, games, toy mouse and ink, cat-toy-mouse.png), `Controls.md` (every key and mouse gesture for both pets and what you see, cat-tail-drag.png), `Development.md` (content of docs/Development.md plus AGENTS.md module layout and the golden-test rule), `Breed-Gallery.md` (one 120×40 PNG per cat breed, 12, and one per squid color). Text moved from README/Development.md stays mostly verbatim.
12. (user) README rewritten per `~/.claude/skills/write-readme/SKILL.md` and its `references/style.md`: 60–90 lines, hero images kept, every wiki page linked from the Documentation section, how-it-works detail moved to the wiki; `docs/Development.md` removed once `Development.md` exists in the wiki; LICENSE kept.
13. (default) If the wiki clone fails because the first page does not exist, the worker stops and tells the user to open https://github.com/Gidntsquia/squid-pet/wiki/_new and click Save page, then retries; it falls back to `docs/wiki/` only if the push is still impossible, and says why.
14. (default) `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` pass; both binaries rebuilt and installed to `~/.cargo/bin`.

## Constraints
- Rust, crossterm + ratatui + rand 0.9, as in the repo; engine split in AGENTS.md (`social.rs`/`link.rs` for visits, `cat.rs`/`cat_art.rs` for the cat). No new crates unless PNG rendering needs one outside the repo (keep it a script, not a dependency).
- Squid output must stay byte-identical (golden test); never touch the squid rng stream from cat code.
- Wiki edits are committed and pushed from inside `wiki/`; repo commits exclude `wiki/` and `plans/`.

## Acceptance criteria
- [ ] R1/R2: `terminal-pet --pet cat` with a squid visiting, press `p`: a `~o` mouse crosses to the squid; `grep -n '=\*!\*=' src` is empty; test asserts no `Msg::Ink` from a cat.
- [ ] R3: squid shows `!` and jerks/puffs when the mouse arrives; same when fed `Msg::Mouse` in a test.
- [ ] R4: squid `p` toward a cat guest → splat on the cat, "Pfft!", sneeze pose; ink tag still runs with a cat present.
- [ ] R5/R8: two squids: `p` still inks; `solo_seed_matches_old_build` and the 120×40 seed-42 capture unchanged.
- [ ] R6/R7/R9: drag across the host cat and across a guest cat in the squid tank: tail visibly sweeps, no jump; tail-jump test passes.
- [ ] R10: `docs/cat-toy-mouse.png` and `docs/cat-tail-drag.png` exist and show the described moments.
- [ ] R11: `curl -so /dev/null -w '%{http_code}'` returns 200 for each of Home, Squid, Cat, Visits, Controls, Development, Breed-Gallery on github.com/Gidntsquia/squid-pet/wiki/…; Breed-Gallery shows 12 cat + squid color images.
- [ ] R12/R13: README is 60–90 lines, links all seven pages, passes the skill's self-check; `docs/Development.md` gone; `/wiki/` in .gitignore.
- [ ] R14: `cargo test`, clippy `-D warnings`, `fmt --check` all clean.

## Amendments
- 2026-10-08 "Good, but the tail should be left on the side it was. So when I drag to the left to bring th tail to the left, the tail should stay on the left"
  - [ ] (user) After a drag ends, the cat's tail stays on the side the drag left it (dragged left → stays left after release) instead of easing back to a rest side; host cat and guest cat in the squid tank alike.
    Replaces: R6 "On release it eases back to its rest side over ~0.4 s"
  - [ ] The ~0.4 s sweep is accepted as smooth by the user; a test bounds the per-frame tip move at ~1/5 of a full swing.
    Replaces: R6/R9 "tail tip moves at most ~3 cells" per frame
- 2026-10-08 "Thge tail gets stuck behid the cat and never goes to the other side of it"
  - [ ] (user) After any drag, the tail settles fully on one side, never left behind the body. If the drag ends mid-sweep, the tail finishes the swing toward the side the pointer was on. Dragging the other way afterward always sweeps the tail across to that side. This holds for the host cat and for a guest cat. A test drags left, releases mid-sweep, and checks that the tail ends fully on the left; it then drags right and checks that the tail reaches the right.
- 2026-10-08 "Works, but the cat still glows when visiting-- cats don't glow"
  - [ ] (user) A cat visiting a squid tank is drawn with no glow (no bioluminescent halo or light effect around it); only squids glow.
