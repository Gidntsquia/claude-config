# terminal-pet scripts, comments, AGENTS.md and wiki audit (2026-12-15)
Answers: which terminal-pet scripts are dead, how many comments each file holds and how many are round history, what AGENTS.md's standing instructions are, how to strip Rust and Python comments and prove it, where notes go in the wiki.

Researched 2026-12-15 1:29-1:31 AM ET at HEAD a6f9ed0; no file changed.

## Scripts inventory
Lines / `#` comment lines / docstring lines, last commit, caller. All tracked.
- `ansi2png.py` 91/1/6, 2026-10-31: imported by `capy_record.py:29`; called by `capy_gif.sh`, `capy_judge.sh`; AGENTS.md, wiki `Development.md:53`.
- `capy_demo.sh` 19/5, 2026-12-12: AGENTS.md only.
- `capy_frames.py` 229/2/21, 2026-12-09: run by `capy_panel.py:63`.
- `capy_gif.sh` 30/2, 2026-10-31: nothing.
- `capy_judge.sh` 67/7, 2026-10-31: nothing.
- `capy_lying.py` 51/1/4, 2026-10-30: nothing.
- `capy_panel.py` 1164/19/84, 2026-12-14: run by `capy_panel.sh`.
- `capy_panel.sh` 16/13, 2026-12-09: AGENTS.md.
- `capy_panel_filter.txt` 32, `capy_panel_prompt.txt` 66, 2026-12-11: read by `capy_panel.py`.
- `capy_parts.py` 2929/846/194, 2026-12-14: AGENTS.md; `capy_panel.py`; writes `src/capybara_frames.rs`.
- `capy_r13_report.py` 117/1/6, 2026-12-14: AGENTS.md.
- `capy_r9cut.py` 67/2/9, 2026-12-09: run by `capy_panel.py:64` and `:912` (`--calibrate`).
- `capy_record.py` 250/3/19, 2026-12-12: AGENTS.md.
- `capy_refsheet.py` 98/1/11, 2026-12-09: only in `capy_panel.py:121`'s git-add list and AGENTS.md; nothing runs it.
- `capy_roto.py` 1317/149/49, 2026-11-02: nothing.
- `capy_sheet.py` 82/2/6, 2026-11-02: only `capy_judge.sh`.
- `capy_walk.py` 714/78/62, 2026-10-30: named only in `capy_roto.py`.
- `check.sh` 15/7, 2026-12-14: AGENTS.md.
- `trace_capy.py` 585/64/46, 2026-10-25: nothing.

## Dead or stale scripts
Called by nothing current (7): `capy_roto.py` (rotoscoped photo 028, round 10; replaced by `capy_parts.py`), `capy_walk.py` (older frame drawer with `--splice`; replaced by `capy_parts.py splice`), `trace_capy.py` (photo to pixel template; output unused), `capy_lying.py` (edited the lying template in `capybara_frames.rs` in place; every splice overwrites that), `capy_sheet.py` (judge sheet; only `capy_judge.sh` calls it), `capy_judge.sh` (the round-2 to round-4 judge), `capy_gif.sh` (recorded `plans/stills/capy-r9-*.gif`; the 7 GIFs still exist and `capy_r9cut.py` reads them). Together 2,846 lines.
Still reachable but round-specific: `capy_r9cut.py` (through `capy_panel.sh --calibrate`), `capy_refsheet.py` (listed, never run).

## capy_parts.py
Sections: 1-49 docstring and imports; 50-268 the head; 269-561 the barrel; 562-825 legs; 826-1331 drawing; 1332-1452 legs posed; 1453-2520 the poses; 2520-2600 colours; 2600-2860 rendering, preview, PNG; 2860-2893 emit/splice; 2896-2929 `main`.
- Mirrored constants are equal in both languages: `BROWN` 8A5E44, `LIGHT` CA9672, `DARK` 2C221C (`capy_parts.py:2521`, `src/capybara.rs:73-75`); `BACK_DULL` 0.38 (`:2540`, `capybara_art.rs:1548`); `BACK_DARK` 0.48 (`:2542`, `:1551`); `LIE_DRY` 0.35 (`:2546`, `:1529`). `MUZZLE_GREY` has no Rust const (`muzzle_grey()` at `capybara_art.rs:1510`, values not compared).
- One uncalled function: `head_half_width` (`:556`).
- The `measure` stub is at `:2898-2900`.
- The splice writes `//!` and `///` comments into `src/capybara_frames.rs` from Python strings (`:2862`; 21 `///` lines in the generated file), so stripping that file alone is undone by the next splice.

## Comment totals
Comment lines / lines with a history marker (`round N`, `since round`, `judges`, a date, `before:`, `until round`, `the owner`); Python docstrings not counted.
- src: app.rs 84/0, art.rs 48/0, capybara.rs 198/15, capybara_art.rs 404/35, capybara_frames.rs 33/1, cat.rs 47/0, cat_art.rs 32/0, dog.rs 229/0, dog_art.rs 223/0, lib.rs 4/0, link.rs 16/0, main.rs 0/0, pet.rs 59/0, social.rs 63/0, stats.rs 12/0.
- scripts: capy_parts.py 991/310, capy_roto.py 263/0, capy_walk.py 86/1, trace_capy.py 68/0, capy_panel.py 24/4, capy_r13_report.py 0/1, capy_panel.sh 10/3, the rest 0-6 with 0.
- Total 2,932 comment lines, 370 history; 310 of the 370 in `capy_parts.py`; all history in src/ is capybara code.

History examples: `capybara_art.rs:66` "/// How much taller than the seated dog the seated capybara is: the round-12 panel's second"; `capy_parts.py:915` "# (no darker: a dark belly on the dark pane read as a high belly, round 3)"; `capy_parts.py:2540` "BACK_DULL = 0.38  # the back's tones this much greyer than the flank (round 8: 0.3; ...".
Current-behaviour examples: `dog.rs:28` "/// Long floppy ears and a long muzzle."; `social.rs:16` "/// Width of one squid at rest, in multiples of `maxw`, used to decide when to shrink."; `app.rs:182` "/// 0..1: how far the cat tail has swung to the far side (eased)."

## AGENTS.md
6,437 words, 38,243 characters on 5 physical lines; line 2 is 36,591 characters; "round N" 233 times. The capybara span is 35,032 characters; 28 of its 49 sentences carry round, judge or date history, about 82% of the file.

Standing instructions (the other 18%):
- Module layout: app.rs, art.rs, social.rs/link.rs, pet.rs; cat/dog/capybara files and their `_art` files.
- Engine code never matches `Kind::Cat`/`Kind::Dog`; the squid stays off the `Pet` trait.
- The squid must stay byte-identical (golden test); never touch the squid rng stream from cat or dog code.
- Every capybara frame comes from `scripts/capy_parts.py`; `plans/r8/venv/bin/python -I scripts/capy_parts.py splice` writes `src/capybara_frames.rs`; `preview DIR` writes PNGs.
- `--cand` does not splice: splice and `cargo test` first.
- Check a judge's fault against photo 028 before following it.
- Do not bring a fill back under the jaw, in any colour, without asking the owner (`THROAT_FILL` False).
- `dump_panel` writes only steps 2, 4, 6; `plans/situp_block_sheet.py` builds the 7-step sheet.
- `capy_record.py` does not build: `cargo build --release` first; `capy_demo.sh` runs one animation live.
- capy_panel usage-guard costs: read `state.json` and `results.tsv` directly.
- `pet::parse_breed` ignores case, hyphens, underscores and spaces.
- Add a pet with the wiki's `Adding-a-pet.md`.
- Stats in `src/stats.rs`; footer and `i` card drawn by `art::frame()` over `render()`.
- `Pet::drag_label`/`drag_verb`; visit layout through `Pet::stage`/`visit_scale` with the dog's ground and size rules; the dog sits by default.
- Rust in `~/.cargo`; do not set `CARGO_HOME`; do not source `~/.cargo/env`.
- The check is `scripts/check.sh`; `CARGO_BUILD_JOBS=2` when busy; kill leftover `tmux -L` servers and dead sockets.
- Headless try through tmux; wiki cloned into gitignored `wiki/` (own repo, branch master); `scripts/ansi2png.py`; short `XDG_RUNTIME_DIR` for two pets.
- Message names `Mouse`, `Ink`, `Bark`, `Splash`, `ARRY`; a guest is reacted to locally.

Stale statements: `NECK_FADE` and `soak_shift` are in no file; "the seated-head test" was removed in a6f9ed0; the splice is "about 3 min" in one place and "about 7 min now" in another; the wiki's `Adding-a-pet.md` line cites are stale (`impl Pet for DogPet` 715 is now `src/dog.rs:1192`; `geo_dog` 44 is now `dog_art.rs:67`; golden 878 is now `art.rs:1101`).

## Wiki, CI, README
- `wiki/`: remote `https://github.com/Gidntsquia/terminal-pet.wiki.git`, branch master, clean. 10 pages, 658 lines: Adding-a-pet 31, Breed-Gallery 186, Capybara 132, Cat 30, Controls 55, Development 53, Dog 81, Home 11, Squid 39, Visits 40. `Development.md` is the developer page (file list at :32-40, check at :23). No `Code-*` page exists.
- `.github/workflows/release.yml` only: build release, tar, publish. No CI test run; nothing reads scripts or comments.
- README.md names no source file, script or test; docs/ holds 3 images.
- `capy_panel.py` reads Python constants through `ast` (:760-769) and Rust consts by the regex `const NAME: T = ([^;]+);` (:771), and git-adds a `SOURCES` list that includes AGENTS.md and `capy_refsheet.py` (:118-121). No test reads source text.

## How to strip comments and prove it
- Python: strip with stdlib `tokenize` (drop COMMENT tokens). Proof: `python -I -c 'import ast,sys;print(ast.dump(ast.parse(open(sys.argv[1]).read())))' f.py` gives the same output before and after.
- Rust: a release binary hash cannot prove a deletion, because panic locations embed line numbers. Two steps: (1) overwrite each comment with spaces, keeping newlines, and require `sha256sum target/release/terminal-pet` unchanged; (2) delete the blanked lines, `cargo fmt`, run `scripts/check.sh`.
- Unverified: whether release builds here are byte-reproducible (two builds of one tree were not compared).
- Must survive: shebangs; `#[allow]`/`#[rustfmt::skip]` (attributes, not comments); the docstrings printed as usage (`capy_parts.py:2925`, `capy_panel.py:1160`, `capy_frames.py:225`, `capy_r9cut.py:66`, `trace_capy.py:545`); the `//!`/`///` strings the splice emits are changed in the emitter. The three `# noqa` are optional (no Python linter runs).

## Where notes go
The earlier project put per-folder Code-Notes pages in its wiki clone and one AGENTS.md line naming them. Here `plans/` is gitignored (local only) and docs/ holds README images; the wiki is versioned, clean and already linked. Recommended: wiki pages (the capybara tuning history on its own page linked from `Development.md`, plus code-notes pages for removed comments), and a comment count in `scripts/check.sh`, because AGENTS.md prose alone did not stop 233 round mentions.
