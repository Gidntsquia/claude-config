# This repo's real bugs and the cheapest check that would have caught each (2026-12-18)

Answers: which real defects tests or CI found, on which OS, what kind of check catches each, which tests guard past bugs, what static checks exist, which features are used daily, what plain bats costs, smallest set of tests worth keeping, which rules force a test per change.

Researcher, main at 4e8cb43, 9:49 PM ET.

## The 23 real defects

Class: a = static check, b = the code run once on that OS, c = a focused behaviour test, d = only use shows it.

| commit | feature | OS | defect | what went red | class |
|---|---|---|---|---|---|
| dfaf589 | statusline | macOS | unlock time wrong | statusline quick test | c |
| dfaf589 | assistant | macOS | pane tree read only /proc | machine/assistant.bats | b |
| dfaf589 | wsl-tools | WSL | term-open said success with no window | wsl-tools-term quick test | c |
| f234bf0 | statusline | Windows | CR from Windows jq in every field | statusline.bats on Windows CI | b |
| 255f368 | install, planner-mcp, assistant | Windows | /c/ paths native Python cannot open | agent-prompts quick test, Windows | b |
| 6889914 | assistant | Windows | projects root with backslashes | assistant.bats, Windows | c |
| 3255399 | statusline | Windows | America/New_York read as UTC | statusline.bats, Windows | c |
| 20db16d | restore-sessions | macOS | `declare -A`, empty array under `set -u` (bash 3.2) | restore-sessions.bats | b |
| acdf0fc | phone-mac-tool | macOS | pictures 750 px wide with scroll bars | machine picture width | b |
| 782ccc4 | run-agent | all | two jobs at one instant got one id | found by the user | c |
| c94af13 | phone-pictures | WSL | Firefox profile in a WSL folder | machine/phone-cuts, wsl job | b |
| b616b19 | run-agent | macOS | `setsid: command not found` | install workflow | b |
| 2ce6341 | install | Windows | rerun read settings.json as cp1252 | install scenarios, Windows | b |
| a030e88 | install-check | Windows | --check split C:/ on ':' | install scenarios, Windows | b |
| a030e88 | install | Ubuntu CI | revive did nothing, unit not enabled | install scenarios | b |
| ed031af | run-agent | macOS | bash 3.2, BSD tools, no /proc | run-agent tests on Mac | b |
| 53afb93 | install | Windows | ~/.claude/hooks not created | install scenarios, Windows | b |
| d6dd523 | evaluator-tools | Windows/WSL | `wait` gave up after 8 s | none; seen in use | d |
| 499a98d | windows-install | Windows | rerun after update kept old copies | seen on a real machine | c |
| 031477b | planner-mcp | Windows | started the wrong claude | agent-prompts quick | b |
| 031477b | phone-pictures | macOS | phone-cuts.js dropped a painted tail | machine/phone-cuts | c |
| F-c | run-agent | all | jobs.py logs `failed` before the done file | run-agent-env flake | c |
| 65d6fc4 | run-agent | all | after-window run fired late or skipped | seen on a real machine | c |

## Share by class

- a (static): 0 of 23. b (run once on the right OS): 13 (57%). c (focused test): 9 (39%), 4 of them found by the user first. d: 1.
- By OS: Windows 10, macOS 7, WSL 2, all 4. By feature: install 6, run-agent 5, statusline 3, phone 3, assistant 2, planner-mcp 2.
- The tests earned their keep by running real code on other operating systems, not by depth on Linux.

## Tests tied to a past bug

- 16 real `escape:` tags (1a, 1b, 1c, 1d x5, 1f, 2, 3, 4 x2, 5, 6, e1, windows-stale-copy), all machine tier: run-agent-rules.bats "twelve runs…own id" (file 1.6 s); install-moved.bats; install-noguard.bats; run-agent-schedule.bats, 2 tests (file 41.4 s); iterm2.bats, 5 tests (macOS); real-usage.bats, 2 (network); install-windows.bats, 2 (file 17.2 s); install-sep22.bats; run-agent-handoff.bats "three handoffs…" (file 22.8 s).
- Escape bug 5 (Keychain dialog, "fresh install: install.sh exits 0 and install.sh --check passes") has no test today; the name is only in `test/results/escapes.txt:32`.
- 30 real `standin:` tags: phone-pictures 8, evaluator-tools 5, restore-sessions 4, test-speedup 3, run-agent 2, report-writer 2, five features 1 each; 15 are in machine/standins.bats (988 ms).

## Static checks today

- Only `lint()` in `test/run:124-164`, an awk pass over test files and helpers; nothing checks shipped code.
- shellcheck, ruff, pyright, shfmt, GNU parallel: none installed here. `bash -n` over 35 shipped shell files and `py_compile` over 42 shipped .py files: 0 findings.
- Unverified: shellcheck and ruff finding counts (`command -v shellcheck ruff` finds neither).

## Daily use on this machine

| daily here | rarely, or another OS |
|---|---|
| install (links), installed-text, user-settings, context-trims | updates, update-by-claude, install-check, windows-install |
| statusline, usage-api, usage-guard | terminal-setup, wsl-profile (once each) |
| run-agent, agent-prompts | phone-mac-tool (Mac) |
| evaluator-tools, wsl-tools, phone-pictures | autopilot, judge-loop (no state on disk) |
| restore-sessions, defer-artifact, helper, doc-skills | weekly-roundup, assistant, report-writer, test-speedup, wsl-real |

test-runner, release-tools, pyhost, records, rerun-mac ship to no user.

## Plain bats against fastbats

- bats 1.14.0 (`~/.local/bin/bats`; `test/vendor` is absent here): defer-artifact 5 tests 689 ms vs 155; statusline 11 tests 2,010 vs 934; agent-prompts 19 tests 2,497 vs 691. bats adds about 0.08 s a file and 0.09 s a test.
- 150 tests in 35 files: about 24 s with plain bats one file at a time, about 9 s with fastbats. `bats --jobs` needs GNU parallel or rush; neither is installed.

## Smoke test per feature, as tests stand

- Real entry point, fast: installed-text 0.12 s, usage-guard (hooks-missing) 0.29, report-writer 0.12, test-speedup 0.52, defer-artifact 0.14, statusline 1.05, helper 0.76, wsl-profile 0.33, run-agent-times 2.1, assistant 3.2, wsl-real 2.7.
- Real but slow: install scenarios (43 to 56 s each in `setup_file`), phone-screens 25.6 s, install-windows 17.2 s.
- Stand-in only on this machine: autopilot, judge-loop (stand-in claude), phone-mac-tool, evaluator-tools on Mac, terminal-setup, wsl-tools.

## Fresh-install test per OS

- Docker: `test/docker/install.bats:8`, 107 s in CI. WSL: `test/wsl/real.bats:16`, 2.7 s. Linux/macOS: `test/machine/install-fresh.bats:22`. Windows: `test/machine/install-windows.bats:12` and `:20`, 17.2 s here, 90 s in CI.

## Smallest set worth keeping

About 85 tests in about 50 files (estimate): about 55 distinct fault catchers, 16 past-bug tests, about 10 more smoke tests, 2 install tests. The quick part is about 40 tests, 12 s. The machine part is held up by whole `setup_file` scenarios (8 install files at 43 to 56 s, run-agent-schedule 41 s, handoff 23 s, phone-screens 26 s): 400 to 500 s one file at a time. 30 s is out of reach with those tests unchanged; the install scenarios would have to share one install run.

## Rules that force a test per change or block a deletion

- `TESTING.md:7` (enforced at `test/run:169`, `:220`): every feature keeps a test.
- `TESTING.md:8`, `:9`: keep the fault and red-green machinery.
- `TESTING.md:12`, `ARCHITECTURE.md:45`: every stand-in gets a machine test.
- `TESTING.md:68` "It should fail before the code exists and pass after"; `:73` escape tags.
- `.claude/CLAUDE.md:28-29` "Add the test first, as `TESTING.md` says, and see it fail".
- `AGENTS.md:10` "A new test is a neighbouring `@test` copied…".
- `ARCHITECTURE.md:44` "a test is deleted only when a named test covers it"; `:46` "lived-in homes are tested too".
- `agents/worker.md:61`, `:86-87` ("build the behavior, unit-test it"), `:119-120`.
