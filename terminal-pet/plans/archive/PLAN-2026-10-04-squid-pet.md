# Spec: `squid` — a full-screen colored ASCII giant squid pet for the terminal (Rust)

## Ask
"I want to create an ASCII "pet" that prints characters to a terminal to make an animated animal. I want the pet to be a squid. I want the squid to take up the entire terminal screen. I want to be able to start the pet with one easy command. I want to be able to feed, pet, and play with the squid. I also want it to be colored. It should run quickly and use best practices"

Answers:
- Core loop: Reactive toy, no state (no persistence, no decaying needs)
- Input: Single keys while running
- Right result: Fills terminal at any size, no flicker; Reacts visibly to each action; Low CPU at idle; Clean install & run
- Language: Rust + crossterm/ratatui
- Reactions: Feed = food drops, tentacles grab it, squid puffs up; Pet = blushes, closes eyes, hearts float up; Play = ink cloud burst / squid darts around; Status/feelings text line
- Idle: Tentacles sway + gentle bob; Bubbles rising; Water/seaweed background; Random idle behaviors
- Color: "Squid should be orange/red -- the same color as a giant squid"; "Look at the color of this guy: <natgeo giant squid photo>"
- Background: Black/default terminal background
- Blush: Brighter red-orange flush on cheeks/mantle
- Scale/run: Squid scales to fill terminal; Also provide prebuilt release binary

## What to build
A single Rust binary named `squid`. Running it takes over the terminal (alternate screen, raw mode, hidden cursor) and draws a giant squid in red-orange on the terminal's own background, sized to fill the window. It idles with swaying tentacles, bobbing, blinking, bubbles, and dim seaweed/wave lines, and occasionally does a random idle behavior. Pressing `f`, `p`, or `space` plays a distinct feed, pet, or play animation with a short feelings line; `q`/Esc/Ctrl-C quits and restores the terminal cleanly. Nothing is saved to disk. Frame-rate limited so idle CPU is near zero; redraws on resize without flicker.

## Facts
- Reference photo viewed (NatGeo giant squid, provided by user): mantle and arms are a rust/brick red-orange (≈ `#B5401F`), arms slightly brighter orange-red (≈ `#D4521E`), suckers/underside pale peach (≈ `#E8A080`), eye dark with a white highlight. No pink, no magenta.
- crossterm supports alternate screen, raw mode, resize events, truecolor and 256/16-color fallback; ratatui supports double-buffered diff rendering (only changed cells written), which is what prevents flicker.

## Requirements
1. (user) One command starts it: `squid`. Installable with `cargo install --path .`; README shows this one line and how to build `cargo build --release` for a prebuilt binary at `target/release/squid`. A release artifact for Linux x86_64 is produced by a documented command or CI workflow.
2. (user) On start: alternate screen, raw mode, cursor hidden. On quit (`q`, `Esc`, or Ctrl-C) and on panic: terminal fully restored (no scrollback garbage, cursor visible, raw mode off).
3. (user) The squid fills the terminal: sprite is generated to span ~80% of terminal rows and is horizontally centered. It is generated procedurally or from ≥3 size tiers (small ≤24 rows, medium, large) so it looks correct at 80×24 up to 300×80. Minimum supported size 40×12; smaller shows a centered "terminal too small" message.
4. (user) On resize, the squid is regenerated for the new size and redrawn within one frame.
5. (user) Colors: squid mantle rust red-orange, arms/tentacles brighter orange-red, suckers/underside pale peach, per Facts. Eyes: large, dark pupil with white highlight. Ink black/dark grey, hearts red, food orange-ish/white shrimp, bubbles light cyan, seaweed dim green, wave lines dim blue. Truecolor by default; 256-color fallback if `COLORTERM` lacks truecolor; `NO_COLOR` respected (monochrome). Background is the terminal's own (no fill).
6. (user) Idle animation, continuous: tentacles sway in a wave pattern; whole squid bobs 1–2 rows on a slow cycle; eyes blink every 3–7 s. Bubbles (`o`, `O`, `°`) spawn near the squid and drift upward until off-screen. Bottom 1–3 rows show dim seaweed and `~` wave lines. Every 10–25 s a random idle behavior plays: yawn, look left/right, or small self ink puff.
7. (user) Keys: `f` feed, `p` pet, `space` play, `q`/`Esc` quit. A one-line bottom bar lists them. Keys pressed during an animation queue or restart that animation (no dropped input; never crashes).
8. (user) Feed: a shrimp/fish glyph sprite falls from the top to the squid, tentacles curl to grab it, squid body widens for ~1 s, then returns to idle. Feelings line: e.g. "Yum!"
9. (user) Pet: eyes become closed happy arcs, mantle/cheeks flush to a brighter red-orange, 3–6 heart glyphs float up from the squid and fade over ~2 s. Feelings line: e.g. "Blub blub ♥"
10. (user) Play: squid squirts a dark ink cloud, darts to a random spot on screen, then glides back to center over ~2 s. Feelings line: e.g. "Wheee!"
11. (user) Feelings line appears under the squid (above the key bar) for the duration of a reaction, then clears. Each reaction visibly starts within 100 ms of the keypress.
12. (default) Frame loop runs at a fixed ~15–20 fps using event polling with timeout (no busy loop). Rendering uses a diff buffer so unchanged cells are not rewritten.
13. (default) Logic is deterministic given a seed; animation state is a plain state machine (Idle, Feeding, Petting, Playing, IdleBehavior) with unit tests for transitions and for sprite generation at several sizes.
14. (default) No state is persisted; no files written; no network.

## Constraints
- Rust stable, crossterm + ratatui (or crossterm alone); no other runtime deps beyond rand.
- `cargo clippy -- -D warnings` and `cargo fmt --check` pass; `cargo test` passes.
- Startup to first frame under 100 ms on a release build.
- Works on Linux terminals (WSL2 included); must not assume a specific font beyond basic Unicode box/arc glyphs with an ASCII-only fallback flag `--ascii`.

## Acceptance criteria
- [ ] `cargo install --path .` then `squid` launches full-screen; `q` restores the terminal with no leftover output (`tput` state normal, cursor visible).
- [ ] At 80×24, 120×40, and 200×60 the squid spans ~80% of rows and is centered; resizing live redraws without tearing or flashes.
- [ ] Squid is visibly rust/red-orange like the reference photo; background is the terminal's own.
- [ ] Idle: tentacles sway, body bobs, eyes blink, bubbles rise, seaweed/waves at bottom; a random idle behavior occurs within 30 s of watching.
- [ ] `f`, `p`, `space` each produce the described distinct animation and feelings line within 100 ms; mashing keys never crashes or garbles the screen.
- [ ] `top` shows the idle process at ≤2% CPU.
- [ ] `NO_COLOR=1 squid` runs monochrome; `--ascii` runs without Unicode glyphs.
- [ ] `cargo build --release` produces `target/release/squid`; README documents the install, build, and release-binary steps.
- [ ] `cargo test`, `cargo clippy -- -D warnings`, `cargo fmt --check` all pass.
