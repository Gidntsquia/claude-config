# Where the macOS CI job's 13 minutes go, how to make it much faster, and what to do when it gets no runner

Answers: why the macOS CI job is slow, seconds per machine test file on macOS versus Ubuntu, which files only run on macOS, which files need not run on macOS, ways to speed the macOS job up, macOS runner labels and sizes, no-runner cancel at 15 min and its workaround.

Researched 2026-12-17, 5:07 PM ET, from the job logs of the two runs of commit 381fa29: run 50112899112 (macOS job 154514316062, Ubuntu job 154514316188) and run 50113017459 (macOS job 154514725878, Ubuntu job 154514726185). Log copies and parser (scratch, may be gone): `/tmp/claude-1000/s/127659607939/scratchpad/mac/<job>.log`, `/tmp/claude-1000/s/127659607939/scratchpad/parse.py`.

## The machine step is bound by file-seconds, not by its longest file

- macOS: 76 files, `TEST_JOBS` 3. Files sum to 2109 s and 2108 s; wall 711 s and 710 s; 3 slots give 2.97 times.
- Ubuntu: 4 slots, 702 s over 177 s wall and 888 s over 224 s; 3.97 times.
- Both use their slots fully, so only fewer file-seconds shorten the step. The longest macOS file is `autopilot.bats`, 181–202 s.
- The `time:` lines on macOS are whole seconds per file. No log holds per-test times (CI runs bats without `--timing`).

## Seconds per file, slowest first (macOS run 1/run 2, Ubuntu run 1/run 2, ratio)

"U skips" means Ubuntu skips those tests, so the work exists on macOS only.

| file | macOS | Ubuntu | ratio | note |
|---|---|---|---|---|
| autopilot | 181/202 | 1/2 | 128 | U skips 2 of 2; real phone-shot |
| autopilot-report | 154/137 | 67/93 | 1.8 | |
| autopilot-run | 117/105 | 46/62 | 2.1 | |
| evaluator-phone | 101/95 | 0/0 | | U skips 8 of 8 |
| phone-screens | 87/81 | 8/6 | 12 | U skips 2 |
| iterm2 | 79/77 | 0/0 | | U skips 6 of 6 |
| phone-cuts | 76/66 | 7/8 | 9.5 | U skips 6 |
| run-agent-revive | 71/73 | 49/53 | 1.4 | |
| evaluator-macos | 67/69 | 21/24 | 3.0 | |
| run-agent-schedule | 65/66 | 45/54 | 1.3 | |
| run-agent-env | 58/59 | 39/41 | 1.5 | |
| autopilot-recover | 52/49 | 18/23 | 2.5 | |
| run-agent-handoff | 48/52 | 22/31 | 1.9 | |
| autopilot-findings | 47/46 | 26/35 | 1.5 | |
| autopilot-phases | 47/45 | 23/32 | 1.7 | |
| autopilot-directions | 42/38 | 23/31 | 1.5 | |
| install-windows | 33/34 | 10/14 | 2.8 | |
| run-agent-start-folder | 36/30 | 15/19 | 1.9 | |
| test-run-change | 36/28 | 15/19 | 1.9 | |
| run-agent-agents | 27/33 | 8/11 | 3.2 | |
| install-moved | 21/38 | 7/10 | 3.5 | |
| standins | 32/23 | 28/30 | 0.9 | |
| run-agent-groups | 28/26 | 13/19 | 1.7 | |
| install-stock | 20/31 | 12/16 | 1.8 | |
| install-existing | 27/24 | 8/12 | 2.5 | |
| run-agent-guard | 25/23 | 5/7 | 4.0 | re-signed bash canary |
| run-agent-mcp | 22/24 | 12/17 | 1.6 | |

The other 49 files are each under 25 s on macOS (install-* 9–28 s each, run-agent-* 3–25 s, evaluator-macos-*-quick 11–23 s, judge-loop* 3–10 s, test-run* 3–18 s).

- macOS-only work: the four phone/Firefox files (autopilot, evaluator-phone, phone-screens, phone-cuts; 444 s mean) and iterm2 (78 s): 522 s of 2108 s.
- Skipped tests in the machine step: 17 on macOS, 43 on Ubuntu.

## What the five slowest macOS files wait on (from the sources; no per-test times exist)

- `autopilot.bats` (2 tests, about 190 s): real `phone-shot.sh`, which on macOS runs `local-tools/macos/phone-bidi.py`. Every picture starts its own headless Firefox (`phone-bidi.py:137`), polls the port every 0.2 s up to `PHONE_PORT_WAIT` 20 s (`:139-147`) and waits `PHONE_SETTLE_MS` 500 ms after each load (`:158`). Setup takes a probe picture (`autopilot.bats:15`); a report is up to 16 screens.
- `evaluator-phone.bats` (8 tests, about 98 s): one Firefox start per `shoot`, then `wait_until 10 none_running` (`:43`); two terminal tests each `wait_until 20 green_printed`.
- `phone-screens.bats` (2 tests, about 84 s): a probe picture in setup, then real `screens` and `card` runs, a Firefox start per screen or card.
- `autopilot-report.bats` (16 tests, about 146 s) and `autopilot-run.bats` (17 tests, about 111 s): stand-ins only; the time is python starts of `autopilot.py` and its stand-in sessions plus git worktrees. `autopilot.py` has sleeps scaled by `WAIT = AUTOPILOT_POLL/5` (`:470, 472, 612`), a 0.1 s loop (`:456`) and `time.sleep(POLL)` (`:1731`). They run 1.5–2.1 times their Ubuntu time, which is slower process starts, not a Mac-only wait.

## Files that hold no OS-specific code

Test: no `uname`, Darwin or `local-tools/macos` reference, no BSD-tool-sensitive call, no past macOS fix in `git log`.

- Strong: the six autopilot stand-in files, 439.5 s on macOS: autopilot-report 145.5, autopilot-run 111, autopilot-recover 50.5, autopilot-findings 46.5, autopilot-phases 46, autopilot-directions 40. `autopilot.py` has no `sys.platform` check.
- Weaker: judge-loop 9, judge-loop-pass 4.5, mcp-servers 7.
- Not candidates: test-run*, release-tools, test-engine (`test/run` runs under bash 3.2 on macOS; ff806f0 fixed fastbats for it), install-*, run-agent-*, evaluator-*, the phone files, iterm2.
- Caveat: the macOS python3 version differs from Ubuntu's; which python the macOS step ran was not checked.

## The macOS job's steps today

checkout 4–5 s; `brew install tmux` 12–16 s; `brew install bats-core` 4–5 s (the bats submodule is absent in CI); setup-uv 3 s (cache hit); Claude Code install 8–9 s; `test/run quick` 35–42 s (`TEST_JOBS` 5); `test/run machine` 710 s (`timeout-minutes: 20`, `TEST_JOBS` 3, `TEST_TIMING` 1, `if: !cancelled()`, so it runs even after quick fails). Setup is about 36 s in all.

## Runner labels

- Free for public repos: `macos-15`, `macos-26`, `macos-latest` (= 26), `xcode-27`: arm64 M1, 3 cores, 7 GB. `macos-15-intel`, `macos-26-intel`: 4 cores, 14 GB. `macos-14` is gone. (docs.github.com, GitHub-hosted runners reference.)
- Larger: `macos-15-xlarge` and kin are arm64 M2, 5 cores, 14 GB; always billed, public repos included, and listed for Team and Enterprise plans.
- Unverified: the per-minute price of macOS xlarge and whether a Free personal account can use it (sources conflict: $0.16 and $0.102 a minute).

## The no-runner cancel

- GitHub says it is an arm64 Mac capacity shortage, not an outage: usage "grown over 6x", more capacity in January, public repos roughly normal over January–February; a change to the 15-min queue limit is unlikely before the holidays (github.com/orgs/community/discussions/211885, 2026-12-13 and 12-14).
- Staff on 2026-11-12: a machine "was assigned but never came online"; all arm64 labels share one pool; Intel jobs were not affected (github.com/actions/runner-images/issues/15291, still open).
- `timeout-minutes` does not count queue time.
- Options: (a) Intel labels get runners but are too slow here (measured); (b) paid xlarge; (c) rerun only the failed job (`gh run rerun <run> --failed`), by hand or from a `workflow_run`-triggered job that reruns only when the macOS job was cancelled with zero steps, the run staying red until macOS ran and passed (50 reruns per run at most); (d) `continue-on-error`, which shows green with macOS untested; (e) an Intel fallback job after a no-runner cancel.
- (c) fits "a flaky test is a failing run": nothing is hidden. (d) does not.

## Ways to make the job much faster with macOS on every pull request, ranked

Baseline: job about 13.3 min, machine step 11.8 min.

1. On a pull request, run on macOS only the machine files of the features the pull request touched (as plain `test/run` picks quick files locally from `test/features.txt`); the full tier on push to main. Job about 2–5 min on a typical pull request. Loses: untouched features on the Mac until main. Needs a runner change (`test/run machine` takes no selection today).
2. The six autopilot stand-in files on Ubuntu only: machine step 11.8 to about 9.3 min. Loses: autopilot under the macOS python and tools.
3. One headless Firefox per test file instead of one per picture, and no setup probe picture, in the four phone files (444 s): about 1.2 min, unconfirmed without per-test times. Loses nothing.
4. Machine step only after quick passes (`if: success()`): a red quick verdict at about 1.5 min instead of 13. Green runs gain nothing.
5. Cache brew tmux, bats and Claude Code: about 0.4 min.
6. `TEST_JOBS` 4 on 3 cores: about 0; AGENTS.md records run-agent waits timing out with more slots.
7. `macos-15-xlarge`: step about 7–8 min, billed.

After 1 and 2: about 2–5 min on a typical pull request, about 10.8 min on main. After 2 and 3 with no selection: about 9.6 min.

## Earlier numbers now wrong

- `plans/research/test-speed.md`: macOS CI 6.7–9.9 min is now 13.3; "CI has no cache" (setup-uv restores one).
- `AGENTS.md`: "CI sets 4 on Linux, 5 on macOS, 6 on Windows" holds for the quick step only; the macOS machine step runs 3.
- `install.yml`'s comment says `TEST_TIMING` shows "the slowest tests"; it prints per-file lines in whole seconds.
