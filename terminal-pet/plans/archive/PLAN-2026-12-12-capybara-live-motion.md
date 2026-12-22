# Spec: capybara live motion that reads as natural, an eye on every look, and the visit shown again on current builds

## Ask
"Replan based on plans/EVAL.md"; from that file, the user's words:
- "Capybara visiting doesn't look right"
- "Capybara animations feel unnatural and stilted even though the still frames look good"
- "Also, some of the breeds have no eyes on them for some reason"
- "Looks good, I want to see it live now" (the seated pose in a still)

Answers:
- Motion to fix: "Life while still, No sudden cuts, Walk: feet match the ground (Recommended), Shaped pose changes"
- Eyes: "Also the sleepy snowy look" (on top of tan, grey and dark)
- Proof: "Number checks, then I watch (Recommended)"
- Visit: "It looks visually weird; it's a totally different model from the normal capybara"; "OPtion 2; it looks totally wrong by eye. The proportions are different, color, everyhting."; "You're missing my point; it's literally a different model. I don't think we updated the visiting model when we updated the other animations"
- Visit, after research found the host panes ran a Dec 9 build: "No code, just restart them"
- Visit size, placement and guest motion: "None until I see it updated (Recommended)"
- Guests in the capybara's own pane: "Leave as it is"
- Plan order: "Yes, lead with the motion (Recommended)"

Open: none.

## What to build
"Replan based on plans/EVAL.md", "Capybara visiting doesn't look right", "Capybara animations feel unnatural and stilted even though the still frames look good", "Also, some of the breeds have no eyes on them for some reason": the capybara's animations are made to read as natural when they play live, every look gets a visible eye, and the visit is shown again once the host pets run the current build.

## Done when
1. The user watches the walk live and the feet stay where they are planted, the legs step several times a second, and it slows in, slows out and turns through a standing frame (R1-R3).
2. The user watches it lie, stand, sit, graze, stretch, change pose, roll and wade in: it breathes and flicks its ears while still, and no pose appears in one jump (R4-R8).
3. `cargo test` passes the motion number checks, and a timed frame sheet exists per animation (R9-R10).
4. Every capybara look, tan, grey, dark and snowy included, shows an open eye when awake (R11-R14).
5. With the dog, cat and squid panes restarted, the visiting capybara is today's model (R15).

## Facts
Research ran before round 1 (the folder has files and an EVAL) and twice more on the visit (typed answers raised a live fact); tier repo, 7 open questions.
- Why the motion reads as stilted, with every timer's file and line: `plans/research/capybara-live-motion.md`, "Ranked causes" and "Frames and timing per animation".
- Walk: 8 templates held about 0.7 s each while the body glides 4 cols/s; turn is an instant mirror: same file, "Walking and idle life".
- Pops with no in-between, and where `ease()` is lost: same file, "Pops with no in-between", "Easing".
- The dog's uneven `ROLL_TIMES` (`src/dog.rs:365-367`) and the mechanical checks: same file, "Easing", "Checking motion".
- `scripts/capy_gif.sh` timing is false (about 0.5 s per capture); ffmpeg and Pillow are installed: same file, "Checking motion".
- `CAPY_IDLE=<name>` replays an idle; `--solo --seed N`: `plans/research/repo-walk-roll.md` line 18.
- Tan and grey lose the eye because the cut skips ▓ cells (`src/capybara_art.rs:1677`); the eye test builds brown only: `plans/research/eyeless-looks.md`, "Cause", "Why the tests miss it".
- The visitor looked like "a different model" because the dog, cat and squid panes (pids 3513, 4596, 5985) run a 2026-12-09 4:30 PM ET build and the host draws its guests: `plans/research/capybara-visit.md`, "stale host panes".
- `--breed maine-coon` and `--breed scottish-fold` never match: `plans/research/eyeless-looks.md`, "The `--breed` hyphen bug".
- About 244 leftover socket files `/tmp/tmux-1000/eye*` and `eyr*` from research captures; the researcher's removal was blocked and nothing here removed them.

## Requirements
Parts from: "Capybara animations feel unnatural and stilted even though the still frames look good" and "Also, some of the breeds have no eyes on them for some reason"; the visit follows as settled by "No code, just restart them".

A. Walk: serves done-check 1
1. (user, "Walk: feet match the ground") The walk has 16 templates per stride (default; splice), and the body's x advances only with the leg frame, by `stride_cols`/16, so a planted foot stays on its column.
2. (default) Walk speed gives at least 3 leg-frame changes per second at 96x22; starting and stopping ramp that rate through `ease()` over 0.3 s.
3. (default) A turn-around shows the standing template for 0.2 s before the mirrored walk starts.

B. Still poses and pose changes: serves done-check 2
4. (user, "Life while still") The seated breathing (`lift`, 1 px for 0.8 s of every 3.2 s) also runs standing, grazing, lying and soaking; an ear flick comes every 3-7 s in every awake pose, from the capybara's own rng.
5. (user, "Shaped pose changes") Sit up, get up and lie down use 5 in-betweens (default; 2 more from `blend`) over 0.8 s with `ease()` on the silhouette's k.
6. (default) The roll's seven poses last 0.45, 0.3, 0.25, 0.7, 0.3, 0.3, 0.45 s (after the dog's `ROLL_TIMES`), and each jump between its templates gets one in-between.
7. (user, "No sudden cuts") The grazing head going down and up, the stretch, and wading in's swap to the soak template each pass through 2 in-between templates keyed on the eased value.
8. (default) Existing templates keep their shapes: in-betweens come from `blend` of existing poses, `capy_parts.py measure` passes, and no pose parameter the round-13 judges passed is changed.

C. Number checks: serves done-check 3
9. (user, "Number checks, then I watch") `cargo test` checks at 96x22 and 60x20: planted-foot drift 0 columns; at least 3 walk frame changes per second; no awake pose unchanged for over 1.5 s; silhouette edge moving at most 4 columns between drawn frames.
10. (default) `scripts/capy_record.py` (one process, one tmux control client) records each animation with real timing and writes `plans/stills/capy-motion-<animation>.png`, frames every 62 ms with timestamps.

D. Eyes: serves done-check 4
11. (user) The eye cut works on any fur character, treating an unknown one as a full cell, so tan and grey show the eye; a speck never replaces an eye cell.
12. (user, "Tan, grey and dark") The dark look gets one light glint pixel beside the eye, as the big capybara has.
13. (user, "Also the sleepy snowy look") Snowy's eye is open when awake and shut only where the other looks shut theirs (assumed: nothing else about snowy changes).
14. (default) A test finds an open eye (`eye_holes`) for all 12 `VARIANTS` at 60x20, 86x22, 96x22 and 120x40, seated, standing, walking and lying awake.

E. Visit: serves done-check 5
15. (user, "No code, just restart them") Nothing is built for the visit. After `cargo install --path .` the worker lists in `plans/WORKER_NOTES.md` every running pet pane older than the install, by pid, as needing a restart, and stops none of them.

also, built after the above: `--breed maine-coon` and `--breed scottish-fold` match (default); the chin scratch gets a template so it shows (default); `AGENTS.md` and the wiki describe the new timing; `plans/EVAL_NOTES.md` line 5's `squid-pet` is corrected to `terminal-pet`.

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python with `-I` from `plans/r8/venv`. Changes only in `src/capybara*.rs`, `src/pet.rs` (`parse_breed`), `scripts/`, capybara tests, `plans/`, `AGENTS.md`, wiki. Squid, cat and dog output byte-identical; never touch the squid rng stream. No judge loop and no `claude -p` launches. No visit size, placement or guest-motion change; guests in the capybara's pane stay as they are. The worker stops only processes it started. `scripts/check.sh` clean. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1-R3: `CAPY_IDLE=walk` live at 96x22 on the desktop, started for the user; the walk sheet shows a planted foot on one column across its frames and a standing frame at each turn.
- [ ] Done 2 / R4-R8: each of lie, nap, graze, stretch, soak, roll (`space`), sit up and get up started on demand for the user; sheets show the in-betweens; `measure` prints no failure.
- [ ] Done 3 / R9-R10: `scripts/check.sh` rc 0 with the four motion tests named in its output; one `capy-motion-*.png` per animation, newer than the last `src` commit.
- [ ] Done 4 / R11-R14: the all-looks eye test passes; captures of tan, grey, dark and snowy at 96x22 show the eye.
- [ ] Done 5 / R15: `plans/WORKER_NOTES.md` lists the stale panes; after the user restarts them, a capybara visit to the cat and the dog is shown live and the guest matches `plans/stills/capy-r13-seated-strip.png`.
- [ ] R8 and constraints: squid golden test passes; `git diff --stat` touches no cat, dog or squid art file.

## Amendments
- 2026-12-12 "Feet and animations are better. But, the transition from sitting to walking looks weird—it feels like part of the capybara is phasing through itself. Investigate." (the sit-up sheet answer: "See previous")
  - [ ] Going from sitting to standing and walking, and sitting up from lying, no part of the capybara (head, legs, rump, belly) passes through or overlaps another part in any in-between; the worker notes what caused it. (user)
