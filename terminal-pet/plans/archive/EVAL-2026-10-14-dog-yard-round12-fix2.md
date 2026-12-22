# Eval — 2026-10-14 — dog sits on the lawn; nap eyes as dark u lids; --nap flag (round 12 fix)
Verdict: rerun worker

## Fix next
1. R11: wiki `dog-nap-in-house` image is stale. Wiki master edaaaa3 (15:07 ET) predates the eye-slit fix 2848df2 (15:54 ET), so the image still shows the old eyes. WORKER_NOTES says it was not re-shot.

## Criteria
- [x] R1, R2: PASS. 120x40 capture: paws on h−4, dog centered, horizon about 55% with tufts behind. Live 122x56, user: "Works" (elapsed 4.47 s (answer -> shown); question emitted 19:08:22.608 ET (shown -> question 2.71 s)). Same item carried the Ask.
- [x] R3, R4: PASS. Shadow row and front tufts unchanged since round 12, when they passed; same live view as above.
- [x] R5: PASS. Fetch frames t1–t6 have paws on the ground row; `nap_goes_into_the_doghouse` and `nap_walk_…` pass.
- [x] R6: PASS. Captures at 60x20, 80x24 and 122x56 show nothing clipped. Layout code unchanged since round 12, when the user passed it.
- [x] R7: PASS (user's call). The eyes are dark half-block slits, not a `u`. Live nap 122x56, user: "It does look like closed eyes now, though it's not a "U"" (elapsed 5.75 s (answer -> shown); question emitted 19:07:20.204 ET (shown -> question 2.80 s)). Asleep stills at 3 sizes, user: "No eyes at all in the small pictures, I suppose that's fine" (elapsed 4.5 s (answer -> shown); question emitted 19:08:00.104 ET (shown -> question 2.89 s)).
- [x] R8: PASS. The diff since round 11 only turns the `body.closed || body.blink` branch into an `else if` after the new nap branch; the blink drawing itself is unchanged.
- [x] R9: PASS. `--nap` 120x40 starts with Z/z above the house; after `f` the dog is awake; `--pet cat --nap` draws the cat room normally.
- [x] R10: PASS. No diff in cat.rs, cat_art.rs or art.rs; 96 tests pass, including golden and visitor tests; clippy rc=0; fmt rc=0.
- [ ] R11: FAIL. Wiki origin/master is edaaaa3, with no re-shoot after the eye fix (see Fix next). Docs and the show order are fine.

## User said
- "It does look like closed eyes now, though it's not a "U""
- "No eyes at all in the small pictures, I suppose that's fine"
