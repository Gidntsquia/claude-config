# Eval — 2026-10-02 — `squid`: full-screen colored ASCII giant squid pet
Verdict: ship

## Fix next
Nothing.

## Criteria
- [x] Launch + quit restores terminal — PASS — after `q` in tmux: the shell prompt comes back clean, cursor visible, alt screen off, stty shows icanon/echo.
- [x] Fills ~80% of rows at 80×24/120×40/200×60; live resize — PASS — 22/24, 36/40 and 52/60 non-blank rows; resizing live to 80×24 and 200×60 redrew right away. Wanders instead of staying centred (user asked for this in round 1). user: "Works"
- [x] Rust red-orange, terminal background — PASS — colours used are 181;64;31, 212;82;30 and 232;160;128; no background fills. user: "Works"
- [x] Idle animation + random behaviour within 30 s — PASS — user: "Works"
- [x] f/p/space reactions + feelings line within 100 ms; mashing safe — PASS — "Yum!", "Blub blub ♥" (with hearts) and "Wheee!" showed up within 0.1 s; 180 mashed keys, then a clean quit. user: "Works"
- [x] Idle CPU ≤2% — PASS — top: 0.8%.
- [x] NO_COLOR monochrome; --ascii no Unicode — PASS — no colour escapes with NO_COLOR=1; no non-ASCII characters with --ascii, including during pet.
- [x] Release build + README — PASS — target/release/squid built; README has the install, build and tarball steps and release.yml.
- [x] test/clippy/fmt — PASS — 8 tests pass, clippy -D warnings clean, fmt clean.
- Ask overall — user: "Yes, ship it"

## User said
- Look/fill: "Works"; Idle: "Works"; Reactions: "Works"; Overall: "Yes, ship it"
