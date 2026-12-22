# Check speed: the capybara shape check and the full test suite

Answers: why `capy_parts.py measure` and `scripts/check.sh` / `cargo test` are slow, measured times, slowest tests, where the time goes, ways to make them fast, what removing them loses, how to install, push and show the capybara live.

Researched 2026-12-14 12:48-12:55 PM ET at commit 90782e6, 4 cores, other sessions loading the machine (load 1.8-5.7).

## Measured times

- `capy_parts.py measure`: 255 s under cProfile (12:48:29-12:52:44 PM ET), about 4.6 min in the eval's run (script saved 12:17:39, log 12:22:15 PM ET). Not "more than 15 minutes".
- `cargo test` warm: 38.3 s (150 passed, 1 ignored); 62.63 s in the eval's run (`plans/ev-r14-check.log`). AGENTS.md's "about 20 s" is out of date.
- `cargo clippy --all-targets -- -D warnings`: 0.25 s cached, 1.5-1.8 s after a source edit, 31 s in a fresh target dir.
- `cargo fmt --check`: 0.6 s.
- Rebuild after one edited template line in `src/capybara_frames.rs`: `cargo test --no-run` 2.9 s; crate-only rebuild 20.8 s; fully cold target dir 63 s (tests), 68 s (`cargo build --release`, LTO).
- `capy_parts.py splice`: not run (it rewrites a tracked file); AGENTS.md says about 7 min for 83 templates; by the profile's rates the 83 renders alone are 2.5-3 min plus 55 s of `changes()`.

## The eval's checks had finished

`plans/ev-r14-checks.out` (12:23:24 PM ET, ends `DONE`) is from 90782e6: `measure rc 0`, 29 `throat ok`, 0 FAIL, `posture failures 0`, `check rc 0`, 150 passed. `plans/EVAL.md` (12:44:39 PM ET) lists both as still running; that was out of date by 21 minutes.

## Where measure's time goes

Profile: `/tmp/claude-1000/s/028422601759/scratchpad/prof.out` (scratch, may be gone).

- `barrel_points` (`scripts/capy_parts.py:991`): 200 calls, 190 s cumulative of 255 s (75%). Each call builds 1,288,410 points (1,005 stations x theta), 1.09 s; `np.angle(np.exp(1j*T))` at :1022 is 12.7 s of that.
- `Canvas.splat` (:835): 806 calls, 52 s.
- Nothing is memoised: `seated()` (:2098) built 39 times (38.8 s), `lie()` (:1640) 38 times (35.8 s), `resolve` (:1096) 392 calls (73.9 s), each recomputing the whole barrel for `v.max()`.
- `changes()` (:2415): 55.5 s (42 `blend`s, each rebuilding both end poses).
- `posture()` (:2984): 146.5 s; `rump()` (:3007) renders 18 frames to find their last column (46 s), `mid()` 4 more (8.8 s).
- `part_sizes` (:2922): 24 frames, 97.5 s, splatting the barrel a second time per frame.
- `phasing` (:3077) 20 s, `roll_strip` 10.7 s. `tidy`, `planted`, `throat_fill`, `capsule`: under 3 s each.
- No cache, pickle, parameter hash or multiprocessing; imports are math, os, re, sys, numpy, PIL. `measure` does not read what `splice`/`emit` (:2740) rendered.
- About 69 distinct poses are rendered 200 times.

## What measure checks

Lines in `plans/ev-r14-measure.log`: 23 part-size lines (16 walk, 7 roll: head, barrel, leg bones against standing, colour bands), 1 `largest difference`, 75 `posture ok` (1 seated spine, 42 in-between spine lengths, 32 hip steps), 12 `phase ok`, 29 `throat ok`, `posture failures 0`.

The exit code covers only the size check: `main()` does `sys.exit(0 if measure() <= 1.0 else 1)` and drops `posture()`'s failure count, so a posture, phase or throat FAIL still exits 0 and has to be grepped (`plans/ev-r14-checks.sh`, `scripts/capy_panel.py:907`).

No cargo test checks walk/roll part sizes or bone lengths, the colour-band set, in-between spine length, the knee/hock phase or the throat fill. Partial overlap: `sit_stand_and_lie_keep_the_size_rule_at_every_size` (`src/capybara.rs:2889`), `standing_body_has_real_proportions_and_room_to_walk` (:2929), `pose_changes_have_no_pop` (:2984), `motion_silhouette_edge_moves_at_most_four_columns_a_frame`, `motion_walk_planted_foot_drifts_zero_columns`.

Callers: `scripts/capy_panel.py:907-908` (`--cand`), `scripts/capy_r13_report.py:115`, eval scripts in `plans/`. No cargo test, `check.sh` or CI calls it.

## Ways to make measure fast

1. Memoise inside the process (`seated()`/`lie()`/`stand()` once, `barrel_points` once per resolved pose, `resolve` using only the barrel's lowest point, `rump()`/`mid()` reading renders already made): identical output, about 120-140 s.
2. Plus a separable numpy `barrel_points` (per-station and per-angle terms once, broadcast; `np.angle(np.exp(1j*T))` is `abs(wrapped T)`): about 50-70 s.
3. A 4-process pool over the size frames and posture renders: about 20-30 s idle, less under load.
4. `splice` saves each template's pixels in a gitignored `.npz` stamped with the hash of `capy_parts.py`; `measure` reuses them on a hash match: a few seconds after a splice.
5. Fold measure into splice: no extra run, splice stays minutes long.
6. A coarser barrel grid for measure only: readings could drift from the spliced frames.
7. `--quick` for touched templates: no map from a parameter to its templates exists.
8. Dropping line kinds cargo covers: saves about nothing.

Researcher's pick: 1 + 2, then 4: every check kept, identical output, about a minute cold and seconds after a splice, no new dependency. Also make posture, phase and throat failures set the exit code.

Removing measure loses the only checks for walk/roll sizes and bone lengths, colour bands, in-between spine length, hip evenness, legs passing through the body (`phase`, the owner's 2026-12-12 complaint) and the block under the jaw (`throat`, 2026-12-13).

## Slowest cargo tests

One thread, 92.7 s in all; `app::capybara` 55.4 s, `app::dog` 37.0 s, everything else under 0.1 s. 130 of 150 tests take under 0.5 s each, 2.2 s together.

| s | test |
|---|---|
| 14.6 | capybara `the_walk_stays_in_the_pane_and_out_of_the_pool_120x40` |
| 10.8 | `motion_silhouette_edge_moves_at_most_four_columns_a_frame` |
| 10.7 | `motion_no_awake_pose_is_still_over_a_second_and_a_half` |
| 6.2 | dog `fetch_with_a_cat_guest_stays_in_the_yard_200x50` |
| 6.1 | dog `fetch_with_a_squid_guest…_200x50` |
| 5.8 | dog `standing_dog_may_pass_in_front_of_the_doghouse…_200x50` |
| 4.5 | capybara walk `_86x22` |
| 4.3 | capybara walk `_96x22` |
| 3.8 | dog standing_dog `_120x40` |
| 3.6 | dog fetch cat `_120x40` |
| 3.5 | dog fetch squid `_120x40` |
| 3.1 | dog `nap_lids_keep_fur_between_them_and_the_nose` |
| 3.0 | capybara walk `_60x20` |
| 2.5 | dog standing_dog `_90x30` |
| 2.2 | capybara `every_look_shows_an_open_eye_at_every_size_in_every_awake_pose` |
| 1.7 | `every_rig_frame_body_cell_is_a_sextant_or_block` |
| 1.6 | `a_visitor_sits_beside_the_dog` |
| 0.9 | `motion_walk_planted_foot…` |
| 0.9 | `motion_walk_changes_frame…` |

19 tests take over 0.8 s. The 1 ignored test is `dog::tests::dump_poses` (`src/dog.rs:3018`), a dump tool. No test sleeps on real time; the slow ones are simulation loops that redraw the canvas each tick: walk test (`src/capybara.rs:3140-3180`, 3 walks x 240 ticks, one test per size in `SIZES` :2444), motion tests (:2793-2878, 95 simulated seconds at `TICK` 0.062 at each of 2 `MOTION_SIZES` :2540), dog fetch (12 throws x 144 ticks), dog doghouse (8 seeds x 1,120 ticks, called from `src/dog.rs:1720-1730`). `[profile.test]` is opt-level 2, debug 0 (`Cargo.toml:24-28`). cargo-nextest is not installed. No CI runs tests (`.github/workflows/release.yml` only builds on a `v*` tag).

## Ways to make the suite fast

1. Quick tier: `#[ignore]` on the 19 tests over 0.8 s, `check.sh --full` runs `-- --include-ignored`: default about 6 s (3 s build, 1-2 s tests, 1.5 s clippy, 0.6 s fmt).
2. Shrink loops (walk test 1 walk and 2 sizes, motion tests 96x22 only, fetch 3 throws, doghouse 2 seeds): about 4x less, roughly 10-12 s for the full run.
3. nextest: not installed; cannot beat the 14.6 s longest test.
4. Clippy beside the tests: saves about 1.5 s.
5. Another opt-level: untested; below 2 is slower.

Researcher's pick: 1 + 2: quick run about 6 s, `--full` about 12 s, every fault still covered by some run.

What each slow test alone catches: walk-in-pane: the walking capybara cut off at the pane edge or in the pool, per size; `motion_no_awake_pose…`: a pose frozen over 1.5 s; `motion_silhouette_edge…`: an outline jump over 4 columns (overlaps `pose_changes_have_no_pop`, 0.26 s, for sit/stand/lie only); dog fetch: the running dog leaves the yard with a guest; doghouse: the standing dog leaves the pane across seeds; `nap_lids…`: lids touching the nose; `every_look…`: a missing open eye; `every_rig_frame…`: a non-block glyph. The 200x50 and 120x40 copies repeat smaller sizes unless layout depends on size.

## Practices from earlier research

From `/home/jaxon/files/claude-config/plans/research/test-speed.md`, `test-speed-10s.md` and `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/yardstick-quick.md`:

- Record a time limit for a change's test run (the 10-s study worked to under 10 s); with no recorded limit, tests pile up.
- Split a fast commit run from a slower full run before a release; a bug the slow run catches gets its own fast test.
- Write down what the quick run can miss (here: edge and size faults at 120x40 and 200x50, freezes and jumps outside 96x22, dog behaviour with other seeds).
- Plan done-checks name the quick tier, because full runs on every change came from done-checks.
- Profile before choosing; a whole-file hash cache pays only when the same file is re-checked (true for splice-then-measure).

## Shipping and the live showing

- Remote `origin` https://github.com/Gidntsquia/terminal-pet.git; `main` is 154 commits ahead of `origin/main` (7e74589), 0 behind; tree clean. The wiki clone is clean with nothing to push.
- Installed `~/.cargo/bin/terminal-pet` is dated 2026-12-12 10:34:55 PM ET, older than 90782e6 (2026-12-13 11:18:00 PM ET). README line 26: `cargo install --path .`; here `env -u CARGO_HOME -u CARGO_NET_OFFLINE cargo install --path .`.
- `scripts/capy_demo.sh <walk|lie|nap|graze|stretch|soak|roll|situp|getup> [breed]` runs the release binary in the current terminal, best at 96x22; `situp` lies down and sits up after about 8 s, `getup` gets up at once, `lie` shows the lie-down; it builds only when the binary is missing.
- A window for the owner: `~/.claude/local-tools/term-open.sh <Title> <dir> <command...>` (hidden Windows Terminal window on a 200x50 tmux session), then `~/.claude/local-tools/win.sh show "<Title>" X Y W H`.
- Push credentials were not tried: `git ls-remote origin` answered without any (a public read).
- At 12:48 PM ET a `terminal-pet --pet capybara --solo` was already running in attached tmux session `capybara-13819` (started 12:46 PM ET), plus two older pets from 2026-12-13.

## Capybara tests (second pass, 1:02-1:03 PM ET)

41 of the 151 listed tests are `app::capybara::tests::*`, all in the one `#[cfg(test)] mod tests` at `src/capybara.rs:1402-3532` (to the end of the file). `src/capybara_art.rs` has no test module.

Three are dump tools that return at once when their env var is unset: `dump_rig` (:3245, `RIG`, `SIZE`), `dump_panel` (:3272, `CAPY_PANEL=dir`, helper `panel_rows` :3395), `dump_frames` (:3425, `DUMP=dir`). Only `dump_panel` has a caller: `scripts/capy_panel.py:203-209` runs `cargo test --lib dump_panel -- --quiet`; `plans/situp_block_sheet.py:5` reads its folders.

The 38 checks: a_guest_gets_the_host_up_and_out_of_the_pool, a_key_wakes_the_nap, bird_lands_hops_and_flies_off, body_is_all_block_glyphs_in_every_still_pose, c_cycles_through_all_twelve_with_a_message, calm_pool_with_ripples_yuzu_steam_and_stones, click_boops_and_scroll_puffs, drag_is_a_scratch_and_never_rolls, every_look_shows_an_open_eye_at_every_size_in_every_awake_pose, every_rig_frame_body_cell_is_a_sextant_or_block, flop_naps_and_a_drag_wakes_it, idles_graze_soak_flop_bird_within_three_minutes, melon_and_chin_scratch_keep_the_current_rest_silhouette, melon_arcs_in_and_is_chewed, mirrored_sprite_keeps_eye_ear_and_nostril_on_the_head, motion_no_awake_pose_is_still_over_a_second_and_a_half, motion_silhouette_edge_moves_at_most_four_columns_a_frame, motion_walk_changes_frame_three_times_a_second, motion_walk_planted_foot_drifts_zero_columns, p_lifts_the_chin_closes_eyes_with_hearts, pose_changes_have_no_pop, reactions_to_visitors, roll_flipbook_has_every_pose, seated_head_is_boxy_with_the_nose_in_front_and_dark_features, seated_sprite_size_matches_the_cat_and_fits, sit_stand_and_lie_keep_the_size_rule_at_every_size, soak_keeps_the_head_above_water_and_drips_after, soak_walks_into_the_pool_sinks_and_climbs_out, space_waddles_to_the_mud_rolls_and_comes_back_muddy, standing_body_has_real_proportions_and_room_to_walk, the_eye_is_a_small_dot_and_a_big_capybara_has_no_lone_tone_specks, the_walk_stays_in_the_pane_and_out_of_the_pool_{120x40,60x20,86x22,96x22}, twelve_variants_in_order_and_parse, variants_differ_in_ascii_glyphs, walk_has_sixteen_distinct_frames_a_bob_and_no_flicker.

`SIZES`, `MOTION_SIZES`, `TICK` and `panel_rows` sit inside that module. `#[cfg(test)]` items in non-test code used only from it: `step_k` (`src/capybara_art.rs:682-683`), `hush` (:2545-2546), `head_marks` (:2551-2552).

Two tests elsewhere mention the capybara among other pets: `link::tests::msgs_round_trip` (`src/link.rs:232`, `Msg::ArriveCapybara`, `Msg::Splash`) and `app::tests::card_lists_six_rows_with_the_pet_word_and_fits_small` (`src/app.rs:1589`, a `Kind::Capybara` row at :1594).

## Slow dog tests

Of the 19 tests over 0.8 s, 10 are capybara and 9 are `app::dog::tests` (`src/dog.rs:1613-3279`), one fn per size calling a shared helper:

- `standing_dog_may_pass_in_front_of_the_doghouse_but_stays_in_the_pane_{120x40 :1719, 200x50 :1724, 90x30 :1729}`, helper of the same name `(w, h)` at :1733.
- `fetch_with_a_{squid,cat}_guest_stays_in_the_yard_{120x40,200x50}` (:2455, :2460, :2465, :2470), helper `fetch_with_a_guest_stays_in_the_yard(w, h, arrive)` at :2474.
- `nap_lids_keep_fur_between_them_and_the_nose` (:3204), `a_visitor_sits_beside_the_dog` (:2415).

A helper whose every caller is deleted goes too, or clippy `-D warnings` fails. Other dog tools (`dump_poses` :3018 `#[ignore]`, `snap_*`) are quick.

Without the 41 capybara tests and these 9: 100 passed, 1 ignored, 1.13 s wall (`cargo test -- --skip capybara --skip fetch_with_a_ --skip standing_dog_may_pass --skip nap_lids_keep_fur --skip a_visitor_sits_beside_the_dog`, 1:03 PM ET).

## Measure-only code

In `scripts/capy_parts.py`, used only by `measure`: `throat_fill` (1185-1198), `roll_strip` (2530-2545), `part_sizes` (2922-2950), `measure` (2951-2983), `SPINE_TOL`, `HIP_STEP`, `posture` (2984-3076), `phasing` (3077-3127), and the CLI branch at 3129-3130. `splice`, `preview` and `emit` call none of them. The top-level `side` (:1954) is a different function and stays.

`scripts/capy_panel.py`: `def posture` :906-910 runs measure; called in `baseline()` :966 and `cand()` :1000-1003 (exits with "measure: a part is more than a cell off the standing one"); docstring :41. `scripts/capy_r13_report.py`: :114-120, section "## 5. Posture failures still open", and the count in the final print; docstring :3.
