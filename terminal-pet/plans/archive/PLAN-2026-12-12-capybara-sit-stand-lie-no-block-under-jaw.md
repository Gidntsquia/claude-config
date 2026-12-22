# Spec: capybara sit/stand/lie in-betweens without the block under the jaw

## Ask
"The worker's fix is not right: the owner still sees a dark rectangle under the capybara's head while it sits up (situp recording, frames 10.29-10.42 s). Read plans/WORKER_NOTES.md, section "Sent back to the planner", and plans/rect-attempt/, then re-plan."; from that section, the owner's words: "a weird dark rectangle under the head", "On the body", "This is not right. Send back to the planner."

Answers:
- Which shape (shown `plans/research/rect/situp-candidates.png`): "E; that's not a throat. I'm not even sure what it is"; "It was E"; reading confirmed: "Yes, that hanging block (Recommended)"
- What should be there instead: "Whatever stops it looking like a box"; then, shown `plans/research/rect/e-variants.png`: "Row 2: no fill, a neck (Recommended)"
- Reach: "Every sit/stand/lie change (Recommended)"
- Proof: "Before/after picture only"
- Seated pose: "Not sure, show me seated enlarged"
- The gap between the chest and the foreleg (shape A): "I have no issue with that. Stop bringing it up"

Carried from the 2026-12-12 eval (archived): "the transition from sitting to walking looks weird—it feels like part of the capybara is phasing through itself. Investigate."; the worker's phasing fix (797d7ef) has not been shown to the owner yet.

Open: none.

## What to build
"The worker's fix is not right: the owner still sees a dark rectangle under the capybara's head while it sits up (situp recording, frames 10.29-10.42 s). Read plans/WORKER_NOTES.md, section "Sent back to the planner", and plans/rect-attempt/, then re-plan.", "a weird dark rectangle under the head", "On the body": the block of fur hanging under the jaw in the sit/stand/lie in-betweens goes, so the head sits on a neck sloping into the chest, as row 2 of the variants picture.

## Done when
1. The owner opens the before/after picture and, in the after row, sees no block under the jaw in sit-up steps 3-6: the outline runs from behind the chin back into the chest (R1-R2, R5).
2. The same picture shows the seated pose enlarged, identical before and after (R3, R5).
3. The live sit-up, get-up and lie-down recordings are re-made from the new build (R6).

## Facts
Research ran before round 1 (the folder has files and an EVAL) and once more after round 1 (the typed answer "E" raised a live fact); tier repo, 6 open questions; 2026-12-12 11:05-11:47 PM ET.
- The owner's shape is E, the block under the jaw at pane cols 53-67, rows 10-14.5 (96x22): `plans/research/sit-up-block.md`, "Which shape the owner means".
- E is about half the seated pose's throat fill (`throat_points`, `SEAT_THROAT`), drawn 16 px deep in the in-betweens before the chest is under the jaw; SEATED itself has only a 5-10 px wedge: same file, "What draws block E".
- The block was in every revision; 22cbcf5 made it deeper: same file, "History of the block".
- With no fill when the throat weight w < 1, E shrinks from 218/230/210 px to 107/114/89 px at q4/q5/q6 and SEATED and lying stay byte-identical: same file, "Variants tried", row 2.
- The fill's in-between branch and the jaw-shadow fade are in-between-only code; `SEAT_THROAT` is not: same file, "Where the in-betweens are built".
- `dump_panel` (`CAPY_PANEL=dir`) dumps live 96x22 cells, 8 steps per change, for situp, getup and liedown; `capy_record.py` catches a different 62 ms tick each run: same file, "Recording and lining frames up".
- Unverified: 10.29/10.35/10.42 s are about q4/q5/q6 of lie->sit (worked back from `sil_q`; the captures were not compared against the templates, budget); R5 builds both outcomes by showing steps 3-6.
- No test or `measure` line today looks under the jaw: same file, "Checks today".
- `plans/rect-attempt/knee-and-slot-fill.patch` aims at other shapes, not E: same file, "The worker's unshipped patch".

## Requirements
Parts from: "the owner still sees a dark rectangle under the capybara's head while it sits up"

A. The block under the jaw: serves done-check 1
1. (user, "Row 2: no fill, a neck") In `scripts/capy_parts.py`, a blended pose whose throat weight w < 1 draws no throat fill at all: `throat_points` adds no pixels, in any colour.
2. (user, "Every sit/stand/lie change") R1 holds in all 28 sit<->stand and sit<->lie in-between templates, both directions; `capy_parts.py splice` rewrites `src/capybara_frames.rs`.
3. (user, "Not sure, show me seated enlarged") SEATED, lying, standing and every template outside those 28 stay byte-identical to 22cbcf5's `capybara_frames.rs`; `SEAT_THROAT` and every pose constant keep their values.
4. (default) `measure` prints one `throat` line per sit<->stand and sit<->lie in-between: its throat-fill pixel count, `ok` at 0 and `FAIL` otherwise; `posture failures 0` and the `phase` lines stay ok.

B. The picture: serves done-checks 1 and 2
5. (user, "Before/after picture only") `plans/stills/capy-situp-block-before-after.png`: two rows labelled "before (22cbcf5)" and "after"; each shows `dump_panel`'s situp steps 3, 4, 5, 6 and the seated frame at 96x22, full resolution enlarged 4x nearest-neighbour, step number over each.
6. (default) `capy_record.py situp getup liedown` re-records `plans/stills/capy-motion-{situp,getup,liedown}.png` from the new build.

also, built after the above: `AGENTS.md`'s sentence on the seated throat fill says the in-betweens draw no fill (default); `plans/WORKER_NOTES.md` gets a section naming the picture's path (default).

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python with `-I` from `plans/r8/venv`. Changes only in `scripts/capy_parts.py`, the spliced `src/capybara_frames.rs`, `AGENTS.md`, `plans/`. The gap between the chest and the foreleg stays as it is: `plans/rect-attempt/knee-and-slot-fill.patch` is not applied, no `fill_slots`, no knee clamp, no foreleg retiming, and the owner is not asked about it. No colour-only change to the block. Squid, cat and dog output byte-identical. No judge loop, no `claude -p`. `scripts/check.sh` clean. The worker stops only processes it started. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1-R2, R5: the picture is opened for the owner in Firefox; in the after row, steps 3-6 show no fur below the jaw in front of the chest's own outline; the owner says whether the block is gone.
- [ ] Done 2 / R3, R5: `git diff 22cbcf5 -- src/capybara_frames.rs` touches only sit<->stand and sit<->lie in-between templates; the seated frame is pixel-identical in both rows; the owner says whether seated is fine.
- [ ] Done 3 / R6: the three `capy-motion-*.png` are newer than the last `src` commit.
- [ ] R4: `capy_parts.py measure` rc 0, every `throat` line ok, 0 FAIL lines, `posture failures 0`.
- [ ] Constraints: `scripts/check.sh` rc 0, squid golden test included.
- [ ] Carried from the eval: with the re-made get-up and sit-up recordings shown, the owner says whether any part still passes through another.
