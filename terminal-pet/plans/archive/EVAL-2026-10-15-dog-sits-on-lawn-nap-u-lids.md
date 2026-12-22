# Eval — 2026-10-14 — dog sits on the lawn; nap eyes as dark u lids; --nap flag (round 12 fix 2)
Verdict: ship

## Fix next
Nothing.

## Criteria
- [x] R1, R2: PASS. `src/` is unchanged since 2848df2, which passed last round (user: "Works", live at 122x56).
- [x] R3, R4: PASS. Same source as last round, when they passed.
- [x] R5: PASS. Same source; 96 tests pass, including the nap walk tests.
- [x] R6: PASS. Same source as last round, when it passed.
- [x] R7: PASS (user's call, last round). Pushed wiki nap image, user: "Works". This item also carried the Ask. Timing: the watcher had timed out after an hour of idle, so `evshow.sh wait` showed the item itself and failed with `not shown` (not topmost). The item was reopened with a fresh title. `win.sh show` printed `shown: 24708516 WikiNapImage-7f4099` at about 20:51:35 ET, and a whole-display capture confirmed it. The question followed with no other step. There is no `evshow.sh history` line for this item because the show was done by hand.
- [x] R8: PASS. Same source; the blink code is untouched.
- [x] R9: PASS. Same source as last round, when it passed.
- [x] R10: PASS. No source diff; `cargo test` reports 96 passed (golden test included). Clippy and fmt both returned 0.
- [x] R11: PASS. Wiki origin/master = e727131 (19:10 ET), which re-shoots `images/dog-nap-in-house.png`. Dog.md documents `--nap`. WORKER_NOTES lists the show order.

## User said
- "Works" (wiki nap image)
- From last round: "It does look like closed eyes now, though it's not a "U""; "No eyes at all in the small pictures, I suppose that's fine"
