# Spec: capybara round 12: frames that look like a real capybara by eye, gated by a critical fault-finding panel that first fails what the user rejected

## Ask
"Replan based on EVAL. I want the judges to be more critical"
- From the eval, on the walk frames: "None of the frames look right. It doesn’t look like a capybara to me"; on the roll frames and the other poses: "See previous"
- Judge method: "Judge told to find faults"; "I want a strong resemblance to a capybara, not one that can maybe be one if you squint. Thus, a critical judge is appropriate—one that only passes if the capybara looks very close to the real thing"
- What's wrong: "I’m not sure, it just doesn’t look right by eye to me."; reading confirmed: "Yes, but don't lead with that list"
- Photos: "Blind first, then photos"
- The bar: "As close as we can get. I’m not convinced that it isn’t possible"; reading confirmed: "Yes, and it may grow too"
- Judge proof: "Must fail what I rejected"
- Your check: "My gut on the strips"
- Your look: "Only at the end"
- Carried from the round-11 plan: "Blind panel, all must agree"; "we should have 3 judge calls per round"; "Belly-up flop"; "No cap: loop until it passes"; "Frame strip only"; "The worker should only schedule to relaunch itself once per turn end, not on a repeating 5 minute schedule"

## What to build
"Replan based on EVAL. I want the judges to be more critical", "None of the frames look right. It doesn’t look like a capybara to me": every capybara frame is redrawn until it has "a strong resemblance to a capybara, not one that can maybe be one if you squint", and the panel becomes a critical judge "that only passes if the capybara looks very close to the real thing".

## Done when
1. The user opens the strips and the walk, roll, seated and idle frames each look like a real capybara by eye, without squinting (R1-R5).
2. `plans/r12/JUDGE_LOG.md` opens with calibration lines where all three new judges FAIL the round-11 and round-9 frames, with named faults (R6-R10).
3. The log's last round shows three judges naming "capybara" blind, then listing no major fault beside the photos (R7-R9, R11).
4. `terminal-pet --pet capybara` from `~/.cargo/bin` shows the same frames: `CAPY_IDLE=walk`, and `space` for the roll (R13).

## Facts
Research ran after round 1 (round-2 options rested on what differs from the photos and on how a judge is made strict); tier repo plus two open questions.
- Rejected frames on disk: `plans/r11/round-3/` (047e6e3) and the round-9 GIFs: `plans/research/critical-judge.md`, "Rejected frames on disk".
- Panel flags, where PASS is computed, no judge-a-folder option, about $0.80 per round: same file, "How the panel runs today".
- Photos by pose; seated, roll, graze, stretch, getup, situp and liedown have none: same file, "Reference photos by pose".
- The animal is about 48x13 cells walking and 34x16 seated; 10 band levels exist, about 3 show: same file, "Drawn size".
- A researcher's ranked list of differences from the photos: same file, "What differs from a real capybara".
- Fault wording alone is the weakest strictness method; calibration and per-part photo comparison rank first: same file, "Ways to make an image judge stricter".
- Round 11's panel passed 30 frames the user then rejected (archived EVAL 2026-12-09, capybara-r11-blind-panel).

## Requirements
Parts from: "None of the frames look right. It doesn’t look like a capybara to me" and "I want the judges to be more critical"

A. The frames look like a capybara: serves done-checks 1, 4
1. (user, "don't lead with that list") No part of the round-11 animal is kept as fine. Each round the worker fixes the faults the judges listed, most judges first; the research file's difference list is one further input.
2. (user, "As close as we can get") Every part is drawn as near the photos as the cells allow: outline, neck, head, face, legs, feet, coat tones. No part is recorded as impossible at this size.
3. (user, "it may grow too") The animal starts at its present size. When the same coat, feet or face fault is major in 3 rounds running, the animal grows 20%, up to what a 96x22 pane holds, feet row unchanged.
4. (user, eval) Walk (8 frames) is rebuilt first, then the `space` flop (7 poses), then seated, graze, stretch, lie-down, get-up, sit-up, nap and wade, all from the one parts definition in `scripts/capy_parts.py`.
5. (default) `capy_parts.py measure` stays clean: head, barrel and leg sizes and colours match the standing frame within a cell in every walk and roll frame.

B. More critical judges: serves done-checks 2, 3
6. (default) `scripts/capy_panel.sh --judge-dir <folder>` judges an existing folder of frame dumps or GIF frames without committing or capturing.
7. (user, "Blind first, then photos") Each of three fresh judges first sees one walk frame alone, with no photo and no animal name, and answers `ANIMAL=<one word>`.
8. (user, "Judge told to find faults") The judge then reads that the owner rejected this drawing as unlike the real animal, and sees each animation's frames beside uncaptioned photos: `028.jpg` and Plate 746 for standing poses, `kilby.jpg` and `sleeping.jpg` for lying and roll (assumed).
9. (user) For each animation the judge lists at least its three worst faults, each naming a part (back, neck, head, face, legs, feet, coat) and rated `major` (seen at a glance) or `minor`.
10. (user, "Must fail what I rejected") Before any round counts, the panel judges `plans/r11/round-3/ans` and frames cut from the round-9 GIFs. If any judge passes either set: the prompt is tightened and calibration repeats; else the FAIL lines are logged.
11. (user, "all must agree") PASS = all three judges answer capybara at the blind step, echo every picture code, and rate no fault major in any animation. Unparsed replies repeat once, then log `ERROR`.

C. Loop and hand-over: serves done-checks 1, 4
12. (user, "No cap: loop until it passes") One commit and one log line per round in `plans/r12/`; FAIL prints each judge's faults. The worker reports done only after PASS; a turn ending earlier schedules exactly one relaunch and notes the next round in `plans/WORKER_NOTES.md`.
13. (user, "Only at the end") After PASS: `plans/stills/capy-r12-<animation>-strip.png` for every animation, frames large and numbered; `cargo install --path .`; tests, clippy and fmt clean; squid, cat and dog output byte-identical.
also, built after the above: LIGHT and DARK coats reuse the band map; `AGENTS.md` and the wiki name the round-12 panel; every fifth FAIL round refreshes the strips.

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python run with `-I` from `plans/r8/venv`. Changes only in `src/capybara*.rs`, `scripts/`, capybara tests, `plans/`, `AGENTS.md`, wiki. Judges stay `claude -p --model opus --effort medium`, no tools, fresh each round. The judge prompt is one file, `scripts/capy_panel_prompt.txt`, written per `docs/agent-style.md`: plain wording, numbered steps, a reason with each rule, a fixed reply format because a script reads it, a finding defined as a part that differs from the photo, drawing style not being one. The prompt and the blind step never name the animal. No AskUserQuestion, no user checkpoints. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1-R5: open each `capy-r12-*-strip.png`; 8 walk and 7 roll frames; the user judges them by eye; `capy_parts.py measure` prints no difference over a cell.
- [ ] Done 2 / R6, R10: the log's calibration lines show three FAILs on each rejected set, written before round 1; `--judge-dir` leaves `git log` unchanged.
- [ ] Done 3 / R7-R9, R11: the last round's reply files hold a blind `ANIMAL=capybara` and three or more faults per animation, none major, from each judge; `grep -ci capybara scripts/capy_panel_prompt.txt` prints 0.
- [ ] R3: any size change in the log follows three rounds with the same major detail fault.
- [ ] R12: one commit per logged round; no done claim before the PASS line; at most one pending relaunch.
- [ ] Done 4 / R13: `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet`; strips newer than the PASS commit; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean.
