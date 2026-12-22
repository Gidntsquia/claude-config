# terminal-pet Rust source audit (2026-12-15)
Answers: how big each Rust file and function in terminal-pet is, which vibe-code tells src/ shows, what is duplicated or dead, how to prove a refactor changed no pet's output, where to split the big files, which clippy lints fit.

Researched 2026-12-15 1:29-1:31 AM ET at HEAD a6f9ed0; no tracked file changed.

## File sizes
Lines / comment lines / `#[allow]` / functions over 80 lines / test-module lines:
app.rs 1675/84/0/2/393; art.rs 1144/47/0/2/227; capybara.rs 1861/198/0/4/460; capybara_art.rs 2548/404/0/5/0; capybara_frames.rs 5790/33/0/0/0; cat.rs 1259/46/0/1/468; cat_art.rs 827/32/0/3/0; dog.rs 2995/229/0/4/1383; dog_art.rs 2495/223/0/7/0; lib.rs 398/3/0/2/0; link.rs 310/16/0/0/91; main.rs 3/0/0/0/0; pet.rs 188/59/0/0/18; social.rs 1737/59/1/2/387; stats.rs 103/12/0/0/36. Totals: 32 functions over 80 lines, 3,463 test lines.

## Longest functions
`draw_sprite` 387 (capybara_art.rs:1589), `draw_cat` 363 (cat_art.rs:288), `capy_update` 266 (capybara.rs:681), test `every_frame_is_the_seated_dog` 257 (dog.rs:2550), `draw_sit_head` 236 (dog_art.rs:898), `draw_squid_upright` 223 (art.rs:691), `draw_roll` 217 (dog_art.rs:1475), `draw_capy_into` 217 (capybara_art.rs:2171), `draw_yard` 193 (dog_art.rs:213), `run` 161 (lib.rs:188), `dog_pose` 159 (dog.rs:911), `draw_profile_head` 152 (dog_art.rs:2011). `clippy::too_many_lines` at its default 100 flags 20 functions.

## The generated file
`src/capybara_frames.rs` is written by `scripts/capy_parts.py splice` (writer at capy_parts.py:2721, header text at :2862). Its header says "(round 12) ... Do not edit by hand". No hand edit after 2026-11-02. Unverified: whether today's file equals a fresh splice (`capy_parts.py splice` not run: about 7 min and it rewrites a tracked file).

## Load-bearing comments and attributes
- One `#[allow(clippy::enum_variant_names)]` with no reason (social.rs:31). No `#[rustfmt::skip]`, `// SAFETY` or `unsafe`.
- No test reads source text.
- `scripts/capy_panel.py:117` `PARAM_FILES` and `consts_at`/`consts_of` (:781-792) parse constants in `src/capybara.rs` and `src/capybara_art.rs` for the "within 5%" guard; moving a capybara constant out of those two files changes what that guard sees. `:951` diffs those files against a05fd1a.
- `--help` is a hand-written string (lib.rs:392); doc comments show only in `cargo doc`.

## Dead code
`cargo clippy --all-targets -- -W dead_code -W unused` reports nothing. `-W unreachable_pub` flags 2 test helpers (capybara.rs:1406, dog.rs:1618). Pedantic: `unused_self` (dog.rs:609), 5 identical match arms (app.rs:918/920/927, art.rs:205, capybara.rs:919, cat_art.rs:131), 5 `items_after_statements`, 5 redundant closures (lib.rs:353; social.rs:321, 1053, 1236, 1240). The capybara.rs test module (:1402-1861) holds only the dump tools.

## Duplication
- `hash`: identical in dog_art.rs:28-32 and capybara_art.rs:40-44; cat_art.rs:30-36 adds a seed term.
- `tri`: cat.rs:267-274 and dog.rs:440-446 identical; capybara.rs:420-426 same result.
- `shade`: three copies with different gains (cat_art.rs:38-44, dog_art.rs:554-560, capybara_art.rs:46-52).
- `smooth`: two signatures (dog_art.rs:1809-1812, capybara_art.rs:630-633).
- `ell`, `xy`, `mouth_pos`, `draw_props` share names only.
- Hand-mirrored between Rust and `capy_parts.py`: `BACK_DULL`, `BACK_DARK`, `LIE_DRY`, `lying`/`lying_of`, `muzzle_grey`, coat `DARK`.

## Tells in src/ (capybara_frames.rs excluded)
Numbered as in `/home/jaxon/files/deadlock-street-brawl-mod/plans/research/vibe-code-tells.md`.
- 1-2 comment density: 1,412 of 17,558 lines; capybara_art.rs highest (404/2548).
- 3 change-history comments: about 50 lines naming rounds or judges, e.g. capybara.rs:46-72 (a 27-line coat history).
- 4 stale header: the frames header says "(round 12)".
- 5, 16 debug scaffolding and unrequested flexibility: env hooks `CAPY_IDLE` (capybara.rs:439) and `TERM_PET_BLOCKS` (capybara_art.rs:592).
- 6 code that leads nowhere: none from the compiler.
- 9 silent fallbacks: 56 `unwrap_or*`/`.ok()`; lib.rs:65 and :101 silently ignore a bad `--seed` value. Also 20 `let _ =`, 53 `.unwrap()`.
- 11-12 duplicate helpers: see Duplication.
- 13 numbered names: `HEAD_028` (photo 028).
- 14 giant files and functions: 6 files over 1,600 lines, 32 functions over 80 lines.
- 19 suppression without a reason: 1.
- 20-21 test volume: dog.rs 1,383 test lines against about 1,610 of code.
- 22 tuning history on numbers: capybara.rs:46-72.
- 24 banners: 33 (`// ---- cat only ----`, art.rs:304, 321, 323). TODOs 0.
- 25 `use` inside function bodies: 25, most in tests.
- 884 ` as ` casts; cast lints give about 1,290 hits (noise).

## What pins output today
- `art::golden::solo_seed_matches_old_build` (art.rs:1101-1125): squid only, 120x40, seed 42, 60 s; expects hash 5248091251924366442.
- No test pins cat, dog or capybara output.
- Dump tools: `RIG=f.ans SIZE=96x22 cargo test --lib dump_rig` (0.2 s); `CAPY_PANEL=dir cargo test --lib dump_panel` (41 files at 96x22, 0.3 s; used by capy_panel.py:203); `DUMP=dir cargo test --lib dump_frames` (13 files, 1.4 s). Dog: `dump_poses` (dog.rs:2812, ignored), `snap_poses`, `snap_roll`, `snap_guest`, `snap_social` (`SNAP_DIR`, dog.rs:1942-2365).

## Check and lint config
`scripts/check.sh` exits 0 in 2.4 s (103 passed, 1 ignored; 104 listed). Cargo.toml has no `[lints]`; no clippy.toml or rustfmt.toml. Installed: cargo, clippy 0.1.99, rustfmt, rust-analyzer, miri. Not installed: cargo-udeps, cargo-machete, nextest, jscpd, tokei.

## Public surface
lib.rs exports ten `pub mod`s, `pub use app::{capybara, cat, dog}` and `pub fn cli()`. Only `src/main.rs` calls `terminal_pet::cli()`; no tests/, benches/ or examples/; scripts never import the crate. Everything but `cli` could be `pub(crate)`.

## Proving no pet's output changed
A temporary integration test kept outside the repo, built and run by the researcher: `plans/research/pin_tmp.rs` (copied from the scratchpad). It uses only the public API (`App::new`, `app.kind`, `Pet::init`, `init_color`, `update`, `art::render`), covers squid, cat, dog and capybara at 60x20, 96x22 and 120x40, seeds 1 and 42, 180 s at 1/16 s, one hash every 10 s: 432 lines, two runs identical, 14 s warm, 46 s cold.
Gaps: keys (`App::press`, app.rs:782), mouse (`pointer`), breeds other than 0 and visits (social.rs) are not driven.
Commands:

    S=<scratch>; mkdir -p $S/before $S/after
    git archive <base> | tar -x -C $S/before; git archive HEAD | tar -x -C $S/after
    cp plans/research/pin_tmp.rs $S/before/tests/; cp plans/research/pin_tmp.rs $S/after/tests/
    (in each) PIN_OUT=$S/pin-<x>.txt CARGO_TARGET_DIR=$S/target env -u CARGO_HOME -u CARGO_NET_OFFLINE cargo test --test pin_tmp
    cmp $S/pin-before.txt $S/pin-after.txt
    (in each) DUMP=$S/d-<x> cargo test --lib dump_frames; CAPY_PANEL=$S/p-<x> cargo test --lib dump_panel; diff -r

It needs the public API, so narrowing `pub` to `pub(crate)` would break it unless that step comes last. tmux captures with `--seed` are not reproducible (wall-clock time). `scripts/check.sh` stays at 2.4 s because the pin never enters the repo.

## Split seams
- dog.rs: tests 1613-2995 (1,383) to `dog/tests.rs`; the rest as state/timers/update (1-910), `dog_pose` and host body (911-1131), `Pet` impl (1132-1612).
- capybara_art.rs: layout and pool (1-263), scene (264-528), frames/template decode/sextant (529-944), `Sprite` (945-1497), coat tones (1498-1588), `draw_sprite` (1589-2115), `draw_capy*`, bird, props (2116-2548).
- dog_art.rs: yard and layout (1-406), `Rig` and coat (407-713), sit (714-1298), lie and roll (1299-1759), stand and profile head (1760-2300), draw_dog_into and props (2301-2495).
- capybara.rs: dump-only test module (1402-1861) to `capybara/dumps.rs`; types and consts (1-430), state machine (431-1131), `Pet` impl (1132-1401).
- social.rs: tests 1351-1737 to their own file; optionally messaging apart from guest movement.
- app.rs: tests 1283-1675 out; the squid's update and look (936-1282) could become `squid.rs` (the golden hash holds while the rng call order is unchanged).
Recommended first: move test modules out and split capybara_art.rs and dog_art.rs, as pure moves the pin checks.

## Clippy equivalents of the earlier lint rules
`too_many_lines` (threshold in clippy.toml; 20 hits), `cognitive_complexity`, `too_many_arguments` (on, passing), `excessive_nesting`, `print_stdout`/`print_stderr`, `todo` (0), `let_underscore_must_use`/`unwrap_used`, `allow_attributes_without_reason` (1 hit), rustc `unreachable_pub` + `dead_code` (2 hits), `match_same_arms` (5), `redundant_closure_for_method_calls` (5). Recommended table: `too_many_lines`, `allow_attributes_without_reason`, `redundant_closure_for_method_calls` in `[lints.clippy]`, because they turn countable tells into check failures at no time cost.
