# Spec: dog yard scaled to the chibi dog, plus a session stats card (age, feeds, pets, boops, ruffle/drag seconds) for every pet

## Ask
"I want two things:
1. The dog's environment is bit small for the size we have now for the dog. Make it more appropriately sized to the current dog
2. I want all pets to have an "age" somewhere so that I know how long I've been running them. I also want them to track how many times I've fed, pet, booped, ruffled (time in seconds), and rubbed (time in seconds, this isn't the right word descriptor for this -- find a better one) in a sub menu somewhere"

Answers:
- Yard parts to grow: "Doghouse, Tree, Fence, Flowers/bush, sun, clouds"
- House size: "Door fits the dog" (door at least as tall as the seated dog's head+body, wide enough for the body; the nap walk ends with the dog visibly inside the door)
- Age: "This session only" (nothing saved to disk; age resets to 0 every launch and counts start at 0)
- Stats menu: "Option 1 [key `i` opens an overlay card; age also in the footer], but 'stroked' is also not the right word"
- Drag word: "Per pet: Scratched / Cuddled" (cat Scratched, dog Scritched, squid Cuddled, via the Pet trait)
- Timing rule: "Seconds the pet is reacting" (counts while the ruffle/drag effect is active on screen)
- Format: "Compact units" (`2h 14m 05s`, days past 24h `1d 02h`; footer `age 2h 14m`; card updates live every second)
- Verify: "Live at 120x40", "Smaller terminals too" (80x24, 60x20), "Squid golden hash + tests" (+ wiki Dog.md re-shot), "Visit still works"

## What to build
Two changes to the existing Rust terminal-pet. (1) The dog's backyard props (doghouse, tree, fence, bush/flowers, sun, clouds) are rescaled from the seated dog's dimensions (`seat_dims`) instead of fixed small fractions of the pane, so the doghouse door fits the seated dog and the nap walk ends with the dog visibly inside; the dog's own drawing and all its animations are untouched. (2) Every pet (squid, cat, dog) keeps in-memory session stats: age since launch, counts of feeds, pets, boops, and seconds of ruffle and drag reaction; `i` toggles a bordered overlay card listing them with per-pet wording for the drag gesture, and the footer shows the age at all times. Nothing is written to disk.

## Facts
- Captured at 120x40 (`--pet dog --solo --ascii`, 2026-10-14): seated dog ≈24 rows × 30 cols; doghouse 10 rows (wall 6 + roof 4) × 24 cols at the left; tree ≈18 rows; fence 4 rows; bush 6 rows; sun 3 rows. `src/dog_art.rs`: `ground`, `seat_dims`, `house` (hw = 20% of width clamped 9..36, wall = 0.3×seat height clamped 4..10), `house_covers`, `door_x`, `draw_yard`.
- Interactions in `src/app.rs`: `Key::{Feed,Pet,Play}` via `press`; mouse `Ptr::Click` = boop (msg "Boop!"/`boop_msg`), drag = `touch.stroke` (set to 1.0, eases down), scroll = `touch.ruffle` seconds (+`RUFFLE_NOTCH`, cap 3 notches) with `ruffle_lvl` eased 0..1. No persistence layer exists; `lib.rs` has the key loop (`q`/Esc quit) and the footer hint line; `help()` lists keys. Help today calls the drag "stroke / scratch".
- Old plan → `plans/archive/PLAN-2026-10-14-one-chibi-dog-every-frame.md`; eval (verdict ship, nothing unmet) → `plans/archive/EVAL-2026-10-14-one-chibi-dog-every-frame-round9.md`.

## Requirements
Yard (dog only)
1. (user) Doghouse: door opening height ≥ seated dog height minus the ears' rows (head+body) and door width ≥ seated body width; walls+roof scale from `seat_dims`, so at 120x40 the house is ≈ the dog's height or taller. The house stays at the left edge; it never overlaps the dog's idle seat position at any size 60x20 and up.
2. (user) Nap walk: the dog walks to the door and ends visibly inside the opening (body framed by the door, not hidden behind the wall); `house_covers`/draw order updated so what is behind the wall is hidden and what is in the door shows.
3. (user) Tree: crown top above the seated dog's head; crown height ≈1.5× seated height, trunk thick in proportion (≥3 cols at 120x40); it never overlaps the dog or the house.
4. (user) Fence: picket height ≈ half the seated dog's height (≈12 rows at 120x40), still behind the dog and props; dirt strip/ground line unchanged in position.
5. (user) Bush/flowers ≈1.5–2× today's rows and cols; sun ≈2× (≥5 rows at 120x40); clouds about twice as wide. None of these hide the dog, ball, biscuit or the guest.
6. (default) Every prop shrinks with the pane: at 80x24 and 60x20 all props fit, keep the same relative proportions to the seated dog, and nothing clips the footer or the dog.
7. (default) Dog drawing, poses, timers, breed art, fetch/chase/bark paths and the guest spot (≈0.8 of dog, beside the dog) are unchanged except that fetch/guest positions avoid the bigger house. Cat room and squid tank unchanged.
Stats (all pets)
8. (user) Session-only counters start at 0 on launch and are never written to disk: Age (seconds since launch), Fed, Petted, Booped (counts), Ruffled and drag seconds.
9. (user) Fed/Petted count every accepted key press (`f`/`p`, including stacked presses); Booped counts every click boop that triggers the boop reaction (capped rapid boops that are ignored do not count). Visits/guest actions on another pet do not count toward your pet.
10. (user) Ruffled seconds accumulate while `ruffle_lvl > 0` (the pet is visibly reacting); drag seconds accumulate while the drag reaction (`stroke > 0`) is active; both at frame dt, shown rounded to whole seconds as `42s`, `3m 12s` past 60s.
11. (user) Drag label per pet via the `Pet` trait (squid stays off the trait, hard-coded): cat "Scratched", dog "Scritched", squid "Cuddled". The help text and footer use the same word for the drag gesture per pet ("drag = scratch / scritch / cuddle").
12. (user) `i` toggles an overlay card centered over the scene (bordered, scene still animating behind it): title line with pet kind and color/breed, then Age, Fed, Petted, Booped, Ruffled, <drag word>; values update every second while open. `i` or Esc closes it; Esc while the card is open closes the card and does not quit; `q` still quits. Other keys/mouse still work with the card open.
13. (user) Footer hint line gains `[i] info` and shows `age 2h 14m` (no seconds; `1d 02h` past 24h) right-aligned, for every pet. The card shows age with seconds: `2h 14m 05s`, `1d 02h 14m 05s`.
14. (default) Card fits at 60x20 (≤ 9 rows × 30 cols, truncating the title if needed) and renders in `--ascii` (plain `+-|` border) and `NO_COLOR=1`.
15. (carried) Squid rendering byte-identical: golden hash 5248091251924366442 still passes (stats and the card must not touch the squid rng stream; the card is drawn only when open). `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean.
16. (carried) Visits: a cat or squid guest in the resized yard sits beside the dog, not inside or on the house; the dog visiting others unchanged.
17. (default) Wiki: `Dog.md` yard screenshot re-shot; a new "Info card" section (any pet) with a screenshot; `Adding-a-pet.md` checklist gains the drag-word trait method; README key list adds `i`. Wiki committed and pushed on `master`. `plans/WORKER_NOTES.md` "Show first" lists the live key sequence.

## Constraints
Rust, crossterm + ratatui + rand 0.9 as in the repo; engine code never matches `Kind::Cat`/`Kind::Dog` (use the `Pet` trait); squid stays off the trait and byte-identical. No new dependencies, no files written at runtime. Rust via `. ~/.cargo/env`.

## Acceptance criteria
- [ ] R1–R5: `tmux -L x new-session -d -x 120 -y 40 ./target/release/terminal-pet --pet dog --solo`; capture shows door taller than the dog's head+body, tree crown above the head, fence ≈12 rows, larger bush/sun/clouds; wait for the nap: dog visible inside the door.
- [ ] R6: same at 80x24 and 60x20: no prop overlaps the dog or footer; proportions hold.
- [ ] R7: `git diff HEAD -- src/cat.rs src/cat_art.rs src/art.rs src/dog.rs` shows no pose/timer changes; `f`, space, `p`, `c`×11 still run.
- [ ] R8, R12, R13: launch any pet, footer shows `[i] info` and `age 0m 00s` climbing; press `i`: card with six rows; counts rise after `f`, `p`, click, scroll, drag; Esc closes the card without quitting; relaunch shows zeros.
- [ ] R9: ten rapid clicks → Booped equals the number of "Boop!" reactions, not 10; stacked `f`×3 → Fed 3.
- [ ] R10: one scroll notch → Ruffled ≈1s; a 3 s drag → drag seconds ≈3–4.
- [ ] R11: card label reads Scratched (cat), Scritched (dog), Cuddled (squid); `--help` uses the same words.
- [ ] R14: card at 60x20 and with `--ascii`/`NO_COLOR=1` is intact and inside the pane.
- [ ] R15: `cargo test` (golden hash passes), clippy, fmt clean.
- [ ] R16: two terminals (short `XDG_RUNTIME_DIR`), cat visits dog: guest beside the dog, clear of the house.
- [ ] R17: wiki origin/master updated; README lists `i`.
