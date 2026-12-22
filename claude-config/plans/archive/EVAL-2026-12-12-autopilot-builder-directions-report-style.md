# Eval — 2026-12-09 — Autopilot builders get different directions at each phase start, and REPORT A's style becomes the base report style
Verdict: ship

**Answer:** The work can ship, because every criterion passes and you said both new parts work.
<!-- no-flash: PASS (2 window(s) hidden before first paint, max exposure 0 ms, 2963 zlog samples over 296.2 s, 2 run window(s) never on-screen before their show) -->

## Fix next
**Answer:** Nothing needs fixing.

- No criterion failed in this round, and you raised nothing new.

## Criteria
**Answer:** All 10 criteria pass, and this round settled the two about EVAL.md.

- [x] I drew a sample EVAL.md as six phone screens with the new tool, and you said "Works" when asked whether each screen opens with a banner, a title and an Answer sentence. <!-- PASS Amendment 2026-12-09 (EVAL.md as screens); md2screens.py --check: "screens: 6, each opening with its Answer"; phone-shot.sh pictures plans/eval_r43_view/shot-p1..p6.png 780x692, 858, 1374, 1056, 590, 950; hidden: 591720 906 906 EVAL screens 297602776 - Mozilla Firefox (create 453 453); shown: 591720 EVAL screens 297602776 - Mozilla Firefox 1030 0 1530 1400; elapsed 7.46 s (answer -> shown); question emitted 14:36:13.654 ET (shown -> question 3.95 s); this question also carried the Ask -->
- [x] I showed the evaluator's phone-path instructions, and you said "Works" when asked whether they show you EVAL.md's screens as pictures after it is written. <!-- PASS Amendment 2026-12-09 (phone pictures); agents/evaluator.md lines 150-162 via file-page.sh; hidden: 395116 1203 1203 evaluator.md fp-dmsq2v - Mozilla Firefox (create 515 515); shown: 395116 evaluator.md fp-dmsq2v - Mozilla Firefox 1030 0 1530 1400; elapsed 7.28 s (answer -> shown); question emitted 14:37:46.562 ET (shown -> question 5.14 s) -->
- [x] The phone-picture tests passed, including the ones that draw the screens and refuse a malformed EVAL.md. <!-- PASS; test/run --only phone-pictures: PASS 23 tests (plans/eval_r43_phone.log) -->
- [x] The agent file tests passed, so the direction-setter still has medium effort and numbered steps. <!-- PASS R14; test/run --only agent-prompts: PASS 12 tests (plans/eval_r43_agents.log) -->
- [x] Each builder gets its own direction before every phase, and equal directions stop the run, as the last eval found. <!-- PASS R1-R4, R3; carried from the 2026-12-09 eval, code unchanged since -->
- [x] Restarts work as before, and the saved fault run caught both restart faults among 10 of 10. <!-- PASS R5; plans/tmp/faults-autopilot-2026-12-09-1246-ET.txt -->
- [x] The report has a "Directions tried" screen per phase and every screen opens with an Answer, as the last eval found. <!-- PASS R7-R11; carried -->
- [x] Each evaluator question opens with one plain sentence, as you saw in this round's two questions. <!-- PASS R12 -->
- [x] The real run gave builders clearly different directions and first versions, as you judged last round. <!-- PASS Amendment "Yes, require it"; run 1209-be6e -->
- [x] The full test run was not repeated here, because your eval notes say not to; the worker reports it passed 31 tests. <!-- PASS per worker on dda2257; not rerun per EVAL_NOTES.md -->

## User said
**Answer:** You gave two answers in this eval, both "Works".

- About the sample EVAL.md drawn as phone screens, you said "Works".
- About the phone-path instructions for showing those screens, you said "Works".
