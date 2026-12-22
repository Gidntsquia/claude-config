# REPORT B — docs/test-speed.md lines 44–111 (seconds per quick file)


Median of three runs, whole seconds as `test/results/times.txt` records them. Before: 4 files at a time. After: 12 at a time, so a file that did not change can read higher than before; the run as a whole is what got shorter.

| File in `test/quick/` | Before | After | What happened |
|---|---|---|---|
| `autopilot.bats` | 101 | 4 | 18 tests moved; the moved ones split into `autopilot-run`, `-recover`, `-report` |
| `run-agent-schedule.bats` | 85 | 7 | 11 tests moved |
| `run-agent-revive.bats` | 84 | 0 | every test moved to `test/machine/` |
| `run-agent-env.bats` | 67 | 0 | every test moved to `test/machine/` |
| `usage-guard.bats` | 65 | 0 | split: `usage-guard-launches.bats`, `hooks-missing.bats`; its suite test moved |
| `run-agent-groups.bats` | 47 | 0 | every test moved to `test/machine/` |
| `run-agent-step.bats` | 44 | 24 | 5 tests moved |
| `evaluator-macos.bats` | 44 | 43 | 7 tests moved |
| `run-agent-handoff.bats` | 42 | 0 | every test moved to `test/machine/` |
| `run-agent-times.bats` | 39 | 15 | 3 tests moved |
| `run-agent-agents.bats` | 36 | 16 | 4 tests moved |
| `run-agent-words.bats` | 35 | 15 | 3 tests moved |
| `release-tools.bats` | 32 | 23 | 7 tests moved |
| `run-agent-rules.bats` | 30 | 25 | 1 test moved |
| `run-agent-reset.bats` | 30 | 23 | 2 tests moved |
| `run-agent-targets.bats` | 28 | 28 |  |
| `test-run.bats` | 27 | 19 | 5 tests moved |
| `wsl-tools.bats` | 26 | 35 | 1 test moved |
| `install-stock.bats` | 26 | 0 | every test moved to `test/machine/` |
| `install-moved.bats` | 25 | 0 | every test moved to `test/machine/` |
| `update-by-claude.bats` | 25 | 0 | every test moved to `test/machine/` |
| `restore-sessions.bats` | 24 | 37 | 3 tests moved |
| `install-existing.bats` | 23 | 0 | every test moved to `test/machine/` |
| `install-windows.bats` | 21 | 42 |  |
| `install-dirty.bats` | 20 | 0 | every test moved to `test/machine/` |
| `run-agent-guard.bats` | 19 | 0 | every test moved to `test/machine/` |
| `install-oswsl.bats` | 18 | 0 | every test moved to `test/machine/` |
| `install-osmac.bats` | 18 | 34 |  |
| `install-sep22.bats` | 17 | 0 | every test moved to `test/machine/` |
| `install-odd.bats` | 17 | 31 |  |
| `install-fresh.bats` | 16 | 34 |  |
| `install-assistant.bats` | 15 | 29 |  |
| `run-agent-dirs.bats` | 15 | 12 |  |
| `report-writer.bats` | 15 | 32 |  |
| `install-noguard.bats` | 14 | 28 |  |
| `run-agent-tmux.bats` | 14 | 18 |  |
| `install-theirs.bats` | 14 | 31 |  |
| `test-run-features.bats` | 14 | 19 | 3 tests moved |
| `install-plist.bats` | 13 | 27 |  |
| `install-oldtag.bats` | 13 | 27 |  |
| `assistant.bats` | 12 | 15 | 2 tests moved |
| `records.bats` | 9 | 10 | 2 tests moved |
| `install-nohook.bats` | 8 | 20 |  |
| `evaluator-run.bats` | 6 | 14 |  |
| `helper.bats` | 6 | 14 |  |
| `statusline.bats` | 5 | 14 |  |
| `test-speedup.bats` | 4 | 13 |  |
| `agent-prompts.bats` | 3 | 9 |  |
| `doc-skills.bats` | 3 | 7 |  |
| `evaluator-layout.bats` | 2 | 5 |  |
| `context-trims.bats` | 2 | 4 |  |
| `installed-text.bats` | 1 | 4 |  |
| `defer-artifact.bats` | 1 | 3 |  |
| `install-keychain.bats` | 1 | 3 |  |
| `evaluator-phone.bats` | 1 | 2 |  |
| `terminal-setup.bats` | 1 | 2 |  |
| `usage-guard-launches.bats` | new | 5 |  |
| `test-run-release.bats` | new | 11 | 6 tests moved |
| `hooks-missing.bats` | new | 4 |  |

Sum: 1323 s before, 837 s after.

