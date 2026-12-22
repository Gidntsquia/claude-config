# Eval — 2026-10-25 — a seated side-view capybara that reads as a capybara, not a blob (capybara round 5)
Verdict: replan
phone path

## Fix next
1. The sprite does not read as a capybara: the front of the snout is too blocky and not like a real capybara (plans/phone/01-vs-photo.png).
2. The user wants the capybara to move more; the "small edits of the seated sprite" poses are not what they want (plans/phone/03-poses-p1.png, -p2.png).
3. Two fur tones are there but "don't move the needle much" (plans/phone/02-seated.png).
4. `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet` differs at byte 25 (worker said same).

## Criteria
- [x] R1 size — PASS — `seated_sprite_size_matches_the_cat_and_fits` is in the green `cargo test` (124 passed).
- [x] R2 head proportions — PASS (by command) — covered by the worker's tests and in the green suite; the user's snout complaint is under the Ask.
- [x] R3 face cells / no `· ‿ n o -` — PASS — `body_is_all_block_glyphs_in_every_still_pose` green.
- [ ] R4 (user) outline — FAIL — plans/phone/01-vs-photo.png 780x1688; user: "No, it doesn’t. The front snout looks too blocky and not similar the real capybara".
- [x] R5 (user) fur — PASS — plans/phone/02-seated.png 780x1688; user: "Yes, but it doesn’t move the needle much for me". `git diff f885ea6 -- src/capybara.rs` touches no colour lines.
- [x] R6 idle motion — PASS (worker's 40-capture count; not re-run here).
- [ ] R7 (user) poses — FAIL — plans/phone/03-poses-p1.png 780x1688, plans/phone/03-poses-p2.png 780x710; user: "I don’t like these small change poses. I want the capybara to move more".
- [ ] R8-R10 — FAIL — `cargo test` 124 passed, clippy and fmt exit 0; only src/capybara.rs and src/capybara_art.rs changed; cmp: "differ: byte 25, line 1"; user verdict "capybara" not given (see R4). Cat seed-7 diff not re-run.
- [ ] Ask (reads as a capybara beside the photo) — FAIL — user: "No, it doesn’t. The front snout looks too blocky and not similar the real capybara".

Note: scripts/ansi2png.py could not run (no Pillow), so pose and seated pictures were made from `capture-pane -e` through an ANSI-to-HTML step and then phone-shot.sh (Playwright). Captures come from the installed `~/.cargo/bin/terminal-pet` at 96x22.

## User said
- "No, it doesn’t. The front snout looks too blocky and not similar the real capybara"
- "Yes, but it doesn’t move the needle much for me"
- "I don’t like these small change poses. I want the capybara to move more"
