# Architecture

The clone is the config: `./install.sh` links files from here into `~/.claude`, so an edit in either place is a change
to this repo.

## Parts

| Part | Folder or file | New work goes |
|---|---|---|
| Installer | `install.sh` (the flags, the choices, the order of the steps) over `install/` (`platform.sh`, `links.sh`, `settings.sh`, `terminal.sh`, `check.sh`, `config.py` for `claude-config.json`), `scripts/merge-settings.py`, `bin/resolve-kept-edits.py`; guides `INSTALL.md`, `UPDATING.md` | a new installed item: a link in `install/links.sh` and a `--check` line in `install/check.sh` |
| Installed global config | `CLAUDE.md`, `settings.json`, `statusline.sh` | `settings.json` is edited by the user, never by a Claude session |
| Agents | `agents/` (hand-off rules `agents/USAGE.txt`) | one `agents/<name>.md` per agent |
| Report writer | `agents/report-writer/`, `agents/evals/report-writer/` | a build step: the module of its job beside `build.py`; a check: the file of its subject in `checks/`, listed in `check.py` |
| Skills | `skills/` | `skills/<name>/SKILL.md`, its scripts beside it |
| Run scheduling | `skills/run-agent/`, `bin/run-agent` | `skills/run-agent/scripts/`, the MCP tools in `skills/run-agent/mcp/` |
| Unattended workflow | `agents/director.md`, `agents/orchestrator.md`, `agents/direction-setter.md`, `agents/builder.md`, `agents/checker.md`, `agents/judge.md`, `skills/autopilot/` | decisions in the agent files, every mechanical step a subcommand of `skills/autopilot/scripts/autopilot.py` that prints one line; the entry file reads the command line, `autopilot_lib/` has a module per job |
| Judged loop | `skills/judge-loop/` (the worker's run skill), `skills/judge-loop-setup/` and `skills/judge-loop-pilot/` (the planner's: when to write the section, and the pilot before it), all three hidden (`disable-model-invocation`) and read by path; one `## Judged loop` bullet in `agents/planner.md` names the setup skill, and `agents/worker.md` has its passage | every step a subcommand of `skills/judge-loop/scripts/judge-loop.py` that prints one line, with a module per job in `judged_loop/` beside it; the judges' prompts in `skills/judge-loop/prompts/`; a project's loop files in its `plans/loop/` |
| Code cleanup | `skills/code-cleanup/` | typed by the user in the planner only (`disable-model-invocation`); the practices with their sources in `references/`, the survey and the ledger check in `scripts/survey.py` |
| Weekly roundup | `skills/weekly-roundup/` | figures in `week_report.py`, the archive in `build_archive.py`, pictures of the repos in `snapshots.py` with one recipe a repo in `capture_recipes.json`; originals live in `~/.claude/weekly-roundup/<weekStart>/` |
| Planner's research pick | `planner-mcp/` | `planner-mcp/server.py` (the MCP server `research-catalog`, declared in `agents/planner.md` only) and `planner-mcp/catalog.py` beside it: every research file's note with no model call below 100 files, one call from 100 up; a file marked `Replaced by:` is left out and one marked `Corrected by:` says so in its note |
| Researcher's look-up count | `agents/researcher/` | `lookups.py`, started by the hooks in `agents/researcher.md`'s frontmatter after each tool call but Write: it shows the researcher `look-ups used N`; the budget and what to do at which count are in the prompt |
| Hooks | `hooks/` (the usage guard, `hooks/usage-guard/`: refuses one call at a time: launches past a limit, guarded-file writes, the cap, the plan and big models, each ending with the command that passes or the user's `guard allow` line, and never a Yes/No prompt; what it cannot read runs; state in `~/.cache/claude-guard/`; the format hook, `hooks/format-on-edit/format.sh`: after an edit, `ruff format` on a Python file and shfmt on a shell file, PATH's formatter else the pinned one uvx holds, the same two versions as `test/runner/checks.sh`, silent and exit 0 whatever happens, nothing for a file of the guard) | `hooks/<name>/`, wired in `settings.json` |
| Repo facts by area | `AGENTS.md` (what every session here needs, under 200 lines and 4 KB), `.claude/rules/<area>.md` (the rest, each with `paths:` so it loads when a file of that area is read or edited) | a new fact: one line in its area's rules file; a new area: a new file with `paths:` and a line in `AGENTS.md`'s list |
| Mods | `mods/defer-artifact/` | `mods/<name>/` |
| Evaluator tools | `local-tools/common/`, `local-tools/macos/`, `local-tools/wsl/` | by the system that can run it; Mac-only helpers never in `common/` |
| Assistant | `assistant/` | `assistant/mcp/server.py` holds the seven tools and each one's work is in the module of its name (`overview`, `launching`, `sending`, `layout`, `scheduling`) over the ones for panes, projects, pets and tmux; its guard hook in `assistant/hooks/` |
| Helper | `agents/helper.md`, `helper-mcp/` (reads the wiki, cloned into `wiki/`) | the agent in `agents/helper.md`, its tools in `helper-mcp/server.py` |
| Terminal setup | `terminal/` (tmux.conf, the starship prompt: every system), `bin/tmux-quad`, `iterm2/` (Mac), `wsl/` (Windows Terminal, the WSL notes) | per terminal or system |
| Tests | `test/run` and its parts in `test/runner/`, `test/ceiling.txt` (the most tests there may be), `test/*.bats` by subject, `test/helpers/`, `test/fixtures/` | `TESTING.md`: a new test needs a reason, a deleted one does not |
| Release tools | `scripts/release/` (`rehearsal.sh`: an update on a lived-in machine, with its two `install-*.bash` helpers and the modules `own_settings.py` and `transcript.py`; `docker-image.sh`; `mac-verify.sh`: a PASS or FAIL line per feature of the install on a Mac; `fresh-mac.sh`: how to try one in a new account; `update-from.sh`, `check-version.sh`) | run by hand |
| Repo checks and project files | `scripts/login-check.sh` over `login_check.py` (why this machine asks to log in again; its page is `docs/login.md`), `scripts/find-personal-paths.sh`, `ruff.toml`, `.shellcheckrc`, `.git-blame-ignore-revs` (the commits that only format), `pyproject.toml`, `uv.lock`, `LICENSE` | a repo-wide check goes in `scripts/` with a test that runs it; `bin/` holds commands users run |
| CI | `.github/workflows/install.yml`, `.github/workflows/rerun-mac.yml` | five jobs (Linux, macOS, Windows, WSL, Docker) that each run `test/run` once, 5 minutes at most; the Linux one also runs the smoke tests under bash 3.2 (`.github/scripts/bash32.sh`); `rerun-mac` reruns a macOS job that got no runner (`.github/scripts/rerun-mac.sh`) |
| Records | `ARCHITECTURE.md`, `TESTING.md`, `CHANGELOG.md`, `AGENTS.md`, `.claude/rules/`, `.claude/CLAUDE.md`, `README.md` | rewrite a stale line in place |
| Writing guides | `docs/` | a guide the agents read: `docs/<name>.md` |
| Sample project | `examples/first-project/` | the wiki's walkthrough project; change it with the wiki page |
| Plans and research | `plans/` (gitignored, this machine only) | research in `plans/research/`, one topic a file |

## Decisions

<!-- At most 20 lines (blank ones not counted). Rewrite a replaced decision in place; git holds the history. -->
- One test command, `test/run`, locally and in CI, so a pass means the same thing everywhere.
- bats-core runs the tests: the maintained runner that works on bash 3.2 and Windows Git Bash.
- The suite is small on purpose: one smoke test per feature, one real install, and the bugs that reached a real machine. 795 tests kept a small app waiting 10 minutes (2026-12-19). `test/ceiling.txt` stops it growing back: only the user raises it, a new test says why it is there, and any test may be deleted without another one covering it.
- Code is written by Google's Python and shell style guides and PEP 8, with lines up to 120: one statement a line, one job a function, comments for reasons only. `ruff`, `shellcheck` and `shfmt` check what a program can check, at pinned versions through `uvx`, so every machine agrees.
- Nothing fails on seconds. A run uses no result cache and picks no tests, so `PASS` always means all of them.
- The test files run one at a time, so a run leaves the machine usable. Beside them goes one lane, no more: the long scenarios (`test/helpers/stories.bash`: an install, an unattended run, a container, the MCP servers), the static checks and pytest. A scenario runs once and its tests read what it left; the lane and fewer program starts took a run from 81 to 27 s (45 s since the linters read every file).
- Every test starts from a throwaway home; the install tests also start from a lived-in one, because 11 errors reached a real Mac while tests only began clean.
- An install never overwrites or backs up a file of the user's own; it says `kept yours`.
- The root `CLAUDE.md` is every installed user's global file; repo-only instructions live in `.claude/CLAUDE.md`.
- An unattended run builds in phases: each builder session builds one phase, the checks of the phases so far and a checker on another model decide which builds are clean (no failed check, no open finding), a judge keeps one of two or more, each phase opens with one `direction-setter` session that gives every builder a different direction (refused when two say the same plan, names taken out; they replace the approach lines the director used to ask for), and every builder starts the next phase or round as a new session on the kept or best build. Nothing stops a build because another finished, the caps (dollars a session, rounds a phase) are the user's, and the kept build stays on branch `auto/<run-id>/kept` until the user says yes to the evaluator.
- An unattended run ends with the app shown, not the process: a gallery of real outputs, a report about the app worded by `docs/report-style.md` (every screen opens with `Answer:` and one sentence from the run's data, every line is a full sentence, a builder goes by the name of its direction and ids stay in comments; a "Directions tried" screen per phase says what each builder was told and what only it had), and the evaluator waiting in the pane. The evaluator's questions open the same way, and its verdict file is written as such screens (the `Verdict:` line and headings stay for the agents that read it; `local-tools/common/md2screens.py` checks it and draws one phone picture per screen). Where a picture may end without slicing a line is measured in the page by `local-tools/common/phone-cuts.js`. The run's report file shows the screen pictures only (each screen's text is a comment over its picture) and each picture starts a phone part of its own.
- On a Mac the evaluator opens items in a separate Firefox, never moving the user's terminal or browser.
- A result judged by eye converges through a loop the plan switches on (`## Judged loop`, the user sets the time limit): 3 candidates a round, fresh tool-less judges that see one candidate and no history, a second session confirming each major, keep-or-reset in git, and anchors judged before the first round and again at a pass, because a judge that passes a known-wrong result makes every score worthless. The user's own judgements enter through the plan only (`Rejected:` and `Accepted:` lines the planner writes from a pilot's eval and from labelling the references): they become anchors and reach every judge's first turn, and nothing asks the user while the worker runs.

## Next

<!-- At most 10 lines. Delete a finished one. -->
- Fix test-speedup naming the class, not the test, for Maven and Gradle, and `unknown` for Gradle- or pytest-only projects.
