# Eval — 2026-10-14 — dog yard scaled to the chibi dog, plus a session stats card
Verdict: replan

## Fix next
1. Yard: the doghouse should sit in the background, and the dog should not go inside it except maybe to sleep. The whole yard is now a bit too big (live dog window, 122x56).
2. Nap: the dog's body is drawn in the door. The user wants at most its head showing, darkened, lower down, and more clearly asleep (nap frame from the current build).

## Criteria
- [ ] R1, R3–R5 yard sizes — FAIL — user: "The dog house should be in the background, and the dog shouldn't go inside of it except to maybe sleep. The environment is in general now a bit too big". Timing: elapsed 2.73 s (answer -> shown) for the next item; question emitted 12:24:03.539 ET (shown -> question 3.06 s).
- [ ] R2 nap in the door — FAIL — user: "Dog shouldn't be visisible except for maybe it's head, and it shold be darkened, lowered, and more clearly sleeping". Shown as a still in Firefox (rendered from the `snap_poses` nap frame) at the user's choice, after my pause of the live nap broke the terminal (user: "I can't see it, it's giving an error"). Timing: elapsed 4.22 s (answer -> shown); question emitted 12:29:00.543 ET (shown -> question 3.21 s). Earlier live try: elapsed 3.85 s, shown -> question 2.71 s.
- [x] R8–R10, R12 stats card — PASS — user: "Works" (after f×3, p, one click, one scroll notch and a 3 s drag, the card read Fed 3, Petted 1, Booped 1, Ruffled 1s, Scritched 3s). Timing: elapsed 2.73 s (answer -> shown); question emitted 12:25:30.072 ET (shown -> question 2.66 s).
- [x] R9 rapid boops — PASS (test) — `rapid_boops_are_capped_and_keys_still_work` passes and f×3 gave Fed 3. My headless 10-click run gave Booped 0 because my test harness sent press and release in a single write, and the app does not register that as a click.
- [x] R11 drag words — PASS — the cards read Scratched (cat), Scritched (dog) and Cuddled (squid). `--help` says "cuddle (squid) / scratch (cat) / scritch (dog)".
- [x] R12 Esc — PASS — Esc closed the card and the app kept running for all 6 runs.
- [x] R13 footer — PASS — every pet's footer shows `[i] info` and `age 0m 02s`.
- [x] R14 small/ascii/NO_COLOR — PASS — the card was intact inside the pane at 60x20, with `--ascii` (`+-|` border) and with NO_COLOR=1.
- [x] R6 80x24 / 60x20 — PASS — the footer is intact at both sizes and the props render (captures in plans/ev10_dog_*). This may change with the replan.
- [ ] R7 dog poses unchanged — BLOCKED — dog.rs changed by +379/-51 lines since 6c0df5b, and I did not review it. To decide: `git diff 6c0df5b HEAD -- src/dog.rs`.
- [x] R15 — PASS — 95 tests pass including the golden test `solo_seed_matches_old_build`; clippy and fmt are clean.
- [x] R16 visits — PASS (test) — `a_visitor_sits_beside_the_dog_clear_of_the_house_and_tree` passes.
- [x] R17 docs — PASS — wiki 44d871a is on origin/master with an "Info card" section, and the README lists `i`.

## User said
- "The dog house should be in the background, and the dog shouldn't go inside of it except to maybe sleep. The environment is in general now a bit too big"
- "I can't see it, it's giving an error:  (Image attached)"
- Picked "Still in Firefox" to judge the nap.
- "Dog shouldn't be visisible except for maybe it's head, and it shold be darkened, lowered, and more clearly sleeping"
