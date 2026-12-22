# Spec: Fewer, merged tests and a change run under 10 s with the machine loaded

## Ask
"Replan based on plans/EVAL.md"
From that file, the user's words:
- "The quick tests shouldn't fail when the machine is loaded"
- "It's still too slow. That's way over the limit"
- "None deleted seems that we didn't try very hard in that regard"
- "The report says 837 seconds for the quick test, not 80 seconds"
- "What's the speed on a loaded machine?"
- "The quick tests need to run extremely quickly, even on a loaded machine. 80 seconds is still too slow. If we need to take 80 seconds every time we make even a small change, it will take forever to implement anything"
- "I also want the report to be in the new format that we're working on in the new workflow that we implemented in the last plan"

Answers:
- Limit for plain `test/run`, machine loaded: "Under 10 s loaded"
- What a change runs: "Core + touched light tests"
- Limits under load: "Keep testing wall time. It being too long is a fail". Reading confirmed ("Yes, that reading"): the limits stay clock seconds; over them on a loaded machine is a real failure, fixed by making the test faster.
- Loaded means: "Deadlock open at the same time". Reading confirmed ("Stand-in load, then you confirm"): with Deadlock closed the worker times with every core busy; the evaluator times it with Deadlock open.
- Deleting: "Option 1; I also want similar tests merged so that we don't have a bunch of tests all starting heavy processes themselves instead of opening it once and all testing on the same thing" (option 1: "Only extra catchers of a fault"). Reading confirmed ("Yes, that reading"): the heavy thing starts once per file; the tests stay separate.
- Report format: "Phone screens, verdict first"
- Faults on Linux: "72 of 72, 6 listed as Mac-only"
- Plan order: "Deleting and merging is the main thing now"
- Kept from the last plan: full suite, `faults` and `repeat` only for a release ("The commands refuse").

## What to build
"Replan based on plans/EVAL.md", "The quick tests need to run extremely quickly, even on a loaded machine. 80 seconds is still too slow." The purpose: "similar tests merged" so heavy processes are opened "once and all testing on the same thing", extra tests deleted, and plain `test/run` under 10 s with Deadlock open.

## Done when
1. `docs/test-speed.md` names every deleted test with the test kept for its fault, and every file's heavy starts before and after; `test/run all --release` ends `PASS` (R1–R6).
2. Plain `test/run` ends `PASS` in under 10 s, three runs in a row, with every core busy, and again with Deadlock open (R7–R14).
3. A run over 10 s ends `FAIL` with a line giving its seconds (R15–R16).
4. `bin/release/faults --release` here ends `caught 72 of 72` and lists 6 faults as `mac-only` (R17–R18).
5. The report opens as numbered phone screens, verdict on screen 1 (R19–R21).

## Facts
Research ran after round 1, because the round-3 options rested on what fits in 10 s; tier repo. Headings are in `plans/research/test-speed-10s.md`.
- Runner steps, their seconds and line numbers; pytest takes 17.4 s: "Runner fixed cost".
- Which quick files start no tmux and no `install.sh`, with seconds: "Light quick files".
- About 15–20 small files fit; one run-agent or install file does not: "Can it end under 10 s loaded".
- No path-to-feature map exists; a prefix column in `test/features.txt` is the cheapest: "Touched features from git".
- 27 files share a `setup_file` scenario; no per-test catch data exists: "Deleting and merging".
- The screen format and why `autopilot.sh report` cannot take a page: "Report format of the last plan".
- `game-guard.sh` exits 0 while Deadlock runs: "Deadlock and load".
- The 6 faults only macOS tests catch: "Faults on Linux".

## Requirements
Parts from: the user's lines in `plans/EVAL.md` under "User said", ordered by "Deleting and merging is the main thing now".

A. Deleting and merging: serves done-check 1
1. (user, "opening it once") In every test file where two or more tests start a tmux server, an `install.sh` run or a fake claude for the same situation, it starts once in `setup_file` and those tests check that instance.
2. (user, "Yes, that reading") Merged tests stay separate `@test`s. A test that kills the server or changes the install keeps its own start.
3. (default) `bin/release/faults --release` writes `test/results/fault-catches.txt`: one line per fault, `<feature>/<fault>: <test names that failed>`.
4. (user, "Only extra catchers of a fault") Among tests that fail for exactly the same non-empty set of faults, the one with the fewest seconds stays (tie: first by file, then name); the others are deleted.
5. (user) A test that fails for no fault is kept. The one exact duplicate, "settings.json holds the six run-agent rules", keeps its first copy.
6. (default) Every feature in `test/features.txt` keeps a test; `test/run all --release` ends `PASS`.

B. The change run, under 10 s: serves done-check 2
7. (user, "Core + touched light tests") Plain `test/run` runs the core files plus the light files of touched features, and nothing else.
8. (default) Light = a `test/quick/` file; a quick test that starts tmux or `install.sh`, or takes over 1 s alone, moves to `test/machine/`. Core = a quick file taking under 3 s alone, marked `# core`.
9. (default) `test/features.txt` gains a path-prefix column (`-` for none); `features()` fails on a missing column. Touched = features whose prefix matches a path from `git status --porcelain`; a changed quick file runs itself; an unclaimed path adds nothing.
10. (user) When a touched feature has machine-tier tests, the run prints `left out: <n> heavy tests of <feature>: test/run --only <feature>`.
11. (default) pytest leaves plain `test/run`; it runs with `--only`, `machine` and `all`. `CI=true test/run` runs every quick file.
12. (user, "Under 10 s loaded") Three plain runs with one busy loop per core each end `PASS` under 10 s; seconds recorded in the report as "every core busy".
13. (user, "Stand-in load, then you confirm") If `game-guard.sh` exits 0 during the build: three more runs are recorded as "Deadlock open"; else: that row reads "not timed: Deadlock closed".
14. (user) A touched-feature run (one file under `skills/run-agent/`, then `install.sh`) also ends under 10 s loaded.

C. Wall-clock limits: serves done-check 3
15. (user, "It being too long is a fail") Plain `test/run` over `TEST_MAX_RUN_S` (default 10, assumed) ends `FAIL` with `FAILED time: run took <n> s (limit 10 s)`. The 5 s test and 60 s file limits stay clock seconds.
16. (default) macOS and Windows CI set `TEST_MAX_RUN_S` to 30.

D. Release tools: serves done-check 4
17. (user, "72 of 72, 6 listed as Mac-only") Off macOS, `bin/release/faults` leaves out faults whose only catching tests skip there, prints each as `mac-only <feature>/<fault>`, and ends `caught <n> of <m>` over the rest.
18. (user, "The commands refuse") The `--release` gate is unchanged.

E. The report: serves done-check 5
19. (user) `docs/test-speed.md` leads with the verdict: run seconds before (80), after quiet, after loaded; tests deleted; heavy starts before and after. Per-file sums are labelled "seconds summed over files, not run time".
20. (user, "None deleted…") It lists each deleted test with the kept test and their shared faults, and per merged file its heavy starts before and after; with none, a list reads "none".
21. (user, "Phone screens, verdict first") `bin/release/speed-screens` (name assumed) writes `docs/test-speed/NN.png`: 780x1688, banner "TEST SPEED - k of n", 5–8 short lines a screen, verdict on screen 1, made through `phone-shot.sh`.

also, built after the above: `TESTING.md`, `.claude/CLAUDE.md`, `AGENTS.md` and `ARCHITECTURE.md` state the 10 s limit, core and touched rules; a `CHANGELOG.md` line; "Not fixed here" loses its busy-machine line.

## Constraints
- Stack as the repo has it: bash, bats-core through `test/run`, pytest, python3 stdlib. No new framework.
- While building: plain `test/run` and `--only`; `test/run all --release` once; `bin/release/faults --release` at most twice (catch data, then proof).
- Tests first, tagged `feature:test-runner`; no `sleep`, no `BATS_TEST_TIMEOUT`.
- `hooks/usage-guard/`, `settings.json` and `test/faults/` patches are not edited. `TESTING.md` stays at most 80 lines.
- macOS tools stay bash 3.2; Windows Git Bash passes the quick tier.

## Acceptance criteria
- [ ] Done 1 / R1–R2: the report's heavy-starts table; one merged file opened shows one start in `setup_file`.
- [ ] Done 1 / R3–R6: `test/results/fault-catches.txt` exists; each deleted test's faults still list a kept test; `test/run all --release` last line.
- [ ] Done 2 / R7–R11: `test/run` after a docs edit, then after a `skills/run-agent/` edit: files run and the `left out:` line.
- [ ] Done 2 / R12–R14: three timed loaded runs under 10 s; the evaluator repeats with Deadlock open.
- [ ] Done 3 / R15–R16: `TEST_MAX_RUN_S=1 test/run` gives the `FAILED time: run took` line and `FAIL`.
- [ ] Done 4 / R17–R18: last lines of `bin/release/faults --release`; `test/run all` still refuses.
- [ ] Done 5 / R19–R21: screen 1 read on the phone; the deleted list in `docs/test-speed.md`.

## Amendments
- 2026-12-06 "Window helpers shouldn't refuse to open while I have deadlock open. Try again"
  - [ ] With Deadlock running (`game-guard.sh` exits 0), `win-app.sh --hidden --title <t> firefox <file>` then `evshow.sh arm`/`win.sh show` put the item on screen in Firefox instead of exiting 3 `not hidden: a full-screen game is running`. (user)
    Replaces: the game-guard refusal of win-app.sh / win.sh show/start/next/front/place / term-open.sh
