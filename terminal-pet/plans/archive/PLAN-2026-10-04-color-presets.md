# Spec: `squid-pet --color <preset>` — recolor the squid, with presets, random, and a `c` key that fades between them

## Ask
"I want to add an option to change the color of the squid with a flag"

Answers:
- Flag input: Presets + random (named presets plus `--color random`, picks a preset each launch, respects `--seed`)
- Scope: Body + blush (mantle, arms, pale accents and the pet-blush flush; eyes, hearts, bubbles, seaweed, waves, ink unchanged)
- Right result: Looks like a real squid (light/dark shading, not flat); Matches the name (in truecolor and 256-color); Bad input is clear (unknown name errors, lists choices, exits); Default unchanged (no flag = today's red-orange)
- Persistence: Flag + in-app key (flag sets starting color, `c` cycles presets while running)
- Presets: red (default); purple, blue, pink; green, gold; ghost (pale white); "yellow with blue circles"
- Random: Pick once, show name (e.g. "I'm purple today!")
- Cycle key: Fade + name shown (blend over ~0.5 s, name in feelings line)
- NO_COLOR: Accept, stay mono (flag still validated; `c` does nothing visible)
- Yellow-with-circles name: blue-ringed
- Circles placement/look: "Like the squid of that color"
- Circles behavior: Glow brighter on pet/play
- Ring density: "See previous" (i.e. like the real animal)

## What to build
Add a `--color <name>` flag to `squid-pet`. Each preset is a full body palette (mantle, arm, pale accent, blush) with the same light/dark structure as today's red-orange, so the squid still looks shaded. `--color random` picks one preset at launch (deterministic with `--seed`) and announces it in the feelings line. Pressing `c` while running fades the body palette to the next preset over about half a second and shows its name. The `blue-ringed` preset makes the squid look like a blue-ringed octopus: yellow-ochre skin with blue rings spread over the mantle and arms, attached to the body, which flash bright electric blue during pet and play. Unknown names error out with the list of valid names. No flag gives exactly today's squid.

## Facts
- Current code (read `src/art.rs`, `src/main.rs`): body colors are constants `MANTLE (0xB5,0x40,0x1F)`, `ARM (0xD4,0x52,0x1E)`, `PEACH (0xE8,0xA0,0x80)`, `FLUSH (0xFF,0x5A,0x2A)`; other scene colors (EYE, EYE_RING, HEART, BUBBLE, WEED, WAVE, INK, FOOD, DIM) are separate. Args are parsed by hand in `main.rs` (`--ascii`, `--seed N`, `-h/--help`; unknown args exit 2). Truecolor vs 256-color vs mono is chosen in `main.rs` (`NO_COLOR`, `COLORTERM`). The previous spec shipped with every criterion met (archived eval, 2026-10-02/04); nothing is carried over as unmet.
- Blue-ringed octopus look (web search: Wikipedia "Greater blue-ringed octopus", thecephalopodpage.org, Physics Today "How the blue-ringed octopus flashes its rings"): skin yellow-ochre to light brown; about 60 blue rings over mantle and arms; rings are iridescent blue with dark brown edges; when threatened they flash bright, fully shown in about 0.3 s.

## Requirements
1. `--color <name>` is accepted anywhere among the args, also as `--color=<name>`. Names are matched case-insensitively. (user: flag; default: syntax)
2. Valid names: `red`, `purple`, `blue`, `pink`, `green`, `gold`, `ghost`, `blue-ringed`, `random`. Cycle order for `c` is that list order without `random`, wrapping from `blue-ringed` to `red`. (user: presets; default: order)
3. No `--color` flag, or `--color red`, draws exactly today's colors (same RGB values for every element). (user)
4. Each preset defines mantle, arm, pale accent (today's PEACH role) and blush (today's FLUSH role). In each preset the mantle is darker than the arms, the accent is clearly lighter than both, and the blush is a brighter, more saturated shade of the body hue. Eyes, eye rings, hearts, bubbles, seaweed, waves, ink, food and text colors do not change. (user: body + blush; default: shading rule)
5. Each preset's hue reads as its name: purple is violet, blue is mid/deep blue, pink is rose/magenta-pink, green is a clear green, gold is warm yellow-gold, ghost is near-white with faint pink/blue tints (accent and blush still visibly different from the body). In 256-color mode each preset still maps to a color that reads as its name and differs from every other preset. (user)
6. `blue-ringed`: body is yellow-ochre (mantle darker ochre, arms lighter yellow), with blue rings drawn on the mantle and along every arm, about 60 in total at 120×40 and proportionally fewer on small terminals, spaced so yellow shows between them. Ring positions are fixed relative to the body and move, sway and scale with it; they do not flicker or re-randomize between frames. Each ring is a ring glyph (`o` in `--ascii` mode, a Unicode ring such as `◦`/`○` otherwise) in blue with darker brown cells around it where room allows. (user: "like the squid of that color"; default: glyphs, count)
7. `blue-ringed` flash: at rest the rings are a muted blue; when a pet or play reaction starts they ramp to bright electric blue within ~0.3 s, stay bright during the reaction, then return to muted. (user)
8. `--color random` picks one preset (never `random` itself) at launch using the same RNG seed as `--seed`, so the same seed gives the same preset. On launch the feelings line shows "I'm <name> today!" for about 2 s. (user)
9. Pressing `c` blends all body palette colors (and ring colors for `blue-ringed`) from the current preset to the next over ~0.5 s, and the feelings line shows the new name followed by "!" (e.g. "blue!") for about 2 s. Pressing `c` mid-fade starts a new fade from the current blended colors to the following preset. `c` does not interrupt feed/pet/play animations. (user: fade + name; default: mid-fade behavior)
10. Invalid name, or `--color` with no value: print `squid-pet: unknown color '<x>' (choose from: red, purple, blue, pink, green, gold, ghost, blue-ringed, random)` (or `missing value for --color` with the same list) to stderr and exit with code 2 without touching the terminal. (user: clear error; default: wording, exit code matches existing unknown-arg behavior)
11. With `NO_COLOR` set: `--color` is still validated (requirement 10 still applies), output stays monochrome, `c` changes nothing visible (no name shown). `blue-ringed` rings are not drawn in mono. (user: accept, stay mono; default: no rings/text in mono)
12. `--help` lists `--color NAME` with the valid names, and the keys line includes `c color`. README "Other commands" shows `squid-pet --color purple` and `squid-pet --color random`, and the keys sentence mentions `c`. (default)

## Constraints
- Stack: existing Rust crate (crossterm + ratatui + rand 0.9). No new dependencies; keep hand-written arg parsing.
- Truecolor/256-color fallback and `--ascii` rules from the existing app still apply to all new colors and glyphs.
- Idle CPU stays near today's level (≤2% in top); the fade and flash must not raise the frame rate when idle.
- `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` passes.

## Acceptance criteria
- [ ] Default unchanged: run with no flag and with `--color red` in tmux; captured escape codes (`capture-pane -e`) contain the same body RGB values as today (181;64;31, 212;82;30, 232;160;128) and the flush 255;90;42 during pet.
- [ ] Each of purple/blue/pink/green/gold/ghost launches; the body shows at least three distinct colors (mantle, arm, accent) and the user agrees each reads as its name in a truecolor terminal and with `COLORTERM` unset (256-color).
- [ ] `blue-ringed` at 120×40: yellow body with roughly 50–70 ring glyphs over mantle and arms; rings stay on the body while it swims and bobs across several captures; user says it looks like a blue-ringed octopus.
- [ ] `blue-ringed`: pressing `p` or `space` makes rings visibly brighter blue within ~0.3 s (compare escape codes before/after) and they return to muted after the reaction.
- [ ] `--color random --seed 42` shows "I'm <name> today!" and picks the same preset on three runs; different seeds give different presets across a handful of tries.
- [ ] Pressing `c` shows the next name ("purple!" after red) and captures taken ~0.25 s in show intermediate colors; after 8 presses from red it is back to red; spamming `c` does not crash or leave colors stuck mid-blend.
- [ ] `c` during a feed/pet/play reaction recolors without cutting the reaction short.
- [ ] `--color teal` and bare `--color` print the error with the valid list to stderr, exit code 2, terminal untouched.
- [ ] `NO_COLOR=1 squid-pet --color purple` has no color escapes; `NO_COLOR=1 squid-pet --color teal` still errors.
- [ ] `--ascii --color blue-ringed` output contains no non-ASCII characters, including during pet.
- [ ] `--help` and README mention `--color`, the names, and the `c` key.
- [ ] Idle CPU ≤2% in top with `--color blue-ringed`.
- [ ] test/clippy/fmt pass; tests cover name parsing (valid, case, invalid, missing), random-by-seed determinism, and that `red` equals the old constants.
