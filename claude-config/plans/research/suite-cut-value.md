# What the tests have caught, and why earlier rounds did not shrink the suite (2026-12-18)

Answers: which tests caught a planted fault or a real bug, which test files have no evidence of value, why earlier test-speed plans deleted almost nothing, which repo rules stop a test being deleted, what red CI runs were caused by.

Researcher, main at 4e8cb43, 9:38 PM ET. Scratch scripts `/tmp/claude-1000/s/903623845586/scratchpad/map.py`, `cls.txt` (may be gone).

## Fault patches and what caught them

- 93 patches in 28 folders under `test/faults/`, none stale (`git apply --check` printed nothing): autopilot 10, phone-pictures 5, 3 in each of the other 26. No fault folder: judge-loop, release-tools, pyhost, records, phone-mac-tool, rerun-mac, wsl-real.
- Last full fault run on disk: 2026-12-06 6:35 PM ET at c382d7c, "caught 72 of 72", 6 mac-only, autopilot "0 of 3 faults planted" (`test/results/faults.txt`, `fault-catches.txt`). `TESTING.md:8` still says "78 of 78" from 2026-11-28.
- `fault-catches.txt` names 80 distinct tests (about 10% of 795). 43 of 124 test files hold a catching test; 81 files holding 462 tests are never named. Caveat: a fault run starts only the tests of the fault's own feature, and the file is older than later renames.
- Largest never-named files: autopilot-run (17 tests), autopilot-report (16), run-agent-schedule (13), run-agent-targets-quick (13), test-run-change (13), release-tools quick (13), run-agent-rules-quick (12), evaluator-layout (12), run-agent-start-folder (11), judge-loop-number (10), run-agent-trust (10).
- Other recorded value: 12 old bugs replayed "red 12 of 12" (`test/results/escapes.txt`, 2026-11-28); 17 `escape:` tags and 30 `standin:` tags.

| feature | tests | files | files with a catching test |
|---|---|---|---|
| run-agent | 179 | 23 | 3 |
| evaluator-tools | 73 | 8 | 3 |
| autopilot | 68 | 8 | 0 (10 patches, none recorded caught) |
| install | 57 | 16 | 7 |
| test-runner | 55 | 12 | 4 |
| judge-loop | 42 | 7 | 0, no patches |
| phone-pictures | 31 | 7 | 0 recorded (faults were mac-only) |
| release-tools 13, pyhost 8, records 8, phone-mac-tool 4, rerun-mac 4, wsl-real 4 | | | 0, no patches |

The other 20 features have 3 to 29 tests each in 1 to 2 files, all named.

## Real defects found by tests

- 327 non-merge commits since 2026-11-01: 120 touch only `test/`, `.github/` or `bin/release/` (at least 54 about timing, flakiness, limits, skips, stand-ins, hangs, speed or cache); 185 touch shipped code. Counts are from commit wording.
- One commit says tests found bugs: dfaf589 (unlock time, macOS pane tree, term-open). About 20 more fix platform defects CI exposed: f234bf0 (Windows CRLF, status line), 255f368 and 6889914 (Windows paths), 3255399 (status line UTC), 20db16d (bash 3.2), acdf0fc (Mac scroll bars), 782ccc4 (two jobs one id), c94af13, b616b19 (setsid on macOS), 2ce6341 (UTF-8 on Windows), a030e88, ed031af, 53afb93, d6dd523, 499a98d, 031477b.
- Almost all are Windows or macOS portability, found by CI, in install, statusline, run-agent, phone-pictures and assistant.

## Red CI runs by cause

- Of 13 failures read on 2026-12-16, 2 to 3 were defects in shipped files; about 10 were the tests or the runner (`plans/research/ci-red-fix-or-replace.md`, "Verdict per failure").
- Weekly run of Dec 14: 70 of 300 failed, 69 on test bugs.
- 2026-12-17 to 18: about 16 red or lost runs from tests, runners or infrastructure against 2 to 3 product defects. Today 3 of main's 7 runs were red, none from a shipped file.

## Rules that keep tests or grow the suite

- `TESTING.md:7` "a feature whose last test is deleted fails the run"; `test/run:169`, `:220`.
- `TESTING.md:8` "a test that stays green when its feature is broken proves nothing".
- `TESTING.md:9` "a past error's test must fail again when its fix is taken out".
- `TESTING.md:12` and `ARCHITECTURE.md:45` "Stand-ins in the quick tier must be compared with the real tool in the machine tier".
- `TESTING.md:73` "a bug that reached a real machine adds `,escape:<bug>`".
- `.claude/CLAUDE.md:28-29` "Add the test first, as `TESTING.md` says, and see it fail".
- `ARCHITECTURE.md:44` "Different behaviours are never merged; a test is deleted only when a named test covers it".
- `ARCHITECTURE.md:60` to-do: "Plant faults for the usage guard; compare the five unchecked stand-ins … with the real tools".
- `test/run:908-924`: the budget is 120 s while the quick tier uses 43 to 59 s, so it stops nothing.
- `agents/worker.md`, `evaluator.md`, `planner.md` hold no rule about tests.

## Earlier plans on test time

- 2026-12-06 "quick tests under 2 minutes": user "I want to drastically speed up the testing suite… A fast test is the only good test." R7 "A test is deleted only when another test asserts the same behaviour on the same inputs." Result: 172 moved, 0 deleted; user: "None deleted seems that we didn't try very hard in that regard".
- 2026-12-06 "fewer, merged tests": user "Deleting and merging is the main thing now". R4 kept the fastest among tests failing for the same faults; "A test that fails for no fault was kept". Result: 66 of 614 deleted, 558 left; one deletion lost a catch and was restored (91cae80).
- 2026-12-17 "ci-green fix causes": user "If they don't actually catch any issues and are just red, remove the tests or replace them"; "No limits raised, no new skips".
- 2026-12-17 current plan: user "The testing suite needs to be rethunk; our tests should not take that long. Best would be under a second". R10 "the same test names and assertions". Suite went from 558 to 795.
- Last worker round: speed came from choosing fewer files (core 8 files to 2, three `# heavy` files, "48 heavy tests of test-runner" left out); counts unchanged, tests added with each fix, none deleted.

## Why the suite stayed at 795

Every plan let the worker delete a test only when it was redundant, never when it had no value; the repo's rules say the same (`ARCHITECTURE.md:44`, `TESTING.md:7`); the targets were seconds, never a count. The worker moved tests and added one per fix, and the suite grew from 558 to 795 in 12 days.

## Leftovers

- `stash@{0}`: one line `# x` appended to `statusline.sh`, from timing an edit.
- `hooks/usage-guard/test.sh.bak` (Nov 30): `test.sh` from before the noon-ET clock fix; 9 lines differ.
- `wiki/` is 4 commits ahead of origin/master (3341a8f, 51f0500, 9a2e3c5, b4261e4) and has an untracked `AI-Tells.md`.

## Earlier practices that apply

- Keep rule: planted fault turns it red, or `escape:`, or `standin:`; else a deletion candidate: `plans/research/ci-red-fix-or-replace.md`, "How this repo decides a test is worth keeping".
- CI waits were 257 min against 46 local: `plans/research/test-wait-worker-sessions.md`, "Totals".
- Before deleting, write down the unique checks lost; there, removing 50 slow tests took a run from 38 s to 1.13 s: `/home/jaxon/files/terminal-pet/plans/research/check-speed.md`, "Slow dog tests".
