# Research: a first real run of the unattended workflow (2026-12-06, 20:57 ET)

From the researcher's reply. Line numbers are in `skills/autopilot/scripts/autopilot.py` unless a file is named.

## Install state
- `./install.sh --check` was not run by the researcher.
- `~/.claude/agents/{director,orchestrator,builder,checker,judge}.md` and `~/.claude/skills/autopilot` are symlinks into `/home/jaxon/files/claude-config`; `~/.claude/skills/autopilot/scripts/autopilot.sh` resolves.

## What the director needs from the folder
- `agents/director.md` step 1 runs `init` and relays any `refused:` line, then ends its turn.
- Refused: a folder not in a git repo (:133), a repo with no commit (:822, "make one first"), a dirty tree (:828). `start` (step 10) also refuses a dirty tree or a detached HEAD (:884, :887).
- The branch need not be named `main`; the merge needs the project still on the branch it started on (:658).

## Starting the director through run-agent
- `skills/run-agent/scripts/run-agent.sh` takes any agent name (:4) and `--cwd|-C <dir>`; the dir must exist (:23).
- Command: `~/.claude/skills/run-agent/scripts/run-agent.sh director --cwd /home/jaxon/files/mcps-assignment-creator`.
- The director gets no default prompt (only worker, evaluator and helper get "."; :347).
- `--next` covers worker, evaluator and helper only (`launch.py`:64). Whether the MCP `schedule` tool limits agent names was not checked.

## Subcommands by hand
- All take `--run <id>` (:1231-1260).
- `status`: one line, e.g. `b1 exited (killed) | next: launch 1 --restart`.
- `report`: `report: <n> screens of 780x1688 … next: read each into the chat, then cleanup`.
- `cleanup`: `cleanup: <n> worktrees removed; branches auto/<run>/b1..bN are kept; next: done`.
- Screens: `plans/auto/<run-id>/report/01.png` onward (list in `report/screens.txt`); `plans/auto/<run-id>/REPORT.md`.

## Finding and killing a builder
- A builder is a headless `claude -p "<prompt>" --agent builder --permission-mode auto …` process (:532).
- Its pid is in a pid file under `plans/auto/<run-id>/jobs/`, named for the job (`b<k>`) and round (:456).
- Worktrees: `~/.claude/autopilot/wt/<project>-<run-id>/`.
- Stalled after 15 silent minutes (`AUTOPILOT_STALL_MIN` or `start --stall-min`; :400). Exited without a done file reads `exited`; the orchestrator restarts it with `launch <k> --restart`.

## Builders, model, flags
- Default 3 builders, 1 to 5 allowed (:880, :1251); the director asks at step 6, "3 (Recommended)" first.
- Builders run on `opus` (`agents/builder.md`:4); the director on `fable`.
- Flags: `--permission-mode auto --permission-prompts none --output-format stream-json --verbose` plus `AUTOPILOT_CLAUDE_FLAGS` (:45, :533). No budget or turn cap unless that variable is set.

## Three uncapped builders and the usage guard
- The guard's limit is a PreToolUse block on Bash/Monitor command text: more than 2 headless `claude` runs in one command is refused with `blocked by usage-guard: N parallel headless claude runs (max 2)`; a headless launch without `--max-budget-usd`/`--max-turns` is also blocked (`hooks/usage-guard/usage_guard.py`:5, `README.md`:17, :20).
- Autopilot starts builders as Python child processes (:532), so the command text holds no `claude -p`; the block probably does not apply.
- Not shown: whether the guard's PostToolUse count (`usage_guard.py`:11) then blocks a later launch.
- If it blocks: `guard allow 2h` lifts the parallel limit and the daily cap for one project (`hooks/usage-guard/README.md`:80).
- "At most 2 sessions at once" in `AGENTS.md` describes how the trials were run. `plans/archive/WORKER_NOTES-2026-11-18-v1.3-pre-release.md`:126: "A user's own run has no such flags."
- At the usage limit autopilot waits for the window reset (else 5 h) and starts the session again (:42, :519-553); status reads `waiting`.

## Earlier runs were real
- Run 1205-2e53: 3 real Opus builders, 3 checkers, a judge, merged b1 (`75fcdaf`). Run 1205-6cc6: a real builder killed and restarted, then merged (`38f52cc`) (WORKER_NOTES:110-111; `plans/archive/EVAL-20261205-223426.md`:11-12).
- Each cost about $0.35 on a tiny greet project in a scratch repo; a real project costs far more.

## Phone screens outside the repo
- `phone-shot.sh` needs node and Playwright Chromium; it adds the nvm node to PATH (:100) and falls back to headless Firefox (:102). node v24.20.0 is under `~/.nvm`. It produced 7 screens of 780x1688 from a scratch project in run 1205-2e53. The Playwright install itself was not probed.

## Other folders
- `/home/jaxon/files/mcps-assignment-creator` does not exist.
