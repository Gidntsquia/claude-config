# Eval — 2026-12-06 — Fewer, merged tests and a change run under 10 s with the machine loaded
Verdict: ship
no-flash: not measured (`evshow.sh noflash` crashed: UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 486 of history)

## Fix next
- None for this plan. Side note: `evshow.sh noflash` crashes on the history file's non-UTF-8 window title (the `x` in "780x1688").

## Criteria
- [x] Done 1 / R1–R2 — PASS — carried from the last eval (heavy-starts table; one `ra_file_server` in `setup_file`).
- [x] Done 1 / R3–R6 — PASS — carried; fault-catches.txt rewritten 18:35 ET by the full faults run.
- [x] Done 2 / R7–R11 — PASS — carried (docs edit 26 tests, run-agent edit prints `left out: 130 heavy tests of run-agent`).
- [x] Done 2 / R12–R14 — PASS — carried (Deadlock open: 3.1, 3.1, 2.8 s). Not run again because EVAL_NOTES says not to.
- [x] Done 3 / R15–R16 — PASS — carried (`FAILED time: run took 3 s (limit 1 s)`).
- [x] Done 4 / R17–R18 — PASS — test/results/faults.txt (one run) ends `caught 72 of 72`, 6 distinct `mac-only` lines; `test/run all` exit 2.
- [x] Done 5 / R19–R21 — PASS — user: "Works" (screen 1 opened in Firefox, verdict first; also the Ask).
      hidden: 198506 250 266 test-speed-screen1-729599.png (PNG Image, 780x1688 pixels) - Scaled (57%) - Mozilla Firefox (create 250 266)
      shown: 198506 test-speed-screen1-729599.png (PNG Image, 780x1688 pixels) - Scaled (57%) - Mozilla Firefox 1030 0 1530 1400
      elapsed 4.51 s (answer -> shown)
      question emitted 19:46:00.601 ET (shown -> question 2.91 s)
- [x] Amendment (openers open while Deadlock runs) — PASS — the item opened and showed in Firefox; Deadlock was closed during this eval (game-guard exit 1), so the game case rests on stand-in tests: `win-app opens Firefox while a game is running` and `win.sh shows a window while a game is running` both ok (plans/eval_r63_game.log).

## User said
- (none beyond "Works")
