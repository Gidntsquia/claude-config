# Eval — 2026-10-04 — `squid-pet --color <preset>`
Verdict: ship

## Fix next
Nothing.

## Criteria
- [x] Default unchanged — PASS — no flag and `--color red` both show 181;64;31, 212;82;30, 232;160;128; flush 255;90;42 present during pet.
- [x] Presets read as names — PASS — each shows 3+ distinct body colors (e.g. purple 106;42;158 / 138;68;196 / 216;180;240); user: "Works" (truecolor and 256-color).
- [x] blue-ringed look — PASS — ochre body, 61–63 ring glyphs across 3 captures over 7 s, rings on mantle and arms; user: "Works".
- [x] blue-ringed flash — PASS — rings 52;88;168 → 16;144;255 at 0.3 s after p and after space; back to 52;88;168 6 s later.
- [x] random + seed — PASS — seed 42 ×3 = "I'm purple today!"; seeds 1/2/3/7/99 gave ghost/red/gold/pink/blue-ringed.
- [x] c cycle — PASS — names purple!→…→red! in order over 8 presses, intermediate RGB at 0.25 s; 30 quick presses ended on ghost (correct, 30 mod 8) and colors were stable afterwards.
- [x] c during reaction — PASS — f/p/space reactions lasted about as long with c as without; user: "Works".
- [x] Bad input — PASS — `--color teal`, bare `--color`, `--color=TEAL` print the list to stderr with 0 bytes on stdout; exit 2 (checked with NO_COLOR teal).
- [x] NO_COLOR — PASS — purple: 0 color escapes, no name after c; blue-ringed: 0 rings; teal still errors.
- [x] --ascii blue-ringed — PASS — 0 non-ASCII chars during pet and play; 66 `o` rings.
- [x] --help/README — PASS — both list `--color`, the names, and `c`.
- [x] Idle CPU — PASS — 0.8% (top, 5 s, blue-ringed).
- [x] test/clippy/fmt — PASS — 14 tests incl. color_parsing, random_is_deterministic_and_varies, red_is_the_old_constants.

## User said
"What are the commands for running it"
"I get this error: squid-pet --color blue / squid-pet: unknown argument '--color' (try --help)" (old binary from 2026-10-02 in ~/.cargo/bin; reinstalled at the user's request)
"Update the installed copy"
