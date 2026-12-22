# Spec: ship the capybara, remove the shape check and the slow tests

## Ask
"Replan based on plans/EVAL.md"; from that file (archived as `plans/archive/EVAL-2026-12-14-capybara-sit-stand-lie-no-block-under-jaw.md`), the owner's words: "Ship it"; "Run cargo install and push once the checks pass"; "The test runs take way too long. It should be fast or removed"; "Both"; "I also want to see the new capybara live". He answered "Works" to all three things shown.

Answers:
- Capybara shape check: "Remove it"
- Test suite: "Delete. We don't need special tests for the capybara, it's totally unnecessary. I simply check it by eye"; reading confirmed: "Yes: all capybara tests + slow dog tests"
- Slow dog tests, count corrected to 9: "Delete all 9 (Recommended)"
- The three capybara dump tools: "Keep all three tools"
- Judge-loop scripts that call the shape check: "Keep them, drop the measure step (Recommended)"
- How he tells it is right: "I'll just run it"
- When to install and push: "Now, then again after (Recommended)"
- Live: "The installed pet, plain"
- AGENTS.md: "10 s limit only"

Open: none.

## What to build
"Replan based on plans/EVAL.md", "Run cargo install and push once the checks pass", "The test runs take way too long. It should be fast or removed", "I also want to see the new capybara live": the approved capybara is installed, pushed and shown live now; then the shape check and the slow tests are removed, so the check run is fast, and that is pushed too.

## Done when
1. The owner sees the installed capybara running live in a window on his desktop, and GitHub's `main` holds 90782e6 (R1-R3).
2. `capy_parts.py measure` is gone and no script calls it (R4-R5).
3. The owner runs `scripts/check.sh` and it finishes within 10 s (R6-R9).
4. GitHub's `main` and the installed pet hold the final commit (R10).

## Facts
Research ran before round 1 (the folder has files and an EVAL) and once more after round 2 (the answers needed the exact test names); tier repo, 3 open questions; 2026-12-14 12:48-1:03 PM ET. All in `plans/research/check-speed.md`.
- Both checks the eval listed as still running had passed on 90782e6 at 12:23 PM ET (`measure rc 0`, `check rc 0`, 150 passed): "The eval's checks had finished".
- `main` is 154 commits ahead of `origin/main`, tree clean, wiki clean; the installed `~/.cargo/bin/terminal-pet` is older than 90782e6; install is `env -u CARGO_HOME -u CARGO_NET_OFFLINE cargo install --path .`: "Shipping and the live showing".
- Unverified: whether `git push origin main` is accepted (credentials not tried; `git ls-remote origin` answered a public read); R2 builds both outcomes.
- A window: `term-open.sh <Title> <dir> <command...>`, then `win.sh show "<Title>" X Y W H`: same heading.
- The 41 capybara tests, the 38 that are checks by name, the 3 dump tools and their callers: "Capybara tests (second pass)".
- The 9 slow dog tests, their lines and two shared helpers: "Slow dog tests".
- Without those 50, 100 tests pass in 1.13 s; clippy 1.5-1.8 s after an edit, fmt 0.6 s: "Slow dog tests", "Measured times".
- Measure-only code in `capy_parts.py` and the calls in `capy_panel.py` and `capy_r13_report.py`: "Measure-only code".
- An earlier practice applies: a written time limit for a change's check run: "Practices from earlier research".

## Requirements
Parts from: "Run cargo install and push once the checks pass", "The test runs take way too long. It should be fast or removed", "Both", "I also want to see the new capybara live"

A. Ship now: serves done-check 1
1. (user, "Now, then again after") Before any change, at 90782e6: `env -u CARGO_HOME -u CARGO_NET_OFFLINE cargo install --path .`; `~/.cargo/bin/terminal-pet` is then newer than 90782e6.
2. (user) `git push origin main`, never forced. If accepted: `origin/main` is 90782e6. Else: the exact error goes into `plans/WORKER_NOTES.md` and the worker's closing message, and the work goes on.
3. (user, "The installed pet, plain") One window, title `capybara-live`, opened with `term-open.sh` and shown with `win.sh show`, runs `~/.cargo/bin/terminal-pet --pet capybara`; it stays open (assumed: pane 96x22).

B. The shape check: serves done-check 2
4. (user, "Remove it") `scripts/capy_parts.py` loses `measure`, `part_sizes`, `posture`, `phasing`, `throat_fill`, `roll_strip`, `SPINE_TOL`, `HIP_STEP` and the CLI branch; `capy_parts.py measure` prints "measure was removed" and exits 2 (default).
5. (user, "Keep them, drop the measure step") `capy_panel.py` loses `posture()` and its calls in `baseline()` and `cand()`; `capy_r13_report.py` loses section 5 and its count in the final print; both docstrings stop naming measure.

C. The test suite: serves done-check 3
6. (user, "Yes: all capybara tests + slow dog tests") The 38 capybara checks named in the research file are deleted from `src/capybara.rs`, with every helper and constant nothing else uses.
7. (user, "Keep all three tools") `dump_rig`, `dump_panel` and `dump_frames` stay unchanged with the helpers they call; `step_k`, `hush` and `head_marks` in `src/capybara_art.rs` are each deleted exactly when no remaining code calls them.
8. (user, "Delete all 9") The 9 dog tests named in the research file and their two shared helpers are deleted from `src/dog.rs`.
9. (user, "10 s limit only") `scripts/check.sh` prints its elapsed seconds as its last line; AGENTS.md says `scripts/check.sh` finishes within 10 s warm, and loses its sentences on measure, its `posture`/`phase`/`throat` lines, the `motion_*` tests and "about 20 s".

D. Ship again: serves done-check 4
10. (user, "Now, then again after") After R4-R9, with `scripts/check.sh` rc 0: one commit, then R1's install and R2's push again, both outcomes as R2.

also, built after the above: `link::tests::msgs_round_trip` and `app::tests::card_lists_six_rows_with_the_pet_word_and_fits_small` stay untouched (assumed: not capybara tests); wiki pages that name measure or a deleted test lose those lines and are pushed from `wiki/`, and with none the wiki is untouched; `plans/WORKER_NOTES.md` gets a section listing what was removed.

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python with `-I` from `plans/r8/venv`. Changes only in `scripts/capy_parts.py`, `scripts/capy_panel.py`, `scripts/capy_r13_report.py`, `scripts/check.sh`, test code in `src/capybara.rs` and `src/dog.rs`, the three `#[cfg(test)]` items in `src/capybara_art.rs`, `AGENTS.md`, `wiki/`, `plans/`. No splice: `src/capybara_frames.rs` stays byte-identical, and so does every pet's output; the squid golden test stays and passes. No new test, no replacement check, no quick/full split. The throat fill stays off. No judge loop, no `claude -p`. No force push, no tag. Do not source `~/.cargo/env`. The worker stops only processes it started; the pets already running stay. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1, R3: `ls -l ~/.cargo/bin/terminal-pet` is newer than 90782e6; the `capybara-live` window is on the desktop showing the capybara; the owner says whether he sees it.
- [ ] Done 1 / R2: `git ls-remote origin refs/heads/main` prints 90782e6 after the first push, or the notes hold the push error.
- [ ] Done 2 / R4-R5: `capy_parts.py measure` exits 2; `grep -rn measure scripts/` finds no call of it; `git diff 90782e6 -- src/capybara_frames.rs` is empty.
- [ ] Done 3 / R6-R9: `scripts/check.sh` rc 0, last line under 10 s on a warm build; `cargo test -- --list` shows 104 tests, none of the 38 or the 9, the three dump tools and the squid golden test present.
- [ ] Done 4 / R10: `git ls-remote origin refs/heads/main` equals `git rev-parse main`, or the notes hold the push error; the installed binary is newer than the final commit.
