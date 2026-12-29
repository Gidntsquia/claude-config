# Repo facts

What every session here needs. The facts of one area are in `.claude/rules/<area>.md` and load when a file under
that area's `paths` is read or edited; read the file yourself before work that touches an area without opening it.

- `~/.claude` files are symlinks into this clone, made by `./install.sh`. `./install.sh --check` prints a PASS or FAIL line per link.
- `test/run` is the one test command, locally and in CI: `test/run --all` runs every local test (the one run before a hand-off), a plain `test/run` only what `test/map.txt` gives for the changed files, `test/run --test "<words>"` the tests whose name holds the words. `test/ceiling.txt` and every number in `test/limits.txt` (the maximums and the aims) are the user's to raise.
- `settings.json` is the user's to edit: a worker session's write to it is refused. Lines for it go to the user to paste.
- No file that installs into `~/.claude` names the author's own repos or projects; the smoke test `installed-text` checks it.
- `wiki/` is its own git repo (the GitHub wiki). After changing a line of `agents/*.md` that the wiki quotes, run `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes`, and commit inside `wiki/`.
- Stack: bash 3.2 and python3's standard library; ruff, shellcheck and shfmt clean (`test/runner/checks.sh`). Tools open files with `encoding="utf-8"`, because Windows Python defaults to cp1252.
- New Mac-only helpers go in `local-tools/macos/`, not `common/`, so the WSL install keeps its file names.
- Never copy or rename a Windows system program to test with, and never copy a login into a container (`local-tools.md`, `login.md`).
- A test that starts anything that may outlive it starts it with `without_bats_fds` and kills it in `teardown` (`tests.md`).
- The usage guard that watches a session is the installed one, not a worktree's (`usage-guard.md`).

## Where the rest is

- `install.md`: what the installer links and how it writes paths (`install.sh`, `install/**`, `INSTALL.md` …)
- `local-tools.md`: the evaluator's tools: openers, Firefox, phone pictures, pages (`local-tools/**`, `wsl/**`)
- `tests.md`: how the tests run, what they cost and what a test must not leave behind (`test/**`, `TESTING.md`)
- `ci.md`: what the CI runners did, by run number (`.github/**`, `test/runner/**`)
- `agents-and-wiki.md`: the wiki quotes agent files (`agents/**`, `helper-mcp/**`, `wiki/**`)
- `usage-guard.md`: the usage guard and settings.json (`hooks/**`, `settings.json`, `skills/judge-loop/**`)
- `autopilot.md`: the unattended workflow and its report (`skills/autopilot/**`, `agents/director.md`, `agents/orchestrator.md` …)
- `judge-loop.md`: the judged loop and the planner's skills for it (`skills/judge-loop/**`, `skills/judge-loop-setup/**`, `skills/judge-loop-pilot/**` …)
- `run-agent.md`: run-agent's scripts and timings (`skills/run-agent/**`, `assistant/**`, `bin/**`)
- `restore-sessions.md`: what Claude Code leaves behind at a stop (`skills/restore-sessions/**`)
- `weekly-roundup.md`: the roundup's pictures (`skills/weekly-roundup/**`)
- `login.md`: the login check and where a login is kept (`scripts/**`, `skills/weekly-roundup/**`, `test/agents.bats`)

A new fact goes into the rules file of its area, as one line with its date or run number; a fact every session needs
goes here, and this file stays under 200 lines and 4 KB. The auto-mode classifier does not see a rule that has not
loaded, so a limit that must hold in every session is a deny rule or a hook, not a line in a rules file.
