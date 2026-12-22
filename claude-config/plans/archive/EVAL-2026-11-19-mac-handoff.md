# Eval — 2026-11-19 — Mac handoff
Verdict: ship
no-flash: FAIL (not produced: `evshow.sh noflash` crashed with `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xfa in position 1377: invalid start byte` reading the history; zlog not judged)

## Fix next
- None. The test count is off by one (314/1) because main moved during the round; you accepted that ("Ship as is").

## Criteria
- [x] Done 1 / R1–R5 — PASS — ls-remote 085954c; merge-base empty (rc=1); main status clean outside plans/; 103 files, all named files present, research 2, archive 6, memory 4 (identical to local), plans/archive 79, 0 PNGs, no eval log outside plans/archive; PLAN/EVAL identical to the v1-3 archive copies. (plans/eval_r57_checks.log)
- [x] R6 — PASS — own secret grep over a `git archive` of the branch: 0 files, 0 named/oversize files.
- [x] Done 2 / R7–R9 — PASS — user: "Works". Every table row has `on GitHub: ` or `stays on this PC: ` (only header rows matched neither); branch copy == plans copy; sibling counts agent-eval-experiment 16, assistant-agent 77 (no remote), base-context-cleanup 6, curling_simulator 20, as the worker's before-counts.
      hidden: 2818110 453 453 LEFT-BEHIND.md fp-246emr - Mozilla Firefox (create 219 234)
      elapsed 2.6 s (answer -> shown)
      question emitted 23:04:13.530 ET (shown -> question 3.16 s)
- [x] Done 3 / R10–R12 — PASS (accepted by the user) — log ends `all checks passed` and `handoff files in place`, config sha unchanged (f423d499…), test.sh line is `314 passed, 1 failed` because main moved; user: "Ship as is".
- [x] Done 4 / R13–R18 + Ask — PASS — user: "Works" to "does this do what you wanted, a checklist that lets your Mac continue this repo and the 1.3 promotion?". URL returns 200; steps 1–15 each have a "You should see" line; "What is open" heading present. Mac-only steps not runnable here.
      hidden: 524394 453 453 claude-config/MAC-SETUP.md at mac-handoff � Gidntsquia/claude-config � GitHub - Mozilla Firefox (create 234 234)
      elapsed 2.47 s (answer -> shown)
      question emitted 23:05:52.649 ET (shown -> question 3.05 s)
- Captures not read (both answers Works); paths under ~/.claude/local-tools/evshow.state/54d3e31b-9fc6-46c9-b851-45b81db30ef1/. Item 2's title had no random suffix (GitHub sets the page title).

## User said
- "Works" (LEFT-BEHIND.md), "Works" (MAC-SETUP.md).
- "Main moved because I did work on it in another branch. No worries on it"
- "Ship as is" (asked whether to accept 314 passed, 1 failed or rerun the worker)
