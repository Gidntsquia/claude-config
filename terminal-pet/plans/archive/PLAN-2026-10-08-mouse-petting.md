# Spec: pet the squid with the mouse (click = boop, drag = stroke, scroll = ruffle)

## Ask
"I want a way to pet my squid-pet with my mouse"

Answers:
- Gesture: "Click on the squid, Scroll wheel over the squid, Drag across the squid, All three have slightly distinct effects/results"
- Reaction beyond `p`: Hearts spawn under the pointer; Leans into your hand; Tentacles curl toward the pointer
- Hit area: Any drawn squid cell
- Right result: Responds within a frame of the stroke; Nothing happens off the squid; Stacking rules match keys; Terminal selection/scroll still work when not petting
- Distinct split: "Click = boop, drag = stroke, scroll = ruffle" (Click on head: a small 'boop' bounce. Drag: hearts + lean. Scroll: tentacles ripple/flutter where the pointer is)
- Enable: On by default, `--no-mouse` to turn off
- Guests: Yes, guest reacts too (own color; owner not told)
- Feelings line: Different line per gesture

Carried from last eval (unmet): large-window eyes still "weird and droopy" — eyes at 300×90 must look like the 120×40 eyes scaled up: round, not sagging or bulging past the head, shine in proportion.

## What to build
Add mouse input to squid-pet. With mouse capture on (default), clicking on the squid boops it, dragging across it strokes it (hearts rise from under the pointer, the body leans toward the hand, nearby tentacles curl up to it), and rolling the wheel over it ruffles the tentacles under the pointer. Each gesture has its own feelings line and stacks under the same rules as the `p` key. Pointer events over water, seaweed, bubbles or the status line do nothing. Guests visiting the terminal react the same way in their own color. `--no-mouse` leaves the terminal's own mouse selection alone. Also fix the large-window eyes left over from the last eval.

## Facts
- Read `src/main.rs`: event loop polls crossterm events (`Key`, `Resize`) with a 62 ms frame; mouse capture is not enabled. `src/app.rs`: `Key::Pet` runs 2.6 s, pushes `Heart`s at a fixed spot, sets `blush`, closes eyes; `count_press` caps stacking (~5 per window); `msg` holds the feelings line. `src/art.rs`: `geo_s` gives body geometry (cx, top, mh, hh, al); drawing goes through a Canvas, so hit testing can use the cells the squid was last drawn to.
- crossterm 0.29 supports `EnableMouseCapture`/`DisableMouseCapture`, `Event::Mouse` with `MouseEventKind::{Down, Up, Drag, Moved, ScrollUp, ScrollDown}` and cell column/row (not verified against docs this session).
- Last eval (2026-10-05): verdict "rerun worker"; eyes criterion failed, help text passed; installed binary must be refreshed with `cargo install --path . --force` after building.

## Requirements
Input
1. Mouse capture is on at launch. `--no-mouse` turns it off and `--help` lists it; with it off the app behaves exactly as today and the terminal's own text selection and scrolling work. (user)
2. Capture is released on every exit path (q, Esc, Ctrl-C, panic) so the terminal is left normal. (default)
3. Hit area: a pointer position counts only if that cell was drawn as part of a squid (head, mantle, arms, tentacles, eyes) in the last frame. Water, seaweed, waves, bubbles, hearts, ink, fish and the feelings line are misses and do nothing, not even a message. (user)
4. Reaction appears in the frame after the event (≤ one 62 ms frame); events are drained each tick so a fast stroke never queues up and plays late. (user)

Gestures
5. Click (button down+up without moving, left button) on the squid = boop: the squid does a short bounce (body dips and springs back over ~0.4 s), a single heart rises from the clicked cell, and the feelings line shows "Boop!". (user; default: bounce timing, 1 heart)
6. Drag (button held and moved across squid cells) = stroke: while the pointer moves over the squid, hearts rise from under the pointer (about 1 per 2 cells moved, capped as in 10), eyes close and blush as with `p`, the body leans toward the pointer's column (left/right) while the button is held, and the tentacles nearest the pointer curl up toward it; everything eases back within ~1 s after release. Feelings line "Blub blub ♥". (user; default: rates and easing)
7. Scroll wheel over the squid = ruffle: tentacles under and beside the pointer ripple/flutter for ~0.8 s per wheel notch, no hearts, no blush, a small bubble or two from the rippled area. Feelings line "Hehe~". (user; default: timing, bubbles, text)
8. Dragging that starts on the squid and leaves it stops petting; dragging that starts on water and enters the squid starts petting on entry. (default)
9. Right/middle button and plain pointer motion without a button do nothing. (default)

Stacking and limits
10. Mouse gestures feed the same stacking counter as keys: each boop, each stroke segment and each wheel notch counts as one press, reactions layer and extend, and the existing quiet cap (~5 per short window) applies; past the cap the squid keeps reacting at the capped level with no message about it. (user)
11. Mouse petting layers with `f`, `p`, space and guest play exactly as key presses do; nothing is cancelled. (user)

Guests
12. A visiting guest squid in your terminal reacts to all three gestures the same way in its own color; its owner's terminal shows nothing. While your squid is away, pointer events at home do nothing. (user)

Edges
13. Resize mid-drag ends the drag cleanly; the next frame's hit area uses the new geometry. (default)
14. `--seed` runs with no mouse input are unchanged from today. (default)
15. `--ascii` and `NO_COLOR` modes draw boop/stroke/ruffle with the glyph sets they already use. (default)

Carried over
16. Eyes in a large window (e.g. 300×90) look like the 120×40 eyes scaled up: round, inside the head, not sagging or bulging past the head outline, shine scaled in proportion. (user, from last eval)

## Constraints
- Rust, crossterm 0.29, ratatui 0.30, rand 0.9, edition 2024 (existing stack). No new crates.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` must pass; add tests for hit testing, each gesture's reaction and stacking.
- README key list and `--help` updated for mouse and `--no-mouse`.
- Refresh the installed binary (`cargo install --path . --force`) after building.

## Acceptance criteria
- [ ] R1: `squid-pet --help` lists `--no-mouse`; with it, selecting text in the terminal works as before.
- [ ] R2: quit via q, Esc and Ctrl-C; the shell afterwards has no stray mouse escape output when the mouse moves.
- [ ] R3: in tmux headless capture, inject click/drag over water cells → no hearts, no message; over squid cells → reaction.
- [ ] R4: a drag of 20 cells shows hearts along the path in the next capture, none trailing after release+1 s.
- [ ] R5: click on the head → bounce visible across 2–3 frames, one heart, "Boop!".
- [ ] R6: drag → eyes closed, blush, lean toward pointer column, nearby tentacles curled, "Blub blub ♥".
- [ ] R7: wheel over squid → tentacle ripple, no hearts/blush, "Hehe~".
- [ ] R8/R9: drag off the squid stops hearts; right-click and hover do nothing.
- [ ] R10/R11: 20 rapid boops produce no more than the capped reaction level; `f` during a drag still drops a fish.
- [ ] R12: with two squid-pets running, stroking the guest gives it hearts in its color; owner terminal unchanged.
- [ ] R13: resize during a drag → no panic, hit area follows new size.
- [ ] R14: `--solo --seed 42` frame captures match the current build with no mouse input.
- [ ] R16: 300×90 screenshot shows round eyes inside the head with proportionate shine.
- [ ] Tests, clippy, fmt pass; installed binary byte-identical to `target/release/squid-pet`.

## Amendments
- 2026-10-08 "Nothing happens when I ruffle the mantle. The tentacles work, though" / mantle scroll should do "Both"
  - [x] (user) Scrolling the wheel over the mantle/head makes the mantle visibly ripple/wobble under the pointer and also flutters the tentacles, with "Hehe~", no hearts, no blush. Scrolling over the tentacles behaves as now.
    Replaces: R7 "tentacles under and beside the pointer ripple" (now applies to the whole squid hit area)
