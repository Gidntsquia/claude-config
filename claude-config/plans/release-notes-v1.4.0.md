An unattended workflow builds an app in phases while you are away, the usage guard asks before it stops a worker, and the code behind every tool was cleaned up. Everything since v1.3.1 (2026-11-29) is here.

## Highlights ✨

- `claude --agent director` starts an unattended run. It asks through menus until every success criterion is a command or a screen capture, then 3 builders work in parallel git worktrees, a fresh checker tests each build, and a judge keeps one. Nothing reaches main until you say yes to the evaluator.
- The usage guard asks with a Yes/No prompt. An edit of a guarded file, a launch past the daily cap or the worker's launch plan, and a direct opus or fable `claude -p` now wait for your answer. Before, each of these stopped the worker.
- `/restore-sessions` brings back every session that was open at the stop, several in one repo included. It asks only above 8 sessions.
- The test suite went from 795 tests to 72, and `test/run` is one command with no tiers. A run takes about 27 s on my PC, and CI runs the same command in five jobs.

## Agents 🤖

- Six new agents run the unattended workflow: director, orchestrator, direction-setter, builder, checker and judge. The work is split into phases, each builder gets a direction of its own for a phase, and every builder starts the next phase from the kept build.
- The unattended report is at most 16 phone screens about the app. Each screen opens with its answer in one sentence, and a "Directions tried" screen per phase says what each builder tried and why the judge kept one.
- The evaluator opens each criterion question with one plain sentence on what was run and seen, and writes `EVAL.md` as screens in the report's style.
- The planner sizes its research to the ask and runs it in rounds, with one researcher per part of the material. Before, it used at most three.
- The planner decides a choice that research can rank and states it in the plan as a default with its finding. It asks you fewer questions.
- New skill `/code-cleanup [folder]`, typed in `claude --agent planner`: it surveys the project, has the code audited against a list of faults AI agents leave, and writes a cleanup plan.
- New hidden skill `judge-loop`: the worker builds candidates, fresh judges score them, and the best is kept. It runs when a plan has a `## Judged loop` section, and the planner can add your own accepted and rejected examples to it.

## run-agent 🔁

- The MCP tool `schedule` is now `run`, with the same parameters. Without `at` it starts the agent now in the calling tmux pane.
- A model and effort you ask for are passed as real `--model` and `--effort` flags on every path. Before, a worker asked for `claude-opus-5-5 max` at a time was booked on sonnet.
- run-agent marks the folder it starts in as trusted, so a new session no longer waits at the "Quick safety check" dialog.
- Every path picks the same start folder: the nearest folder at or above yours that holds `plans/`, else the git root.
- The next step is printed in two lines: a sentence, then the `/run-agent` line.
- `--handoff` commits tracked changes only and never runs `git init`. Before, a handoff in a folder with no repo could commit build output.
- Time words such as `at 12`, `noon tomorrow` and `9pm ET` are read correctly.

## Usage guard 🛡️

- A worker writes a launch plan before its first launch and is warned at 24 and at 29 of the day's 30.
- A launch you approve with Yes counts toward the day's 30 and the launch plan.
- A scheduled worker's guarded action is refused with the `guard allow` line you can run.
- Reading a guard file, or text that only names one, no longer counts as tampering.

## Install 🧰

- `install.sh` is a short entry file over five scripts in `install/`. `--check` no longer stops at a missing or broken settings file, and `--settings replace` keeps your plugin folders.
- On Windows in Git Bash, `install.sh` writes `projects` and `repo` as `C:/...` paths. Before, the planner's catalog and the assistant found no projects there.
- v1.3.1 recorded version 1.3.0 in `~/.claude/claude-config.json`. This release records 1.4.0, and `scripts/release/check-version.sh` now compares the version files before a release.
- `scripts/release/update-from.sh v1.3.1` updates a scratch home from the real v1.3.1 by `UPDATING.md`'s commands. It ends `all checks passed`.
- The WSL window tools open while a game runs. `GAME_GUARD=refuse` brings the refusal back.
- `INSTALL.md` now checks for `uv`, which the run-agent and assistant MCP servers start through.

## Settings ⚙️

- `settings.json` sets `cleanupPeriodDays` to 3650, so Claude Code keeps session transcripts for ten years in place of 30 days. The update adds it to any `settings.json` that has no such key. Set your own value to keep fewer.
- The usage guard's `PostToolUse` hook also runs after `Edit`, `Write`, `NotebookEdit` and `MultiEdit`. If your `settings.json` is merged, the update leaves the old entry beside the new one, and `UPDATING.md` step 8 says which to delete.

## Known issues

- The Mac window tools pass in CI on `macos-15` and haven't been tried on a real Mac since the cleanup.
- A scheduled run under the new usage guard hasn't been tried. The guard's own tests cover the refusal a scheduled worker gets.
- After an update with `--settings merge`, the guard's hook runs twice after each Bash command until you delete the old `Bash|Monitor` entry (`UPDATING.md` step 8).

## Agent versions 📄

- planner.md at 1ed1619 (2026-12-16)
- worker.md at 5fb2f1a (2026-12-20)
- evaluator.md at 9b154e8 (2026-12-17)
- helper.md at 4f9d1c1 (2026-12-19)
- report-writer.md at 533b596 (2026-12-19)
- report-checker.md at 81cd4b6 (2026-11-06)
- researcher.md at 1ed1619 (2026-12-16)
- assistant.md at 2e45f12 (2026-11-29)
- director.md at 87703d2 (2026-12-09)
- orchestrator.md at 87703d2 (2026-12-09)
- direction-setter.md at 16762c5 (2026-12-09)
- builder.md at eab9d2e (2026-12-08)
- checker.md at b95e923 (2026-12-07)
- judge.md at eab9d2e (2026-12-08)

Every other change is in [CHANGELOG.md](https://github.com/Gidntsquia/claude-config/blob/v1.4.0/CHANGELOG.md), and [TESTING.md](https://github.com/Gidntsquia/claude-config/blob/v1.4.0/TESTING.md) says how to run and add tests.
