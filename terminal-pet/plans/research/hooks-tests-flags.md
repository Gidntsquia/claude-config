# terminal-pet env variables, dog tests by kind and flag parsing (2026-12-15)
Answers: which environment variables terminal-pet reads and which are debug hooks, which dog tests assert drawings versus behaviour, what each command-line flag does on a bad value, what --seed does today.

Researched 2026-12-15 1:56-1:57 AM ET at HEAD a6f9ed0; no file changed.

## Environment variables in non-test code
- `CAPY_IDLE` (src/capybara.rs:439): forces the named idle animation a second after the capybara sits. Set by `scripts/capy_record.py:101` and `scripts/capy_demo.sh:18` (both kept scripts), also by the uncalled `capy_judge.sh:21` and `capy_gif.sh:7`; documented for users in `wiki/Capybara.md:35,38` ("To watch one now, start it with CAPY_IDLE…").
- `TERM_PET_BLOCKS` (src/capybara_art.rs:590-596): `half` draws half blocks, anything else sextants. No script or test sets it; documented for users in `wiki/Capybara.md:13` (fonts without sextants).
- `SQUID_MOUSE_LOG` (src/lib.rs:282): appends each mouse event to that file. Named by no script, doc or test: the one pure debug hook.
- User features that stay: `NO_COLOR` (lib.rs:140), `COLORTERM` (lib.rs:142), `XDG_RUNTIME_DIR` (link.rs:109), `USER`/`LOGNAME` (link.rs:115-116).

## Environment variables only test code reads
- src/capybara.rs: `RIG`, `SIZE` (`dump_rig`, :1574); `CAPY_PANEL` (`dump_panel`, :1601; set by `scripts/capy_panel.py:201`); `DUMP` (`dump_frames`, :1754).
- src/dog.rs: `SNAP_DIR` (`snap_poses` :1943, `snap_roll` :2006 with `SNAP_BREED`, `SNAP_SIZE`, `snap_guest` :2341, `snap_social` :2366); `DUMP`, `BREED` (`dump_poses` :2813). No script or doc names any of the dog's.

## Dog tests (src/dog.rs module, lines 1613-2995)
Kind (a), dump or snapshot tools, 5 tests, 315 lines: `snap_poses` 1942-2000, `snap_roll` 2005-2098, `snap_guest` 2340-2360, `snap_social` 2365-2404, `dump_poses` 2812-2912 (the only `#[ignore]`).

Kind (b), asserts on the drawing, 10 tests, 615 lines:
- `seated_dog_is_at_least_the_cat_and_level_with_it` 1781-1826
- `yard_props_scale_with_the_seated_dog_and_never_touch_it` 1841-1887
- `yard_sun_is_four_rows_and_props_stay_off_the_footer` 1890-1915
- `asleep_the_dog_is_as_tall_as_when_seated` 1918-1938
- `a_scritch_leans_the_dog_toward_the_hand` 2147-2203
- `standing_matches_seated_size` 2237-2269
- `seated_dog_is_level_with_the_cat` 2314-2336
- `walk_eye_keeps_its_shine_and_the_head_turns_gradually` 2492-2547
- `every_frame_is_the_seated_dog` 2550-2806 (257 lines)
- `seated_eyes_are_the_same_size` 2946-2994

Kind (c), behaviour, 15 tests, 271 lines: `eleven_breeds_in_order_and_parse`, `c_cycles_through_all_eleven_with_a_message`, `corgi_has_short_legs`, `keys_produce_their_sequences_and_layer`, `biscuit_is_caught_or_picked_off_the_grass`, `nap_sleeps_in_place_at_full_size` (mixed: also checks the drawn extent), `nap_keeps_its_size_and_feeding_wakes_the_dog_before_it_eats`, `drag_is_a_scritch_never_a_roll`, `roll_never_runs_on_into_a_walk`, `a_cat_visiting_at_split_size_shrinks_nobody`, `dog_space_with_neighbor_sends_bark_not_ink`, `cat_arches_at_bark`, `squid_jets_off_at_bark_and_returns`, `dog_chases_mouse_and_shakes_off_ink`, `dog_guest_arrives_by_wire`.

Helpers: `dog` (1618-1623) used by all kinds. Only kind (b) uses `seated_dog` (1828-1836), `eye_cells` (2915-2943), `YARD_SIZES` (1838). `dog_cells` (1757-1769) and `extent` (1772-1778) are used by kind (b) and by `nap_sleeps_in_place_at_full_size`. Only kind (a) uses `squid_guest` (2278-2280). `hello` and `guest_of` are used by kinds (a) and (c). No script, AGENTS.md or wiki page names any dog test.

## Other test modules
- src/cat.rs: mostly behaviour; four kind (b): `ascii_has_no_wide_glyphs_and_markings_survive`, `every_breed_fits_without_clipping`, `breeds_draw_differently`, `tail_sweeps_without_jumping_during_a_drag`.
- src/app.rs: 19 behaviour tests; one kind (b): `card_lists_six_rows_with_the_pet_word_and_fits_small`.
- src/art.rs: kind (b) `fills_about_80_percent_and_centered`, `blue_ringed_has_about_60_rings_and_flashes`, `too_small_message`, `ascii_mode_has_no_unicode`, `mantle_scroll_wobbles_mantle`, and the squid golden test `solo_seed_matches_old_build` (must stay).
- src/social.rs: 20 behaviour tests, no drawing.

## Flags (src/lib.rs `cli()`, lines 51-138; help at 390-398)
- `fail` (53-56) prints `terminal-pet: <msg>` to stderr and exits 2. `value()` (68-78) accepts `--name=v` or `--name v`; a missing value fails with "missing value for {name} (choose from: …)".
- `--seed` (line 101: `args.next().and_then(|s| s.parse().ok()).unwrap_or(seed)`): a missing or malformed value silently keeps the clock seed, exit 0; `--seed --solo` swallows `--solo`; `--seed=5` fails as an unknown argument.
- `--pet`, `--color`, `--breed`: missing or bad value exits 2 with a message.
- `--ascii`, `--solo`, `--no-mouse`, `--nap`: booleans; `--nap` is silently ignored on any pet but the dog (line 213).
- An unknown flag prints "terminal-pet: unknown argument 'X' (try --help)", exit 2.
- The help text has no description line for `--seed`, `--ascii` or `-h/--help`.
- Every script and wiki example passes a valid seed (`--seed 7`, `--seed 3`), so an error on a bad seed breaks none.
