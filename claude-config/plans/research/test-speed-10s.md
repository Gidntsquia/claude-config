# Research: a change run under 10 s (2026-12-06, 11:06–11:08 AM ET)

From the researcher's reply; repo tier, read-only, no full suite run.

## Runner fixed cost
- Lint 0.38 s (`lint()`, `test/run:80-118`), feature count 0.34 s (`features()`, `:126-192`), records check 0.04 s (`test/lib/records.bash`, sourced at `:479`): about 0.8 s.
- Plain-run order at `test/run:493-503`: lint, features, records, `find_bats` (`:218`), `run_bats` per tier (`:364`), pytest beside the quick tier (`:424-445`).
- `--only` (`:483-491`, one feature only, `:48`) skips lint, features and records.
- pytest beside bats: 17.4 s (earlier research).
- bats costs about 0.4 s per file to start.

## Light quick files
No file holds every quick test's seconds (`test/results/test-times.txt` is the last `--only test-runner` run).
Sample timed alone: statusline 9 tests/2.2 s, context-trims 6/0.6, defer-artifact 5/0.5, installed-text 4/0.3, doc-skills 11/0.8, evaluator-layout 12/0.3 (47 tests, 4.7 s; 42 under 0.2 s, all under 0.5 s).
Quick files a grep finds without tmux or `install.sh` (tests; seconds with 12 files at once, from `docs/test-speed.md`):
run-agent-step 10 (24), doc-skills 11 (7), evaluator-layout 12 (5), evaluator-run 12 (14), test-speedup 13 (13), release-tools 14 (23), autopilot 2 (4), evaluator-phone 3 (2), hooks-missing 4 (4), installed-text 4 (4), run-agent-times 4 (15), test-run-release 4 (11), usage-guard-launches 4 (5), defer-artifact 5 (3), run-agent-words 5 (15), context-trims 6 (4), run-agent-dirs 7 (12), test-run 7 (19), records 9 (10), run-agent-reset 9 (23), statusline 9 (14), test-run-features 9 (19). The 25 other quick files are heavy.

## Can it end under 10 s loaded
Yes for a core of about 15–20 small files (120–150 tests, each file 0.7–3 s alone), and only if pytest leaves the default run. Any run-agent or install file breaks it: 12–42 s each, 2–3 times slower with 12 at once. Floor: about 3–5 s idle, 6–9 s under load.

## Touched features from git
- `test/features.txt` has 27 features; no map from a source path to a feature exists.
- Fault patches name files in `+++ b/` lines (install.sh 14, skills/run-agent 7, local-tools/common 6) but cover only 78 faults in 26 folders.
- Cheapest map to keep true: a path-prefix column in `test/features.txt`, checked by `features()`.
- One file under `skills/run-agent/` touches 70 quick tests (two largest files 25 and 28 s); `install.sh` touches 50 tests in about 12 files of 20–42 s: both over 10 s unless only light tests run.

## Deleting and merging
- 27 files have a `setup_file` scenario; largest `test/quick/evaluator-run.bats` (12 tests), `test/machine/run-agent-schedule.bats`, `install-existing.bats`, `run-agent-handoff.bats`, `install-dirty.bats` (9–11): about 150 tests.
- No per-test catch data: `test/results/faults.txt` is per fault only.
- Exact duplicate names: 1 ("settings.json holds the six run-agent rules").

## Report format of the last plan
`plans/archive/PLAN-2026-12-05-unattended-workflow.md` R17: numbered 780x1688 PNG screens, banner "RUN <id> - k of n", 5–8 short lines a screen, verdict first. Built by `autopilot.sh report` (`cmd_report`, `skills/autopilot/scripts/autopilot.py:1195`) from a run's state only; it takes no markdown page. `phone-shot.sh <base> html <page>` renders a hand-made screen.

## Deadlock and load
`~/.claude/local-tools/game-guard.sh` asks `powershell.exe Get-Process` for `GAME_GUARD_PROCS` (default `deadlock project8`); exit 0 and `game: <name>` when running, else 1. Not running at 11:06 AM ET; load 0.22, 12 cores.

## Faults on Linux
72 of 78. Missed: `phone-pictures` (3), `terminal-setup/iterm-old-default-lost`, `usage-api/keychain-item-name`, `usage-api/system-ca-dropped`; their tests skip off macOS (`test/machine/evaluator-phone.bats:8`, `iterm2.bats:16,43`, `real-usage.bats:37`; from `plans/WORKER_NOTES.md`).
