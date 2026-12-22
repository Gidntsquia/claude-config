# Spec: capybara round 11: every frame reads as a real capybara, walk and roll rebuilt first, gated by a blind three-judge panel

## Ask
"I want to improve the Capybara terminal pet. The standing and idle animations look fine. But, the rolling and walking animation look totally wrong and they're not even close. I want an investigation into what Capybaras look like and then a more careful creation by the worker. I also want a critical LLM judge that will fail the worker and send back to it if the result doesn't look like an actual Capybara"
- Purpose: "My ultimate goal is for the terminal pet to look like a capybara"; plan order: "Yes, lead with looks like a capybara"
- What's wrong: "Everything looks wrong about it. The entire animal changes it's look. It is simply a different animal. The colors, head shape, foot shape, and body shape all change dramatically in the wrong direction"
- Reading of that: "Same animal, and fix the model too"
- Fine pose: "Sitting upright"
- Seated fixes: "Free redraw if the panel prefers it"
- Your check: "Frame strip only"
- Judge rule: "Blind panel, all must agree"
- Shared body and judge round: "Option 1; we should have 3 judge calls per round. Each judge will see the full suite of animations / images and be asked from there. We can also ask multiple times for judgement, i.e. after the first image, after a few have been seen, and then after all have been"; reading confirmed: "Yes, that is it"
- Roll motion: "Belly-up flop"
- When stuck: "No cap: loop until it passes"
- Carried from the last eval: "This looks like an eldritch horror. This doesn’t look like a capybara at all. None of them do."; "I want to see pictures of the capybara poses"
- Carried from round 9: "The worker should only schedule to relaunch itself once per turn end, not on a repeating 5 minute schedule"

## What to build
"I want to improve the Capybara terminal pet. The standing and idle animations look fine. But, the rolling and walking animation look totally wrong and they're not even close. I want an investigation into what Capybaras look like and then a more careful creation by the worker. I also want a critical LLM judge that will fail the worker and send back to it if the result doesn't look like an actual Capybara" Purpose: "My ultimate goal is for the terminal pet to look like a capybara", in every frame, with walk and roll rebuilt first.

## Done when
1. The user opens the frame strips and every walk and roll frame is plainly a capybara, and the same one: colours, head, feet and body do not change between frames (R1-R4, R8-R10).
2. The judge log's last round shows three blind judges each naming "capybara" at all three steps and naming walking and rolling onto its back (R11-R15).
3. Seated, graze, stretch, lie-down and pool-entry frames on the strips are that same animal (R9, R10).
4. `terminal-pet --pet capybara` from `~/.cargo/bin` shows the same frames live: `CAPY_IDLE=walk`, and `space` for the roll (R18).

## Facts
Research ran after round 1 (round-2 options rested on how the repo draws each pose) with one follow-up after round 2 for the gait frames; tier repo + external, extended on the user's request for an investigation.
- At rest the pet is seated (hand-drawn `SEATED`); walk and roll come from photo-traced templates with their own shading, which is why they read as another animal: `plans/research/repo-walk-roll.md`, "Why the moving frames look like a different animal".
- Code map, capture commands, tests on moving frames: `plans/research/repo-walk-roll.md`, "Which code draws each state", "Forcing an animation headlessly", "Tests on moving frames".
- Proportions, head, feet, coat hex values, silhouette ranking, common mistakes: `plans/research/capybara-appearance.md`, all headings.
- Walk reference is Muybridge Plate 746 (public domain, 9 side-view frames, URLs listed); lateral-sequence walk as 8 poses: `plans/research/capybara-motion.md`, "Walk as 8 poses, facing right".
- No free belly-up footage exists; the flop's 7 poses, marked observed or inferred: `plans/research/capybara-motion.md`, "Belly-up flop as 7 poses, seen from the side".
- Round 9's judge passed a sprite, then failed the same sprite on a re-run (archived EVAL 2026-12-09, item 2).
- Unverified: whether `claude -p --allowedTools Read` views a PNG (`scripts/capy_judge.sh:47`; no log line proves it); both outcomes built: requirement 14.
- Unverified: tests green at HEAD (`CARGO_BUILD_JOBS=2 cargo test` in the researcher's sandbox: "no matching package named `crossterm`"); both outcomes built: requirement 19.

## Requirements
Parts from: "the rolling and walking animation look totally wrong ... an investigation into what Capybaras look like and then a more careful creation by the worker ... a critical LLM judge"

A. Rolling and walking look like a capybara: serves done-checks 1, 4
1. (user, "Belly-up flop") `space` plays 7 poses from the motion file's flop list: on belly, tipping, on side, on back with legs loose, hold with a 1-cell leg twitch, tipping back, on belly.
2. (default) The walk is 8 frames following the motion file's 8 poses: lateral sequence, three feet down in most frames, back line moving at most 1 cell, head low at withers level.
3. (user, "The colors, head shape, foot shape, and body shape all change") Across walk and roll frames the head, barrel and each leg keep the same cell size (within 1 cell) and the same colours as the standing frame.
4. (default) Every side-view frame meets the appearance file's silhouette list: barrel about 2.7:1, box head about a quarter of the length, no neck, back peak over the hips, steep round rump, no tail, dark legs about 0.3 of shoulder height.

B. Investigation: serves done-check 1
5. (user) `plans/r8/ref/` gains the nine Plate 746 frames and the three lying photos named in the motion file; `plans/r8/README.md` lists each with URL, licence and author.
6. (default) `plans/CAPY_ANATOMY.md` is rewritten from the appearance file, including its corrections, feet and wet/dry colours, plus the walk and flop pose lists.
7. (default) `plans/stills/capy-r11-reference.png` shows the 028 photo, Plate 746 and the lying photos beside the final standing, walk and lying frames at equal height.

C. Careful creation, one animal: serves done-checks 1, 3
8. (default) One side-view capybara is defined once as parts (head, barrel, four legs with feet) with one hand-shaded band map; every side-view frame is generated by moving those parts, never by re-tracing a photo per frame.
9. (user, "Free redraw if the panel prefers it") The seated sprite is redrawn with that animal's head shape, coat bands and feet, without the cream bib; its size still matches the cat's.
10. (user, "Option 1") Graze, stretch, lie-down, pool entry and the pose in-betweens are regenerated from the same parts.
also, built after the above: coat variants LIGHT and DARK reuse the same band map; `src/capybara_frames.rs` header names the real generator.

D. Critical judge and loop: serves done-check 2
11. (user) `scripts/capy_panel.sh` captures every frame of seated, walk, roll and the R10 idles at 96x22, cropped to the animal on the terminal background, 6x enlarged, into `plans/r11/round-<N>/`.
12. (user, "3 judge calls per round") The script makes three separate fresh `claude -p --model opus --effort medium` calls. Each judge is told only that these are frames from a terminal animation, never the animal's name.
13. (user) Each judge answers at three steps in order: after one walk frame (index N mod 8) alone; after seated, three walk and three roll frames; after the full suite. Each answer: `ANIMAL=<one word>`, `WRONG=<frames that look like another animal>`.
14. (default) Each image carries a random 4-letter code in a corner that the judge must echo. If a reply lacks a code or does not parse: the call is repeated once, then the round is logged `ERROR`, never as a verdict; else it counts.
15. (user, "all must agree") PASS = all three judges answer capybara at all three steps, list no WRONG frame at step 3, and name the walk strip walking and the roll strip rolling onto its back. Anything else is FAIL.
16. (user, "fail the worker and send back") On FAIL the script prints each judge's animal guesses, WRONG frames and one `FIX:` sentence; the worker changes the parts or poses and runs the next round. One commit per round before judging; one line per round in `plans/r11/JUDGE_LOG.md`.
17. (user, "No cap: loop until it passes") The worker reports done only after a PASS round. A turn ending earlier first schedules exactly one relaunch (`mcp__run-agent__schedule`, or `handoff` at a usage limit) and writes the next round number under `## Waiting` in `plans/WORKER_NOTES.md`.

E. Hand-over: serves done-checks 1, 4
18. (user, "Frame strip only") After the PASS round: `plans/stills/capy-r11-<animation>-strip.png` for seated, walk, roll and each idle, every frame large and numbered, made from the PASS commit; `cargo install --path .`.
19. (default) `cargo test`, clippy and fmt are clean at the PASS commit; tests whose asserts describe the replaced sprites are rewritten to the new ones; if a test fails before any change, it is fixed first. Squid golden, cat and dog output stay byte-identical.

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python generators run with `-I` from the Pillow venv in `plans/r8/venv`. Changes only in `src/capybara*.rs`, `scripts/`, capybara tests, `plans/`, `AGENTS.md`, wiki. Downloads into `plans/r8/ref/` only; nothing the loop needs lives in a scratchpad. The judge prompt is one file, `scripts/capy_panel_prompt.txt`, written per `docs/agent-style.md` (plain wording, numbered steps, reasons, fixed reply format; a finding is "not a capybara" or "a different animal between frames", never taste). No AskUserQuestion, no user checkpoints. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1-R4: open the walk and roll strips; count 8 and 7 frames; head, barrel and legs measure the same size and colours in each.
- [ ] Done 2 / R11-R15: run `scripts/capy_panel.sh`; three judge replies with echoed codes and three steps each appear in `plans/r11/round-<N>/`; the log's PASS line matches them; the prompt file never contains "capybara".
- [ ] R16-R17: `git log` has one commit per logged round; no worker message claims done before the PASS line; at most one pending relaunch job at any time.
- [ ] Done 3 / R8-R10: seated and idle strips show the same head, coat and feet as the walk strip; no bib.
- [ ] R5-R7: `ls plans/r8/ref` shows the Plate 746 frames and lying photos; the reference sheet opens.
- [ ] Done 4 / R18-R19: `cmp ~/.cargo/bin/terminal-pet target/release/terminal-pet`; strips are newer than the PASS commit; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean.
