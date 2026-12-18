# Architecture

The clone is the config: `./install.sh` links files from here into `~/.claude`, so an edit in either place is a change
to this repo. `test/run` checks that every path named here exists.

## Parts

| Part | Folder or file | New work goes |
|---|---|---|
| Installer | `install.sh`, `bin/merge-settings.py`, `bin/resolve-kept-edits.py`; guides `INSTALL.md`, `UPDATING.md` | a new installed item: a link in `install.sh` and a `--check` line |
| Installed global config | `CLAUDE.md`, `settings.json`, `statusline.sh` | `settings.json` is edited by the user, never by a Claude session |
| Agents | `agents/` (hand-off rules `agents/USAGE.txt`) | one `agents/<name>.md` per agent |
| Report writer | `agents/report-writer/`, `agents/evals/report-writer/` | build steps in the first, checks and golden reports in the second |
| Skills | `skills/` | `skills/<name>/SKILL.md`, its scripts beside it |
| Run scheduling | `skills/run-agent/`, `bin/run-agent` | `skills/run-agent/scripts/`, the MCP tools in `skills/run-agent/mcp/` |
| Unattended workflow | `agents/director.md`, `agents/orchestrator.md`, `agents/direction-setter.md`, `agents/builder.md`, `agents/checker.md`, `agents/judge.md`, `skills/autopilot/` | decisions in the agent files, every mechanical step a subcommand of `skills/autopilot/scripts/autopilot.py` that prints one line; planted faults in `test/faults/autopilot/` |
| Judged loop | `skills/judge-loop/` (the worker's run skill), `skills/judge-loop-setup/` and `skills/judge-loop-pilot/` (the planner's: when to write the section, and the pilot before it), all three hidden (`disable-model-invocation`) and read by path; one `## Judged loop` bullet in `agents/planner.md` names the setup skill, and `agents/worker.md` has its passage | every step a subcommand of `skills/judge-loop/scripts/judge-loop.py` that prints one line; the judges' prompts in `skills/judge-loop/prompts/`; a project's loop files in its `plans/loop/` |
| Planner's research pick | `planner-mcp/` | `planner-mcp/server.py` (the MCP server `research-catalog`, declared in `agents/planner.md` only) and `planner-mcp/catalog.py` beside it |
| Hooks | `hooks/` (the usage guard, `hooks/usage-guard/`) | `hooks/<name>/`, wired in `settings.json` |
| Mods | `mods/defer-artifact/` | `mods/<name>/` |
| Evaluator tools | `local-tools/common/`, `local-tools/macos/`, `local-tools/wsl/` | by the system that can run it; Mac-only helpers never in `common/` |
| Assistant | `assistant/` | its server in `assistant/mcp/`, its guard hook in `assistant/hooks/` |
| Helper | `agents/helper.md`, `helper-mcp/` (reads the wiki, cloned into `wiki/`) | the agent in `agents/helper.md`, its tools in `helper-mcp/server.py` |
| Terminal setup | `bin/tmux-quad`, `iterm2/`, `wsl/` | per terminal or system |
| Tests | `test/run`, `test/lib/fastbats` (runs a quick file without bats on the user's machine), `test/fixtures/pyhost/server.py` with `test/helpers/pyhost.bash` (one long-lived Python for a test file, Linux), `test/quick/`, `test/machine/`, `test/docker/`, `test/wsl/` (real WSL only), `test/helpers/`, `test/fixtures/` | `TESTING.md`, "Add a test" |
| Test trust | `test/features.txt`, `test/review.md` (tests per feature before and after the merges, faults caught), `test/faults/`, `test/results/` (`test/results/times.txt`: seconds per test file of the last run, slowest first; `test/results/file-ms.txt`: the last milliseconds of every test file, the order the next run starts them in), `test/lib/`; `bin/release/faults`, `bin/release/repeat`, `bin/release/trust-report`, `bin/release/redgreen.sh` (old bugs replayed) | a feature row or a fault patch beside the others |
| Release tools | `bin/release/` (moved here from `test/`: rehearsal, red runs, replay page, faults, repeat, trust-report; `bin/release/session-waits`: where a session log's minutes went) | run by hand before a release |
| Repo checks and project files | `bin/find-personal-paths.sh`, `pyproject.toml`, `uv.lock`, `LICENSE` | a repo-wide check goes in `bin/` with a test that runs it |
| CI | `.github/workflows/install.yml`, `.github/workflows/rerun-mac.yml` | calls only `test/run` (the weekly repeat jobs: `bin/release/repeat`); `rerun-mac` reruns a macOS job that got no runner (`.github/scripts/rerun-mac.sh`) |
| Records | `ARCHITECTURE.md`, `TESTING.md`, `CHANGELOG.md`, `AGENTS.md`, `.claude/CLAUDE.md`, `README.md` | rewrite a stale line in place |
| Writing guides | `docs/` | a guide the agents read: `docs/<name>.md` |
| Sample project | `examples/first-project/` | the wiki's walkthrough project; change it with the wiki page |
| Retired tools | `bin/archive/` | a tool nothing installs or calls moves here |
| Plans and research | `plans/` (gitignored, this machine only) | research in `plans/research/`, listed in its README |

## Decisions

<!-- At most 20 lines (blank ones not counted). Rewrite a replaced decision in place; git holds the history. -->
- One test command, `test/run`, locally and in CI, so a pass means the same thing everywhere.
- bats-core runs the tests: the maintained runner that works on bash 3.2 and Windows Git Bash.
- `test/run` takes a tier or `--only <feature>` and nothing else; faults, repeat and the report are release tools.
- While fixing one thing a change runs `test/run --test "<words>"`; before a commit plain `test/run`, which holds the core files (`# core`: the two whose subject is the whole repo or the install, `installed-text` and `install-keychain`) and the quick files of the features whose path prefix in `test/features.txt` the change touched, starts no file that passed before with the same inputs, leaves the quick files with a `# heavy: <why>` line to CI (counted on the `left out` line, run when changed themselves), and never fails on time (it prints `time:` and `slow:` lines; CI holds the limits and the quick tier's budget, `test/budget.txt`). Before a push each changed `test/machine/*.bats` runs alone; the features on a `left out` line are CI's, whose pull-request jobs run the touched features' machine files first (`machine: touched`, then `machine: rest`). A test that starts tmux or `install.sh`, or takes over 1 s alone, lives in `test/machine/`, as does pytest; a quick test has 5 s and a quick file 60 s. `all`, `machine`, `docker`, `wsl`, faults and repeat refuse without `--release` (CI passes); why: `docs/test-speed.md`.
- Tests are counted from their tags; the feature list holds no numbers, so adding a test edits one file.
- Tests that differ only in input and expected answer are one test over a case list (`pcases` in `test/helpers/run-agent.bash`); it prints `case: <input>` and a failure names the case. Different behaviours are never merged; a test is deleted only when a named test covers it.
- Stand-ins in the quick tier must be compared with the real tool in the machine tier (a test tagged `standin:<id>`).
- Every test starts from a throwaway home; 11 errors reached a real Mac because tests began clean and faked what failed, so lived-in homes are tested too.
- An install never overwrites or backs up a file of the user's own; it says `kept yours`.
- The root `CLAUDE.md` is every installed user's global file; repo-only instructions live in `.claude/CLAUDE.md`.
- An unattended run builds in phases: each builder session builds one phase, the checks of the phases so far and a checker on another model decide which builds are clean (no failed check, no open finding), a judge keeps one of two or more, each phase opens with one `direction-setter` session that gives every builder a different direction (refused when two say the same plan, names taken out; they replace the approach lines the director used to ask for), and every builder starts the next phase or round as a new session on the kept or best build. Nothing stops a build because another finished, the caps (dollars a session, rounds a phase) are the user's, and the kept build stays on branch `auto/<run-id>/kept` until the user says yes to the evaluator.
- An unattended run ends with the app shown, not the process: a gallery of real outputs, a report about the app worded by `docs/report-style.md` (every screen opens with `Answer:` and one sentence from the run's data, every line is a full sentence, a builder goes by the name of its direction and ids stay in comments; a "Directions tried" screen per phase says what each builder was told and what only it had), and the evaluator waiting in the pane. The evaluator's questions open the same way, and its verdict file is written as such screens (the `Verdict:` line and headings stay for the agents that read it; `local-tools/common/md2screens.py` checks it and draws one phone picture per screen). Where a picture may end without slicing a line is measured in the page by `local-tools/common/phone-cuts.js`. The run's report file shows the screen pictures only (each screen's text is a comment over its picture) and each picture starts a phone part of its own.
- On a Mac the evaluator opens items in a separate Firefox, never moving the user's terminal or browser.
- A result judged by eye converges through a loop the plan switches on (`## Judged loop`, the user sets the time limit): 3 candidates a round, fresh tool-less judges that see one candidate and no history, a second session confirming each major, keep-or-reset in git, and anchors judged before the first round and again at a pass, because a judge that passes a known-wrong result makes every score worthless. The user's own judgements enter through the plan only (`Rejected:` and `Accepted:` lines the planner writes from a pilot's eval and from labelling the references): they become anchors and reach every judge's first turn, and nothing asks the user while the worker runs.

## Next

<!-- At most 10 lines. Delete a finished one. -->
- Vendor bats-core and its three libraries as submodules in test/vendor (until then bats comes from PATH).
- See CI pass on all three systems; Windows has not run the new tests.
- Test the update-by-claude flow without a real login, or keep `bin/release/rehearsal.sh` as a release step.
- Plant faults for the usage guard; compare the five unchecked stand-ins (usage-api, wsl, claude-hooks, claude-mods, claude-permissions) with the real tools.
- Fix report-writer printing a null figure two ways (`agents/report-writer/build.py`).
- Fix test-speedup naming the class, not the test, for Maven and Gradle, and `unknown` for Gradle- or pytest-only projects.
- Fix restore-sessions dropping a correction to a missing pane without saying so.
- Stop the helper server reading `.md` files outside the wiki through `../` (`helper-mcp/server.py`).
- Remove `win.sh geom` from the evaluator, or give the Windows-side tool one (`agents/evaluator.md`).
