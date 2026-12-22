# The test suite's size against the app's, per feature (2026-12-18)

Answers: how many tests per feature and tier, test lines against shipped lines, which features are over-tested, how many tests test the suite itself, slowest files, which cuts take off the most tests and seconds, duplicate and split test files.

Researcher, main at 4e8cb43, 9:38 PM ET. Scripts: `/tmp/claude-1000/s/903623845586/scratchpad/an.py`, `an2.py` (scratch; may be gone).

## Totals

- 795 tagged tests in 35 features: quick 305 (41 files), machine 464 (76 files), pytest 21, wsl 4, docker 1.
- Everything under `test/` (vendor, results left out) is 21,637 lines: quick 4,943, machine 8,692, fixtures 2,969, helpers 2,252, faults 1,090, `test/run` 1,045, lib 482. `bin/release/` adds 1,360: 22,997 in all.
- What ships is 38,216 lines (skills 14,223, agents 11,182, assistant 4,151, hooks 3,143, local-tools 3,018, install.sh 718, statusline.sh 553, planner-mcp 534, bin 422, helper-mcp 200, mods 72). 0.60 test lines per shipped line; 20.8 tests per 1,000 shipped lines.

## Per feature

Sorted by tests per 100 lines of app code. Seconds from `test/results/file-ms.txt` (Dec 18, 4:58 PM ET). The five install features share `install.sh` (718 lines): together 70 tests, 729 test lines, 9.7 per 100. n/t = not timed; * = partly timed.

```
feature         quick mach other total testL  appL  codeL  t/100  quick_s mach_s files
installed-text    4    0    0     4    42     0     0     inf    0.1    0      1
wsl-profile       7    0    0     7    93    51    51    13.7    0.3    0      1
install           3   55    1    59   628   718   718     8.2    0.0    0.1*  18
wsl-real          0    0    4     4    50    50    50     8.0    -      -      1
defer-artifact    5    0    0     5    63    72    27     6.9    0.1    0      1
rerun-mac         4    0    0     4    71    64    64     6.2    0.2    0      1
doc-skills       11    0    0    11   147   234     0     4.7    n/t    0      1
run-agent        12  169    0   181  2805  3890  3815     4.7    1.1  292.8   24
helper           12    1    0    13   172   291   200     4.5    0.8    0.8    2
phone-pictures   14   17    0    31   795   816   816     3.8    1.2   68.6    7
update-by-claude  0    3    0     3   106    86     0     3.5    -     n/t     1
test-runner      23   32    0    55  1126  1670  1632     3.3    6.4   24.5   12
wsl-tools        27    1    0    28   448  1275  1265     2.2    1.0    n/t    5
records           8    0    0     8   130   365    97     2.2    0.4    0      1
evaluator-tools  12   51    0    63   926  3018  3018     2.1    0.1    0.3*   8
statusline       11    0    0    11   142   553   553     2.0    1.1    0      1
autopilot         7   61    0    68  1777  3463  2733     2.0    0.4  175.7    8
restore-sessions 25    7    0    32   650  1716  1020     1.9    0.9    n/t    3
context-trims     6    0    0     6    72   325    70     1.8    n/t    0      1
test-speedup     13    3    0    16   225   942   236     1.7    0.5    0.2    2
judge-loop       11   31    0    42   894  2767  1426     1.5    0.7   28.0    7
pyhost            8    0    0     8   129   557   557     1.4    2.0    0      1
phone-mac-tool    4    0    0     4   104   295   295     1.4    1.3    0      1
windows-install   0    8    0     8    71   718   718     1.1    -     17.2    1
terminal-setup    1    8    0     9   244   902   695     1.0    0.1    n/t    3
agent-prompts    19    0    0    19   351  1913     0     1.0    0.4    0      1
release-tools    13    0    0    13   211  1714  1714     0.8    1.5    0      1
weekly-roundup    0    0   21    21   494  3112  2430     0.7    -      -      2
assistant         9    7    0    16   318  4151  3986     0.4    3.2    7.2    3
report-writer    27    2    0    29   511  9701  4552     0.3    0.1    2.8    2
usage-guard       9    1    0    10   254  3398  2869     0.3    0.8   11.1    3
install-check     0    1    0     1     9   718   718     0.1    -     n/t     1
updates           0    1    0     1    12   804   718     0.1    -     n/t     1
usage-api         0    4    0     4    99  3696  3422     0.1    -     n/t     1
user-settings     0    1    0     1     9   976   976     0.1    -     n/t     1
```

## Tests whose subject is the suite itself

- test-runner 55 tests (12 files, 6.4 s quick, 24.5 s machine; holds the test-engine files, machine/records.bats and machine/release-tools.bats), release-tools 13, pyhost 8, records 8, test-speedup 16, rerun-mac 4.
- Together 104 of 795 tests (13%), 69 of 305 quick tests (23%), 18 files, 11.0 of 24.9 quick seconds (44%), 24.7 of 629.7 measured machine seconds.

## Machinery that exists only to make the suite fast or trusted

- `test/lib/fastbats` 272 lines + `test/fixtures/test-engine/cases.bats` 47; 5 tests.
- pyhost: `server.py` 503 + helper 54; 8 tests; 12 test files call `pyhost_start`.
- Result cache: `cache_keys` in `test/run` 419-494; 8 tests.
- `test/budget.txt` + `budget()` (`test/run` from 910); 2 tests.
- `bin/release/faults` 148 lines, 93 patches in 28 folders (1,090 lines); about 21 tests name faults.
- `bin/release/repeat` 78, `trust-report` 172, others (redgreen 150, heavy-starts 156, session-waits 108, speed-screens 119, replay-page 215, rehearsal 161, docker-image 53): 1,360 lines; 13 quick + 7 machine tests.
- `# core`/`# heavy`/`# linux only` picking: `test/run` 324-418. 2 core files, 3 heavy, 5 linux-only.
- `test/run` is 1,045 lines.

## Slowest files

- Quick (24.9 s, 38 files): assistant 3.24, test-run-times 3.21, pyhost 1.95, release-tools 1.50, test-run-release 1.41, phone-keep 1.34, statusline 1.05, restore-sessions 0.91, test-run-features 0.86, helper 0.76.
- Machine (629.7 s, 49 of 76 files timed): autopilot 55.7 (2 tests), run-agent-revive 51.9, run-agent-env 46.0, phone-cuts 42.2, run-agent-schedule 41.4, autopilot-run 38.4, autopilot-findings 28.8, phone-screens 25.6 (2 tests), run-agent-handoff 22.8, run-agent-start-folder 17.7, autopilot-report 17.3, install-windows 17.2, autopilot-phases 16.0, run-agent-agents 15.5, run-agent-groups 15.3.
- Unverified: 29 files have no local time (16 install-* machine files, the macOS evaluator files, iterm2, real-usage, and others); `docs/test-speed.md:210` gives 43 to 56 s for each of install-existing and install-moved.

## Duplicates and splits

- 2 exact duplicate names: "settings.json holds the six run-agent rules and none that starts with a wildcard" (machine/run-agent-rules.bats, run-agent-rules-quick.bats); "every row carries the hashes of the prompts the clean check froze" (machine/judge-loop.bats, judge-loop-check.bats).
- 15 file names exist in both tiers; 9 machine files are `*-quick.bats` halves of a sibling.
- Families: run-agent 2 quick + 21 machine; install 2 + 16; autopilot 1 + 7; evaluator 2 + 7; judge-loop 2 + 5; test-run 4 + 4; wsl-tools 4 + 1; phone 4 + 2.

## Over-tested features

Install group (70 tests on 718 lines), run-agent (181 on 3,890), phone-pictures (31 on 816), test-runner (55 on 1,670). Most tests: run-agent 181, autopilot 68, evaluator-tools 63, install 59, test-runner 55. Most seconds: run-agent 294, autopilot 176, phone-pictures 70; those three are 539 of 655 measured seconds (82%).

## Largest cuts, ranked by measured seconds

1. run-agent machine: 21 files, 169 tests, 292.8 s (46% of machine seconds).
2. autopilot machine: 7 files, 61 tests, 175.7 s.
3. phone-pictures machine: phone-cuts and phone-screens, 8 tests, 67.8 s.
4. The suite's tests of itself: 104 tests, 18 files, 35.7 s (44% of the quick tier); frees bin/release 1,360 lines, faults 1,090, pyhost 557, fastbats 319, about 170 lines of `test/run`.
5. judge-loop machine: 5 files, 31 tests, 28.0 s.
6. install machine: 18 files, about 69 tests, mostly untimed.
7. usage-guard machine: 1 test, 11.1 s.
8. assistant: 16 tests, 10.4 s.
9. evaluator-tools machine: 51 tests, mostly macOS files, untimed here.

Cuts 1 to 5: 373 tests and about 600 of 655 measured seconds; what stays is about 300 tests and 14 s, mostly quick.
