# Eval — 2026-12-06 — Quick tests under 2 minutes, the full suite under 10 and only for a release
Verdict: replan
phone path

## Fix next
1. User: 80 s per quick run is too slow; it must run "extremely quickly, even on a loaded machine" (see User said).
2. User: "The quick tests shouldn't fail when the machine is loaded" (limits are wall-clock; doc's "Not fixed here" says a busy machine fails runs).
3. User: "None deleted seems that we didn't try very hard in that regard" (doc: 172 moved, 0 deleted, covering test "none" for all).
4. Speed on a loaded machine was never measured; the one loaded run (worker notes) gave `FAIL 9 of 416` on limits, no time recorded. The doc's "Sum: 1323 s before, 837 s after" reads as run time (user read 837 s as the quick run).
5. `bin/release/faults --release` gives `caught 72 of 78` on Linux (worker notes), not 78 of 78.

## Criteria
- [ ] Done 1 / R1–R8 — FAIL (user) — doc says 333–352 s -> 79–80 s; not rerun (EVAL_NOTES: no suite runs); user: "It's still too slow. That's way over the limit". plans/phone/r61/02-table-p1..p4.png 780x1688 x3, 780x414
- [ ] Done 2 / R9 — not run here (EVAL_NOTES); worker claims `PASS 636 tests`, 6m20.6s.
- [ ] Done 2 / R10 — FAIL — worker notes: `caught 62 of 78`, after fixes 72 of 78 on Linux; repeat `agreed 10 of 10` (claim, not rerun).
- [x] Done 3 / R11–R13 — PASS — all, machine, docker, faults, repeat 10: `release-only: add --release`, rc=2, 0.015–0.023 s; `test/run --only test-runner` `PASS 66 tests` in 34 s; TEST_JOBS defaults to cores (test/run:242). `CI=true test/run machine` not run (EVAL_NOTES).
- [ ] Done 3 / R14 — not rerun; bin/release/faults:109 prints per-feature line; worker: install ran 94 tagged tests.
- [ ] Done 4 / R15–R16 — R16 PASS (install.yml:73-74: 5/60 Linux, 15/180 else); R15 not decided: `TEST_MAX_TEST_S=1 test/run --only test-runner` tripped nothing (`PASS 66 tests`); a 6 s scratch test needs a file outside plans/.
- [ ] Done 5 / R17–R18 — FAIL (user) — six causes, practice, table, moved list, "Deleted: None" all present; user on deleted list: "None deleted seems that we didn't try very hard in that regard". plans/phone/r61/03-lists-p1.png 780x1688, -p2.png 780x1082
- [ ] The Ask — FAIL (user) — Report A (plans/phone/r61/01-wrong-p1..p3.png 780x1688 x2, 780x1058); user: "The quick tests shouldn't fail when the machine is loaded".
- [x] Also line — PASS — `grep -n "repeat 10" TESTING.md` empty (rc=1); records check not rerun (part of test/run).

Pictures: extracts of docs/test-speed.md with a REPORT banner on the first part only (phone-shot has no per-part banner).

## User said
- "The quick tests shouldn't fail when the machine is loaded"
- "It's still too slow. That's way over the limit"
- "None deleted seems that we didn't try very hard in that regard"
- "The report says 837 seconds for the quick test, not 80 seconds"
- Asked if 80 s is fast enough: "What's the speed on a loaded machine?"
- "The quick tests need to run extremely quickly, even on a loaded machine. 80 seconds is still too slow. If we need to take 80 seconds every time we make even a small change, it will take forever to implement anything"
- "I also want the report to be in the new format that we're working on in the new workflow that we implemented in the last plan" (said about docs/test-speed.md, after seeing Reports A–C)
