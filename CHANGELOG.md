# Changelog

## Unreleased

- `test/run --all` stays fast on a Mac that is busy with other programs: 6 to 9 s on this MacBook at a load of 1.4 to 3 per core, where the version before took 10.5 to 13 s, and 12 to 13.5 s at 11 to 13 per core, where that one took 30.5 s at 10. Up to eight tests of one file run side by side, shellcheck gets its files in 12 parts, the static checks go beside the two streams of test files, and the longest tests make their independent calls at once. No test was deleted.
- `test/run --all` starts about 1,400 processes where it started 3,551, with no test deleted, and took 13.5 s on this MacBook on mains power. The scripts it tests start fewer programs too, with the same output: the status line (it asks jq once and counts its own checksum), `evshow.sh`, the Mac's `win.sh` and `win-app.sh`, `run-agent.sh` and its runner, and `scripts/find-personal-paths.sh`. The tests that type into a real tmux are in `test/tmux.bats`.
- `test/run` starts fewer programs and covers what changed: a plain `test/run` runs only the tests `test/map.txt` gives for the changed files and ends `ran <n> of <m> local tests; --all runs the rest`, and `test/run --all` is the full run before a hand-off. Most `.bats` files run through `test/runner/drive.py` without bats, the hook checks of the agents test run in one Python process, and tests use checked-in stand-ins (`test/fixtures/stand-ins/`). A full run on this MacBook on battery went from 40.5 s and about 4,800 processes to 22 s and about 3,600; one named test from 2 s to 0.5 s. The `time:` line gives the processes started. `test/limits.txt` has aims (`aim_test 1`, `aim_run 10`) beside the maximums: `test/run` prints nothing about them, and the worker's hook names the tests over their aim after a run (`test/results/last-times.tsv`).
- A check allowance for workers, and a short test suite that stays short. The worker's hook (`agents/worker/wait.py`) now adds up the seconds of a round's commands of a minute or more, tells the worker after each what is used and left of 60 minutes (a plan changes it with `Check allowance: <minutes> min`), and with none left refuses another slow run (a command that took that long before, or the same script asked for the same kind of run with other arguments) while quick work goes on: edits, written files, `--help`, a build that only stood beside a slow command; a run a plan marks `User-asked run:`, a plain wait, installs, downloads, `git` and `gh` are not counted. Each long command is recorded in `~/.claude/worker-allowance/`. Across the agent files one line orders a full suite run, the worker's; the plan checker and the evaluator read `test/results/last-run.log`, a check is under 60 seconds by default, and a whole-length run has one owner and one trigger. `test/run` on your machine leaves out the tests tagged `slow` (CI runs them), gives shellcheck only the files that differ from `origin/main`, prints its five slowest tests and the machine's load and power beside its time, answers at once from a pass of the same day on unchanged files (`--rerun` runs anyway), fails a test over its limit in `test/limits.txt` on a quiet machine and warns on a busy one, and fails when a ceiling or limit is looser than on `origin/main`. The three-handoffs test is deleted: the twelve-runs test covers the same bug. The container install is `slow` too, so a local run starts none with Docker on; two pairs of `slow` tests that read one scenario are one test each. The static checks ask git once for all files, and the test of `test/run` makes five inner runs in place of seven.
- The review edits nobody asked for are taken back: the director, the helper and the report-writer read as before, and the planner no longer opens each step with a line of text. The planner is changed where your objections started: a look the findings rank first is its default and not a menu, an option after research is a result you could mean by your own words, "no precedent found" is said only when a researcher searched (the researcher now answers `precedent: not searched` otherwise), a finding that contradicts an answer brings ways to reach the same goal and not a smaller one, a question whose options are still being researched waits, and an item you turned down is asked next as what you pictured. For several workers it writes a `plans/PLAN.md` per worker in a folder of its own and gives one `/run-agent` line joined by `+`. The game worker builds what was asked and notes the rest, leaves a refused action out and takes a different step, reads its clock times from `date`, no longer fixes "Worth a look" items unasked, and has one rule for the whole-game simulation. The worker (`agents/worker.md`) carries the same changes, and its lines on long runs, on checks before a push and on the judged loop's file no longer disagree with the rest. The evaluator writes and checks `plans/EVAL.md` before it starts the next agent, may ask while the set page is open, and no longer names a file other projects lack. `docs/agent-style.md` has rules 16 and 23 repaired, four qualifiers and 33 practices from today's reading of Anthropic's pages.
- The planner asks no question, in any wording, about how the result is judged, measured, scored or marked, or about how much of your time judging takes: it picks the measure itself, and its default needs none of your time. The judged loop's replan no longer asks "This is it / Not this" for each reference: it labels a reference only from words you already gave.
- The usage guard no longer stops run-agent chaining: every call of the installed `run-agent.sh` (a start, a booked run, `--handoff`, `--jobs`, `--cancel`, `--dry-run`) counts as no launch wherever it stands in a command, so the 95% stop, the 2-at-once rule and the launch plan let it through. Ten worker hand-offs were refused at 99% between 12-24 and 12-28 and the next worker came up to 4 h 33 min late. A `claude -p` in the same command is still counted and refused. The worker (`agents/worker.md`) gets the rules the game worker has: a test only for a feature's smoke check or a bug that happened, the whole suite once before the hand-off, a long run only when the plan quotes you or no short check shows a criterion, once, in the background, with other work meanwhile; it starts the plan checker in the background too, and has the wait reminder hook.
- Less waiting, fewer questions. The planner no longer asks how you would tell the result is right: it writes `## Done when` and the acceptance lines itself as its defaults, and a check you mention goes in as you said it. A plan asks for no whole-length run (a scripted full game, a full-length simulation) unless it quotes you asking for one, and `Guard:` belongs to a plan with a `## Judged loop` section only. The game worker makes a long run only in those two cases, once, in the background, and builds meanwhile; a new hook (`agents/worker/wait.py`) reminds a worker after a foreground command that ran a minute or more, or that slept or polled, and refuses nothing. The plan checker is as thorough as before, runs each try in the foreground, starts no background run, never sleeps or polls and repeats no try; the game worker starts it in the background and goes on with work it is not trying.
- Check before a hand-off: a worker now has a fresh read-only subagent, `plan-checker`, try every check of `plans/PLAN.md` against the build before it hands off. It fixes what comes back unmet, has those lines checked once more, and opens `plans/WORKER_NOTES.md` with the lines still unmet and the checker's reason, or "checker found none". The evaluator's first card shows that opening, and `plans/EVAL.md` gets a `Checker:` line with what the checker left and what you then found unmet. The usage guard lets a worker start `plan-checker` unchanged (on Opus); it counts in the 3 at once.
- Plans and research start from what is there: when the ask changes something that exists, the planner's round 1 opens with "how it is now", a few statements with file and line and one question asking what is wrong; a researcher checks each correction. A researcher re-opens the source behind every claim it takes from an earlier research file (`Checked again: <date>, held` or `could not confirm <what>`), and every research file ends with a `Not searched:` line. A plan's Facts name the commit they were read at, and the worker rereads each fact whose file changed since.
- The usage guard reads your real usage: the status line saves both percentages, both reset times and the time on every update (`~/.cache/claude-guard/usage-reading`). While that reading (or the assistant's `usage.json`) is under 10 minutes old, a worker is warned from 80% of the 5-hour window or 90% of the week and refused new subagents and headless runs from 95% of either, with the percentage, the window, the reset time in ET and `guard allow usage 30 "<why>"`; the 30-a-day rule is off, the limits of 3 subagents and 2 headless runs stay. Without a fresh reading the 30-a-day rule applies as before. `replay_bash.py --blocked --reading <percent>` prints how many past stops remain.
- The worker's default model is Opus at medium effort (it was Sonnet), and run-agent's question offers the other models to type. The evaluator is in phone mode by default: cards as pictures in the chat, nothing opened on the desktop unless you ask to be shown a card; `evaluator "desktop"` gives the page beside the terminal.
- CI: `rerun-mac` now reruns a macOS job that got no runner up to attempt 8 (it stopped at 4). On 2026-12-23 run 51445652466 on main got no Mac four times and stayed red, with no test failed, until a fifth attempt started by hand passed.
- Six changes made on this branch after the config comparison are reverted, because none proved worth taking: `install.sh --dry-run` and `--uninstall`, the assistant on `model: opus`, `disable-model-invocation` on the autopilot skill, the worker's bar for `AGENTS.md` notes, the `## Gotchas` headings copied into seven skills, and the narrower `settings_merged` check in `mac-verify.sh`.
- `/review-skill` no longer points a git diff at `/code-review`, which `settings.json` turns off: asked about a diff, it reads the diff itself and audits each `SKILL.md` the diff changes.
- `agents/USAGE.txt` describes the unattended run as it works now: phases, a direction-setter, a checker on another model, the caps (dollars a session, rounds a phase), and a kept branch that is merged only on your yes to the evaluator. It used to say the orchestrator merges and that there is no cap.
- The usage guard's README gives one pair of warning counts, 24 and 29 of 30, the ones the code uses (one line said 20 and 25).
- `.claude/rules/tests.md` no longer names `test/quick/` and `test/machine/`, which are not in the repo; it names `test/usage-guard-cases.bats` and `test/statusline.bats`.
- `helper-mcp/check-wiki-quotes` now runs inside the helper's smoke test: on a scratch wiki always, and on the real `wiki/` where it is cloned.
- Missing from the notes of v1.4.0 (commit ebcaae0, 2026-12-17): the evaluator shows one picture card per done-check and a "Worth a look" card, asks one question with four next steps, takes your typed words as the verdict and ships in the same session; `phone-shot.sh <out> set <label> <png>...` writes one page holding those pictures in order at phone width.
- Catch-up after a comparison with other published configs and Anthropic's guidance (Claude Code 2.1.357). The status line shows the context window's use and when the 5-hour window resets, in US Eastern (`ctx 42% 5h 12% →7:00PM`). The weekly roundup prices Opus 5.6 at $4/$20 and Sonnet 5.6 at $2/$10 per million tokens (Opus 5.6 was counted at half). The worker and builder no longer list the removed `TaskOutput` and `TodoWrite` tools. The planner rereads its written plan once before the hand-off (a requirement with no acceptance line, a placeholder, a name used two ways). New `hooks/format-on-edit/format.sh` formats an edited Python file with ruff and a shell file with shfmt; `./install.sh` links it and it runs only once `settings.json` has its `PostToolUse` entry, which is the user's to add. `AGENTS.md` went from 21 KB to 3 KB: the facts of one area are now in `.claude/rules/<area>.md` and load when a file of that area is read.
- Mac: a fresh install in a new account. `INSTALL.md` step 1 covers a Mac without Homebrew or the Command Line Tools (Apple's `git` stand-in is no longer taken for git), and the installer finds Homebrew's tmux and puts it and `~/.local/bin` on a new account's PATH. `/restore-sessions` finds the stop time of a Mac, the usage guard knows a Claude session there by its parent process, and the evaluator's Firefox no longer installs a waiting update. `scripts/release/mac-verify.sh` prints a PASS or FAIL line per feature on a Mac, `scripts/release/fresh-mac.sh` how to try a new account, and `update-from.sh` also works after the release. The status line's contented mascot is drawn whole under Apple's bash 3.2.
- The usage guard's refusals, two skills and the release rehearsal no longer call the user "he" or "his". `scripts/release/his_settings.py` is now `own_settings.py`.
- usage-guard stops less and never stops the work. A worktree's own copy of the guard, a script that makes its own home folder, a python or node read of `settings.json`, and `sh -n`/`bash -n` anywhere in a command now pass, and a command the guard cannot read runs: of 120 stops in the author's log, all 91 harmless ones pass and 19 of the 20 true ones still stop (the 20th passed before this change too). A python or node file a command runs is no longer read as shell text. Nothing asks Yes/No any more: what asked is refused at once, for that one call, with a last line that is the smaller command or the `guard allow …` line you can type. `python3 hooks/usage-guard/replay_bash.py --blocked` prints the table for your own log, the same from a worktree as from the installed clone (`--guarded` tells the hook which folder is the installed guard).
- weekly-roundup: every figure is in points of the weekly cap, so a week that used 180% sums to 180 in each group and in the archive (`Unused` is left out at 0); weeks already in the archive stay as they were stored. Each project's picture shows the repo at the last commit of that week (`snapshots.py`, `capture_recipes.json`), with no caption; it is kept in `~/.claude/weekly-roundup/<weekStart>/` and in the page, and a week built again keeps it. Earlier weeks get no pictures.
- `phone-shot.sh --desktop` takes a 1680x640 picture; without it the size stays 390x844.
- The planner looks for precedent before it picks an approach: each open question gets its own researcher, the plan names who did it, with what result and on what kind of evidence, or says "no precedent found" and marks the requirement assumed. It asks you about goals, taste and how you will judge the result; a small detail goes to the worker as "(worker's choice)" with the outcome it must serve.
- The researcher ranks its sources, labels every line with the kind of source, reports disagreements, reopens what a recommendation rests on, and writes its own `plans/research/<slug>.md`; the planner gets the gist and the path.
- The past-research finder reads its notes with no model call below 100 files (about 0.02 s, where it took three calls, about 31,600 tokens and $0.10) and makes one call from 100 up, which may answer "none". The planner calls it once a session.
- The researcher sees `look-ups used N` after each of its tool calls (a hook in `agents/researcher.md`, `agents/researcher/lookups.py`; failed calls count, and it keeps the count itself when no line comes). The budget in its brief is the cap: it stops searching 3 calls before it and uses those 3 to open its deciding sources again. The "up to 5 calls past" allowance is gone.
- The researcher runs its Bash commands through `bash -c` and defines no shell functions, so zsh's "no matches found" and an alias such as `g` no longer break a probe.
- Sources that disagree: the researcher follows the original record under a summary (source code, a paper's table, a changelog, the author's own report), then the more recent one, then the closer fit; pages repeating one source count once, and what stays open is a `conflict:` line.
- A research file is laid out for the planner that reads it: `Answers:`, `Researched`, a `Contents:` line past 100 lines, then `## Recommended` with the choice in its first sentence, `## Asked`, `## Approaches` (each under the same six labels), `## Facts`, `## Also found`, `## Not settled` ending `Check again when:`.
- The past-research finder leaves out a file marked `Replaced by: <file>` and shows `Corrected by: <file>, <what changed>` in a file's note; the researcher adds the fitting line to an earlier file its finding replaces or corrects.
- `scripts/login-check.sh` (WSL and macOS) says in its last line why Claude Code asks to log in again and what fixes it, and adds a line to `~/.claude/login-check.log`; `--fix` moves a leftover refresh lock aside while no `claude` runs. `docs/login.md` ranks the ways to log in less often, with their costs. The weekly-roundup container test uses a `claude setup-token` token in place of a copy of your login, and the assistant's usage reader looks in the Mac's Keychain before the credentials file.

## v1.4.0 — 2026-12-22

- Release tools: `scripts/release/check-version.sh [tag]` exits 0 only when `pyproject.toml`, `uv.lock` and the changelog's top released heading name one version (and the tag, when given); `test/run` runs it with the static checks. `scripts/release/update-from.sh <tag>` installs that real release into a scratch home, tags this commit as the next release in a scratch copy of the repo only, updates by `UPDATING.md`'s own commands and prints `--check`'s result, the recorded version and the two changed settings. From v1.3.1 it ends `all checks passed`.
- Settings: the usage guard's `PostToolUse` hook also runs after `Edit`, `Write`, `NotebookEdit` and `MultiEdit` (matcher `Bash|Monitor|Edit|Write|NotebookEdit|MultiEdit`). An update with `--settings merge` puts the new entry in the place of the old `Bash|Monitor` one: `scripts/merge-settings.py` now replaces a hook entry an earlier release wrote (the same hooks under a matcher that names fewer tools) and keeps every other entry of the user's.
- Docs: `UPDATING.md` step 8 has the 1.3.1 to 1.4.0 bullet (`cleanupPeriodDays`, the hook matcher, the `schedule` to `run` rename); `INSTALL.md` step 1 checks for `uv`; the README counts twelve skills and, with the wiki, describes the usage guard as asking.
- The usage guard asks instead of stopping: an edit of a guarded file, a launch past the daily cap or the launch plan, and a direct opus/fable `claude -p` show a Yes/No prompt (a scheduled worker is refused with the exact `guard allow <edits|cap|plan|model> <minutes> "<reason>"` line). Reads, notes and text that only names guard files no longer count as tampering, a script is judged by what it writes, and `judge-loop.py page|status`, `run-agent.sh --list|--parse|--next` and `bash -n` start no claude. A worker writes a launch plan before its first launch, is warned at 24 and 29, and books a worker for 12:05 AM at the cap. Yesterday's `guard usage` totals are saved each day and `cleanupPeriodDays` is 3650. Fixed on the way: an interactive `claude --agent` was blocked for lacking `-p` flags.
- The usage guard counts a launch the user approves with Yes toward the day's 30 and the launch plan (it was not counted), and saves the totals of every past day that has a launch count at the next worker start, not only yesterday's.
- The usage guard refuses a scheduled worker's guarded action itself (a hook deny, not an ask): with `denyInsteadOfPrompting` Claude Code denied an ask on a `~/.claude` file with its own reason, and the worker never saw the `guard allow …` line.
- `/restore-sessions` brings back every session that was open at the stop (several in one repo and those started in a `plans/` folder too), asks only above 8, and answers with one line per session, up to 5 recent ones you can add with "also <name>", and a count of the rest. It looks at Claude's process files in place of the screen, so text you type meanwhile is no failure; it answers the "Resume from summary" menu and types `Continue` into a session that was cut off mid-task; it leaves the pane you typed it in where it is and never makes a fifth pane. "and close this session" ends that session after its reply. One script, `restore.sh`, runs all steps.
- Cleanup, part 10: `test/run` is a short entry file over `test/runner/count.py` and `test/runner/checks.sh`, the linters cover the test code too, and the test helpers and the weekly-roundup container test are one function a job. Fixed on the way: `test/run --test "test_"` failed on files that hold no such test. A fresh reader's finds: `test/run` counted "2 failed, 1 error" of pytest as one failure, a long scenario could run twice at once, and the container test checked its second run against a log that also held the first.
- Cleanup, part 9: restore-sessions' `find-sessions.sh`, `plan.sh` and `verify.sh` start Python programs of one job a module, and its `apply.sh` and test-speedup's `measure.sh` are one function a job. Fixed on the way: a pane tmux could not make left two other panes swapped; a correction to a pane that does not exist was dropped without a word; a session that ended earlier was listed under the wrong folder; `verify.sh` could not read a model without a minor version; `apply.sh` ended 0 after a failed step and made an extra session when no window was attached; a flag without its value went on to a strange error; `measure.sh` gave jest and vitest none of the arguments after `--`, listed no failures for Go, lost the tab on a Mac, and left out a Gradle or Maven test whose report writes `time` before `name`. A fresh reader's finds: a new window got the first free number, not the planned one, and no terminal opened for it; the pet and resume lines were typed into a session made since the plan; a Windows Terminal window that did not open was called "in the taskbar"; `measure.sh` timed an up-to-date Gradle run that ran no test, and two runs started at once could both get the lock.
- Cleanup, part 8: weekly-roundup's `gather_data.py` is a short entry file over six modules, and the people and the folders that count toward another project are in `people_and_folders.json`. Fixed on the way: commits of the window's first day made before the current time of day were left out (17 of 30 counted at 12:32 PM), and a git command that fails or a transcript that cannot be read is told on stderr. A fresh reader's finds: a repo whose name starts with another's (`app-web`, `app`) had its sessions counted twice, and a login inside an https remote went into the page.
- Cleanup, part 7: `install.sh` is a short entry file over five scripts and one Python module in `install/`, `statusline.sh` is built from segments with its easter eggs in a table, and the release tools lost the checks nothing ran. Fixed on the way: `--check` stopped at a missing or broken settings file and said nothing about the rest; `--settings replace` dropped your plugin folders; a quote in `--projects` broke the saved choices and a misspelt `--agent-clash`, `--statusline x` or `--settings x` was taken; a long font list read as "no Nerd Font"; why systemd refused the volume service was swallowed; on a Mac the status line started its log scan again at every drawing; the update rehearsal updated to the latest release, not to the one under test. A fresh reader's finds: `--check` passed a link whose file is gone, and stopped when the assistant's agent file named no server; `--statusline squid` after `plane` left the plane's line in the shell rc; a refused volume task was not said; `settings.json` lost its accents and dashes.
- Cleanup, part 6b: `winctl.ps1`, which opens, shows and finds Windows windows, is a short entry file over four scripts and two C# files of one job each; actions nothing called are gone, and an error that was swallowed is written. `terminal-volume.ps1` reads as code.
- Cleanup, part 6: the evaluator's and the phone tools are functions of one job each, with the page making in Python modules of their own and the Mac's Firefox driver in three files. Fixed on the way: `win.sh me` said it worked when it had not; a `|` in a title or URL broke a window request; a quote inside an argument of `win-app.sh --hidden` was lost; a project path with `.` or `_` had no transcript found; a show that passed midnight got a negative time; `phone-shot.sh` looked for Playwright in two named projects, took node 9 for newer than node 10, drew a missing file as an empty page and lost reversed text and links of a terminal; `md2html.py` read emphasis inside code and split a table cell at `\|`; the help of three tools was cut short.
- Cleanup, part 5: run-agent's `parse.py`, `launch.py` and `jobs.py` are short entry files over a module per job, and `run-agent.sh` and `runner.sh` share their tmux, folder and job code. Fixed on the way: `at 12`, `noon tomorrow`, `9pm ET`, `at two hours` and `-C=<dir>` were misread or asked about; `this week` crashed the confirm step; `--at` with no value was passed on to claude, which refuses it; "drop it" kept a time already past; a clock outside US Eastern showed its own times as ET; a stray file in `jobs/` stopped `--jobs`; a refused model or effort named the default of the installed agent, not the project's. Also fixed: `cancel` after a `+` or `;` cancelled a run although the line was refused; "yes, but with opus" started without opus; a ` | ` in a prompt ended it and started the run unasked; an answer could change a word inside the quoted prompt; an apostrophe joined two runs; a group's own options went to claude; `--allowedTools` lost its capitals; `tonight at 12` was noon; `in half an hour` was no time; outside tmux folders were made unasked; the printed command lost the quotes of a prompt or a flag; the README beside the agents counted as an agent. The usage API is asked only for a run that hangs on the window, and why it failed is printed. ruff now checks `skills/*/scripts` too, which a bare folder name in its exclude list had left out.
- New skill `/code-cleanup [folder]`: typed in `claude --agent planner`, it surveys the project, has its code audited against a list of the faults AI agents leave, asks one round of questions and writes a cleanup plan whose proof is recorded outputs. Practices for Python, shell, TypeScript, JavaScript, Rust, C# and GDScript ship with it. Only the user starts it.
- Cleanup, part 4: the report writer's `build.py` and `check.py` are short entry files over a module per job. Fixed on the way: a figure without a value stopped the build or printed a bare unit; text with an `&` was escaped twice; the golden report was measured against another study's question; an unreadable line of the ledger was lost without a word; a page break hid the sections above it from the checks; the checker line counted as one of the last paragraphs; a cut-short `::checker` line ended in a traceback. The reader's findings: a typed number that ends a sentence passed the figures check, findings of two checker loops in one object counted as none, and a Mac's or Windows' browser folder was not looked in.
- Cleanup, part 3: `autopilot.py` and `judge-loop.py` are short entry files over a module per job (`autopilot_lib/`, `judged_loop/`), and the run report and the eval's screens share `local-tools/common/phone_screen.py`. Fixed on the way: a judged loop could lose a candidate's work when its commit failed, a measured command past its time limit left its children running, a negative number lost its sign in `check`, an unattended run's cost left out a session that died, a merge that git refused was reported as a conflict and a failed check, a warning of `Metric:` was read as the score, and a changed `Wanted:` line or reference went unnoticed (a loop begun before this version is asked for one new `check` and `baseline`). An unfinished run started by a version before phases cannot be continued; its folder still serves `--from` and `--against`.
- Cleanup, part 2: the assistant's server (`assistant/mcp/server.py`) keeps its seven tools and hands the work to modules of one job each. Fixed on the way: closing or moving a window's only agent could close the window after it (with tmux's `renumber-windows on`), the helper's `wiki_read` read files outside the wiki, the assistant's guard let a call through when it failed itself, and the other faults the commits name. `workflow_status` says `git_error` when git cannot answer.
- Cleanup, part 1: `scripts/` holds what only maintainers run (`scripts/release/`, `find-personal-paths.sh`, `merge-settings.py`), `terminal/` the tmux and starship files, and files nothing used are gone (the Windows sandbox archive, the test-speed pages, three window tests run by hand). `test/run` checks with pinned ruff, shellcheck and shfmt through `uvx`.
- Tests: the suite is cut from 795 tests to 72: one smoke test per feature, one real install, the bugs that reached a real machine, and the guard's own suite. `test/run` is one command with no tiers, cache or time limits, CI runs the same command in five jobs, and `test/ceiling.txt` (the most tests there may be, raised only by the user) keeps it from growing back. A run takes 27 s here: the files one at a time, one lane with the long scenarios beside them. Gone with it: `test/lib/fastbats`, pyhost, `test/faults/`, `bin/release/faults`, `repeat`, `trust-report` and the weekly repeat jobs.
- `install.sh` reads its saved choices with one python start, `--check` runs `claude doctor` beside the other checks, and a first install asks `claude mcp` once. On Windows the record of copied files is read once and written once.
- `autopilot.sh` imports `autopilot.py` in place of running it, so python keeps it compiled (0.1 s less a call). `run-agent.sh` and `runner.sh` format times and compare folders in the shell, and the runner reads its job with one start (`jobs.py fields`).
- `verify.sh` of restore-sessions works under macOS's bash 3.2 without a tmux socket name (it stopped at an empty list); `parse.py`, the MCP servers and six tools open their files as UTF-8 on every system.
- Tests: `report-writer.bats` and `restore-sessions.bats` take 6 and 12% less time (1.07 to 1.01 s and 1.12 to 0.99 s, medians of five runs taken in turn on a busy machine): the report four tests check is built once, `node --check` runs beside the other tests, and `verify.sh` asks tmux about every pane in one call. `check.py` parses a report's outline and sections once.
- Tests: four more places start fewer programs. The run-agent word lists ask for the agents and the git root once a list (`run-agent-times.bats` 0.69 to 0.44 s), the `wsl-tools` files make their test homes in one go, and `installed-text.bats`, which every plain `test/run` holds, takes 0.12 s (was 0.19).
- Tests: the never-ending Firefox of `phone-fallback.bats` is waited for 0.1 s, not 0.2 s, so an edit to `phone-shot.sh` has more room under its 2 s.
- Tests: CI's WSL job tries its clone, fetch and submodule downloads five times; one refused connection to github.com had failed the job before any test ran.
- Tests: CI's Windows job runs 4 quick files at once (was 6, on 4 cores) and the 12-case `detect` test is two tests: the slowest runners took it past its 15 s twice. No limit changed.
- `measure.sh detect` (test-speedup skill) starts no `grep` without a `package.json` and no `rm` with nothing to remove; its 12-case test took 15.1 s of its 15 s on a slow Windows runner.
- Tests: the shared Python of a test file (`test/fixtures/pyhost/server.py`) ends what still runs through it when the file ends. A stand-in left waiting for its answer made bats wait for ever (`restore-sessions.bats` killed at 900 s on ubuntu and wsl, run 50355400977); that file's own fixture server is now a process of its own.
- Tests: `test/run` asks `uname` once a run, not once a file, and `phone-keep.bats` runs the picture tool from one long-lived Python (1.3 to 0.8 s): an edit of `phone-bidi.py` takes 1.5 s here (was 2.0), of `phone-shot.sh` 1.9 (was 2.0).
- Tests: `test/run` after a one-line edit ends in under 2 s here for every file measured (`test/run` itself 14.4 to 1.7 s, `phone-shot.sh` 7.0 to 1.9, `win.sh` 6.0 to 1.7, the run-agent skill 4.4 to 1.8, restore-sessions, report-writer and the assistant 3.2 to 1.3-1.6), one file at a time, with the tests' names and assertions kept. Fewer program starts in the tests and in `phone-shot.sh`, `run-agent.sh`, the restore-sessions scripts and `measure.sh`; fixtures built once a file; two core files where there were eight; features split so an edit runs only its own files (`wsl-profile`, `phone-mac-tool`, `release-tools`, `pyhost`, `records`, `rerun-mac`). Three of the runner's own test files carry `# heavy: <why>`: a plain run names them on `left out` and CI runs them. A file's last six passes are remembered. Table: `docs/test-speed.md`.
- `phone-bidi.py` looks for its Firefox's port every 0.04 s.
- The restore-sessions plan starts `git` for a session's folder only when it or a folder above it holds a `.git`; `helper-mcp/stamp-wiki` starts one `sha256sum` for its four files.
- Planted faults: seven patches fit the code they patch again; `wsl-profile` has three.
- `statusline.sh` starts one `jq` where it started seven, and no `awk`, `tr`, `cat`, `basename` or `seq`; on bash 4.2+ it formats the day without `date`, and it asks git for the top folder once. A drawing took 86 ms here, now 20 ms, with the same output; `test/quick/statusline.bats` went from 1.8 s to 0.7 s, so a change to the status line runs in about 1.1 s.
- `test/quick/report-writer.bats`: `replace` is a bash function, not a Python start (the file took about 1.3 s alone, now about 1.2 s).
- `phone-shot.sh`: the headless Firefox it falls back to (Linux and WSL without Playwright) runs on a scratch profile with `--no-remote` and is ended after `PHONE_FF_WAIT` seconds (60). On the default profile two at once, or one beside an open Firefox, never ended.
- `phone-bidi.py` with no arguments names `--stop <folder>` in its usage line.
- `phone-bidi.py` with `PHONE_KEEP=<folder>` keeps its Firefox for the next picture (`--stop <folder>` ends it); the four picture test files on macOS use one Firefox each (`test/helpers/phone-keep.bash`). `test/budget.txt` holds 120 s for the quick files in CI's ubuntu step.
- Tests, the run-agent waits: `runner.sh` reads `RUN_AGENT_POLL_S` (1 s, how often it looks for the started `claude`) and `RUN_AGENT_CONFIRM_S` (2 s, how long that process must stay alive to count as started); the run-agent tests set 0.1 and 0.2. `autopilot-report.bats` and `autopilot-run.bats` build one finished run in `setup_file` and five tests start from a copy of it (`ap_file_run`, `from_file_run`): 93 to 66 s and 64 to 55 s here.
- CI: on a pull request the ubuntu, macOS and wsl jobs run the machine tier as two steps, `machine: touched` (the files of the features the change touches) and `machine: rest`; a push to main runs one step. The machine steps start only when the quick step passed. Five autopilot machine files carry `# linux only:` and are left out on macOS (`left to Linux: 5 files`). The macOS machine step prints every test's seconds for the four files that take real pictures (`TEST_TIMES_OF`) and how long Firefox took to start in each (`TEST_STARTS`, written by `phone-bidi.py` through `PHONE_STARTS_LOG`). Homebrew's downloads for tmux and bats are kept between runs, and brew no longer updates itself first. The ubuntu quick step checks the quick files' seconds against `test/budget.txt` (`TEST_BUDGET=1`).
- New `bin/release/session-waits <log>...`: where a session's minutes went (local tests, GitHub CI, sleeps, other calls, the model, the user, stops over 10 min), one table row per session log.
- Docs: which test command when. `test/run --test "<words>"` while fixing, plain `test/run` before a commit, each changed machine file alone before a push; the features on a `left out` line are CI's. `agents/worker.md` gains the rule for waiting on a CI run.
- Tests: three slow quick files start one long-lived Python each instead of one `python3` per call (`test/helpers/pyhost.bash`, `test/fixtures/pyhost/server.py`, Linux only; elsewhere they run as before). A `python3` stand-in first on PATH hands each call to the server, which runs it in a fork with the caller's arguments, variables, folder and streams, and starts the real python3 for what the server does not take. Alone on an idle machine: `helper.bats` 1.7 s to 0.8 s, `report-writer.bats` 4.1 s to 1.3 s, `restore-sessions.bats` 4.8 s to 2.2 s, same tests and assertions. What is left is the scripts' own work and their other programs (`date`, `mkdir`, `cat`: 2.5 ms a start here).
- CI: new workflow `rerun-mac` (`.github/workflows/rerun-mac.yml`, script `.github/scripts/rerun-mac.sh`). When an `install` run ends failed or cancelled and its macOS job was cancelled before any step ran (GitHub had no Mac runner), the job is rerun, up to attempt 4; the run stays red until the Mac tests ran and passed. A job that ran a step is never rerun.
- Tests: `TEST_TIMING=1 test/run` also prints the 15 slowest tests (`time: slowest <seconds> <file>: <test name>`). The `test/run wsl` runner test is three tests of one inner run each (as one it took 15.2 s of its 15 s on Windows, run 50095495059), and the usage test is two (11.1 s as one). The run-agent guard tests' stand-in for a claude process on a Mac falls back to the Intel half of `/bin/bash` where a re-signed arm64e copy is killed (macOS 15).
- CI: the macOS jobs run on `macos-15` instead of `macos-latest`. `macos-latest` is the `macos-26-arm64` image, and its pool left the job without a runner until GitHub cancelled it (three runs on 2026-12-16 and 17); a `macos-15` job pushed beside a waiting one started in 3 s. Runs started three at a time can still leave one `macos-15` job without a runner (run 50112757277), so runs of one commit are started one after another. The Intel image is too slow for the 20 min machine step (probe run 50122493485).
- Assistant on Windows: the projects root is spelled with forward slashes (`C:/.../files`), the form `install.sh` writes. The projects-root test is back to its text on main; its file's home on Git Bash is spelled the same way (`native_home` in `test/helpers/home.bash`).
- Windows and macOS fixes found by CI: the planner's catalog starts the `claude` Git Bash would start on Windows (`claude.exe`, `.cmd` or `.bat` as it is, npm's bare `claude` script through `sh`; before, Windows found only `claude.exe` and a pick returned nothing); `phone-cuts.js` keeps a painted tail of the page, so the last picture on a Mac is no longer cut; the handoff test sorts with `LC_ALL=C`; the runner's own tests use fastbats for their inner runs on Windows (bats took 6 to 8 s to start a two-test file there); the `wsl` job runs each step as user `tester` through `runuser`.
- Windows (Git Bash): `install.sh` writes `projects` and `repo` to `~/.claude/claude-config.json` as `C:/...` paths, and the planner's catalog, the assistant's projects list and the report-writer's cards open a `projects` value written as `/c/...` through `cygpath -m`. Before, native Python and Node could not open the Git Bash form and found no projects. The assistant server takes the home folder from `$HOME` when that is a folder.
- run-agent: a finished run's `done/<id>.json` is written, and its job file removed, before its line is added to `jobs.log`. A reader that saw `failed` in the log could find the run still pending (1 of 300 weekly test runs failed on it).
- CI: a fifth job, `wsl`, runs the quick and machine tiers and the new `test/run wsl --release` (`test/wsl/real.bats`: install.sh finds WSL by itself, `/mnt/c`, `wslpath`, `powershell.exe`) inside Ubuntu 24.04 under WSL2 on a Windows runner. The docker job pulls its base image from `mirror.gcr.io`, tries the build 3 times, runs `test/machine/install-*.bats` with `--init` and prints `scenarios run: <n>` (zero fails). The machine step runs 3 files at once on macOS and 4 on Linux.
- Tests: the run limit (`TEST_MAX_RUN_S`) applies to change runs only and left the workflow; `TEST_TIMING=1 test/run` prints `time: <step> <ms>` for each step and file (CI sets it on Windows); `test/lib/fastbats` names the failing line under bash 3.2; the usage guard's suite passes at 11:50 PM ET (its resend cases start at noon ET of the suite's day, plus one case that confirms across midnight); the phone-page test checks that the picture resolves to a real file through the page's `<base href>`.
- Assistant: the projects list now reads `projects` from `~/.claude/claude-config.json` when `$ASSISTANT_FILES` is unset (before it fell back to `~/files`, which on most machines is not where the projects are). And at the start of every order the assistant answers "Yes, I trust this folder" for any other pane sitting on the folder-trust dialog, naming that folder in its reply; .mcp.json and hooks approvals stay yours.
- Planner, researcher and the two judged-loop skill files were checked line by line against `docs/agent-style.md`. A second round of research is now always called a "research round" (plain "round" is a round of questions), each researcher gets its own fact list and the line names that each one is paid for, the typed-answer rule is stated once and says what "materially different" means, a reason that quoted one user was replaced by one that holds for anyone, and both skill files are read in full.
- `test/run` runs one file at a time by default (`TEST_JOBS` raises it; CI sets its own), so a run no longer takes every core. To stay fast that way, a quick file on your machine is run by `test/lib/fastbats`, a bash script that runs each test in a subshell and prints what bats prints; bats took 0.2 s a file and 50 ms a test before the test began. CI, `--release`, `TEST_ENGINE=bats` and the machine tier still use bats. One file at a time, the whole quick tier went from 60.6 s to 33.9 s and a change touching three features from 25 s to 8.5 s. Two quick tests that ran the machine tier moved to `test/machine/`.
- `test/run` is faster before and between the test files. Its start (lint, feature list, file picking) takes 0.2 s where it took 1.7 s: the lint is one awk run over every file and the picked files come from two greps. A finished file's numbers come from one awk pass, a free slot is filled within 0.05 s, and the files start slowest first by the last run's times (`test/results/file-ms.txt`), no longer by size. The two judge-loop files that run stand-in sessions before their first test moved to `test/machine/` (`judge-loop-check.bats`, `judge-loop-person.bats`); the wording tests stay in `test/quick/judge-loop-person.bats`.
- The planner's judged-loop rules are two hidden skills, read by path. `skills/judge-loop-setup/SKILL.md` holds the modes, the time-limit menu with its costs and the section's lines; `skills/judge-loop-pilot/SKILL.md` holds the pilot plan, "Skip the pilot", the replan steps, the labelling questions and the `Rejected:`/`Accepted:` lines. Both set `disable-model-invocation: true`, so no session's skill list names them, and `agents/planner.md` keeps one `## Judged loop` bullet with the setup skill's path. `skills/judge-loop/` stays the worker's run skill. Rerun `./install.sh` to link the two folders.
- Planner research is sized to the ask and runs in rounds: one researcher per part the material splits into (one for a lookup, 2–4 for a comparison, more for an open investigation; Claude Code's 20 at once is the only ceiling, and the "at most three" rule, copied from the worker's guard, is gone), repo and online parts side by side, before round 1 whenever the first message names something to look up, and a further round for the gaps that would change a requirement or an option until a round settles nothing new. Each round gets one line of text saying what went out, and round 1 is asked once every option rests on a finding.
- Planner and researcher limits nothing enforces are defaults with a reason and a way out: the plan's 900 words and a requirement's 40, the 5 leading items of a ticked menu, the researcher's call budgets (now the same ranges in both files), its `--max-time 10`, `timeout 30` and 60-word findings. "at most" stays only for AskUserQuestion's 4. A researcher that stops on its budget names what a further round would look at.
- Planner questions: a choice of approach, threshold or value that research can rank is the planner's, stated in the plan as a default with its finding; a typed answer gets a confirm question only when its readings lead to materially different work; the refocus question is skipped when the first message names one purpose and the direction did not change, and never follows a typed purpose answer; a question explains any internal term beside it.
- Judged loop takes the user's own judgements, gathered by the planner. The `## Judged loop` section takes any number of `Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines; `judge-loop.py check` copies each path that is no reference into `plans/loop/anchors/` as `wrong-person-<n>` or `ref-person-<n>` (a missing path: `check: missing: <path>`, exit 2), every judge's first turn lists the items with the user's words (an anchor's own item is left out when it is the set judged), the lines are hashed into `checked.json` so a changed line stops `cand` and `round` until `check` and `baseline` run again, and `status` ends `; person anchors: <r> rejected, <a> accepted`. `agents/planner.md`: a judge-mode plan is a pilot first (one first attempt into `plans/pilot/` by default, no loop) unless the user's answers already name a rejected or accepted path or say to skip it, the replan carries the user's words on the pilot into the section, and each reference of any kind is labelled "This is it", "Not this" (then one question on what is wrong, whose answer becomes the line's words) or "Unsure". The planner's rules, the skill's lines and the judges' `=== PERSON` text were then made leaner: a reason stays only where a reader without it would act differently (`docs/agent-style.md` rule 4).
- `docs/agent-style.md` rule 4 is now "Give the reason where it is new": a clause saying why stays when a reader without it would act differently, and one the reader could rebuild from the rule, the tool's own limits or the repo goes; rule 26 asks for a reason on a fixed value in a script, or in a prompt where rule 4 calls for one.
- `judge-loop.py check` no longer refuses a plan with references but no `ref-*` anchor: it judges the wrong anchors and its clean line says `(no reference anchor)`, for a reference that is not the same kind of thing as the result.
- Tests: `test/quick/usage-guard-launches.bats` asks the guard inside a process namespace of its own on Linux, so headless runs live on the machine no longer fail it (two real judges gave `3 parallel headless claude runs`); `judge-loop-number.bats` and `judge-loop-pass.bats` moved to `test/machine/`, because a change touching `skills/judge-loop/` and one more feature took 10 to 12 s against the 10 s limit.
- `judge-loop.py page` builds every picture (pieces and references) into `page.html` as a data: URI, so the page copied alone to another folder or a phone still shows them.
- New hidden skill `judge-loop`: a build-judge-keep-best loop the worker runs when `plans/PLAN.md` has a `## Judged loop` section. `skills/judge-loop/scripts/judge-loop.py` (`check`, `baseline`, `cand`, `round`, `history`, `status`, `page`) prints one line per subcommand and keeps its files in the project's `plans/loop/`. Judge mode scores a candidate by the major faults that 3 fresh headless judges claim and a second session confirms; number mode by the number a command prints. A round keeps its lowest-scoring candidate only when it beats the kept best and the guard exits 0; a 0 passes only after a second judging of it and of the anchors. The planner writes the section only after the user set a time limit in a menu that gives the cost per round. Rerun `./install.sh` to link the new skill.
- `agents/worker.md`: the start step is a `Start:` list of three one-sentence steps after the opening paragraph (read `AGENTS.md` and `CLAUDE.md`; begin with the Next line of a `## Stopped at usage limit` section; `git init` and `.gitignore` before the first build), 52 words where the three sentences were 88. `docs/agent-style.md` gains rule 20, "Only write what the model can't know", with its Anthropic quote.
- run-agent `--handoff` sets up nothing and commits tracked changes only. Before, a handoff in a folder with no repo ran `git init` and `git add -A`, so the first commit took build output (slay-the-spire-advisor a5df38d: 708 files, 260 under `bin/`, `obj/`, `dist/`). Now it never runs `git init` and never writes `.git/info/exclude`: with no repo (or a git root of `~/files` or `~`) it writes the note and prints `Commit: no git (the worker makes the repo at its start)`. In a repo it commits only changes to files git already tracks, outside `plans/`; new files stay uncommitted and are named after ` — left uncommitted: ` on the `Commit:` line (first 10, then `and <n> more`) and on the note's new `Left uncommitted (new files):` line. The commit title is cut to 72 characters (71 and `…`) and the whole In-progress line opens the body. `agents/worker.md` gains the start step: `git init` when the project has no repo, and a `.gitignore` that covers the stack's build output and installed packages before the first build.
- run-agent picks one start folder on every path (the MCP `run` tool now and with `at`, `run-agent.sh`, `/run-agent` and its confirm step, `--handoff`, a waiting job's relaunch, a new window; `scripts/startdir.py`): the nearest folder at or above the caller's that holds `plans/` (from inside `plans/`, its parent), never `~/files` or above; else the git root, unless that is `~/files` or `~`; else the caller's folder. A `dir`/`--cwd`/`in <dir>` named in the call is used as named. Before, a call from `<project>/plans` started the agent in `plans/` (a `cd plans` carried into the next worker and planner), and a handoff from a project with no repo of its own inside a stray `~/files` repo named the next agent `worker: files (opus)` and wrote its note and WIP commit in `~/files` (job #87). Now the session is named after the start folder, a job stores it at booking, the trust key never falls on `~/files` or `~`, and a handoff writes its note and commit in the start folder, running `git init` there first when it is in no repo or its git root is `~/files` or `~` (`Commit: … (new repo: git init in <project>)`). When the start folder is not the caller's, the confirm, `running:` and `scheduled #N:` lines end `started in <project> (you were in <project>/plans)`.
- run-agent starts a model and effort on every path as real `--model`/`--effort` flags. A worker asked for `claude-opus-5-5 max` at a time was booked on sonnet (at max effort): the parser did not know full model ids, so `claude-opus-5-5` went to the confirm step as an unsure word, which counted as a time word because it holds digits, and the `time:` answer removed it; the MCP `run` tool with `at` also passed model and effort as loose words. Now any `claude-[a-z0-9.-]+` id passes unchanged, `xhigh` and `max` are efforts, a `time:` answer removes only the time's own words (never a model or effort word, never an unknown word with digits such as `v2`), `run` with `at` passes `-- --model X --effort Y` as it already did without `at`, and the job stores and replays them. `run` reads a bare clock in `at` (`10:08pm`, `10:08 PM ET`) as that clock; it was an unsure word that opened the confirm step in the caller's pane, so a worker re-booking a run on opus max was replaced before it could cancel the old job. A model or effort outside the lists is dropped: the run starts on the agent's default and its line ends `ignored: effort "extreme" (started on medium)`.
- run-agent trusts the folder it starts in: before every start (now, scheduled, a new window, the confirm session) `scripts/trust.py` sets `hasTrustDialogAccepted` in `~/.claude.json` for the folder's git root (the folder itself outside a repo), so a new session never waits at the "Quick safety check" dialog. It writes a temp file beside `~/.claude.json` and renames it (at the link's target when the file is a link, so the link stays), keeping every other key, reads the entry back and writes once more if it is missing; an entry already `true` leaves the file untouched. When it cannot (no file, invalid JSON, still missing after two writes) stderr reads `trust not saved: <folder>` and the start goes on.
- run-agent MCP: the `schedule` tool is now `run`, with the same parameters. Without `at` it starts the agent now in the calling tmux pane, exactly as `run-agent.sh <agent> "<prompt>"`, and returns its `running: …` line (outside tmux `not started: not in tmux`); with `at` it schedules as before. `next` lost its `run` parameter and its detached relaunch.
- Next step in two lines: `run-agent.sh --next` and the `next` tool print the sentence and the `/run-agent <agent> "<prompt>"` line; the `Without run-agent:` line is gone. A `"` inside the prompt is printed as `'`, because an inner `"` ended the quoted prompt and the rest crashed the time parser, so the planner never started (12-09). The worker, planner and evaluator start the next agent with `mcp__run-agent__run` when the user asked or said to keep going, and otherwise print the two lines and stop; director, orchestrator and the worker's own relaunch call `run` too.

- Planted fault `phone-pictures/short-page-blank-tail` applies again. It edited `phone-bidi.py`, but a short page's height has been measured by `phone-cuts.js` for both capture tools since that file came in, so `bin/release/faults phone-pictures --release` printed `error ...: the patch does not apply`. The fault now takes `scrollHeight` (never under the screen's height) in `phone-cuts.js`, and `test/machine/phone-cuts.bats` catches it on Linux as well as on a Mac.
- Unattended workflow directions: each phase opens with `autopilot.sh directions`, one headless `direction-setter` session that writes `directions/p<phase>/b<k>.md` (`Name:`, `Direction:`, 150 words at most) for every builder. Two equal `Name:` or `Direction:` lines get one more session; a second failure ends the run `stopped: directions`. A builder's prompt holds its direction (after a restart inside a phase, the direction of the version it goes on from). Directions replace approaches: the director no longer asks for them and `start` needs no `approaches/`. A run started before this still reports.
- Unattended workflow directions differ in substance: `Direction:` lines equal once the builders' names and numbers are taken out, or two directions sharing half their words (small words aside), are refused like equal ones (fault patch `directions-name-only`).
- Unattended workflow report, in sentences (`docs/report-style.md`): every screen opens with `Answer:` and one sentence from the run's data, every line is a full sentence, a builder is "the <Name> builder" and `b<k>`, `k<k>`, `c<n>` stand only in `<!-- src: -->` comments. New screen per phase, "Directions tried": each builder's direction, the kept version with the judge's reason, and for each other builder what only its checker raised and which files only its first version had; a version whose files all share names with another's is told apart by its count of code files or lines ("kept all its code in one file"). The report may be 16 screens.
- Evaluator: each criterion question opens with one plain sentence on what was run and seen. `EVAL.md` is written as screens in the report's style: each heading opens with `**Answer:**` and one sentence, every line under it is a full sentence, requirement numbers and evidence go in comments, and the `Verdict:` line and headings stay. `md2screens.py --check plans/EVAL.md` refuses a file that is not (`not screens: <why>`); on the phone path `phone-shot.sh <out> screens plans/EVAL.md` draws one picture per screen, banner, title and Answer on each, and the evaluator shows them after writing the file.
- Director: a run copied from a folder (`from <run folder>`) is asked only its phases, approaches, caps and start; a doubt about a copied line goes into the last question instead of a question of its own (the proof run 1207-0a35 was asked two more).
- Unattended workflow, rebuilt around phases. The director splits the work into phases (3 by default; `## Phase <n>` sections in `DIRECTIVE.md`, a `phase` on every criterion), asks for one approach line per builder (`approaches/b<k>.md`) and two caps (`start --session-usd`, default $6 for each headless session, passed as `--max-budget-usd`; `start --rounds`, default 3 rounds a phase). A builder session builds one phase; when every builder of a round is done the checks of the phases so far run on each build, and every builder starts the next phase as a new session on the kept build. `stop-others` is gone: no build is stopped because another passed.
- Unattended workflow checkers: the checker runs on `fable` at medium effort. A `note:` is a finding, and a build with an open finding is not clean. A round without a clean build goes again from the round's best build (most checks passed, then fewest open findings, then the lowest number), every builder getting what is open; a builder fixes a finding or answers it in `ANSWERS.md`, and the next checker marks it `fixed:`, `left:` or `open:`. A checker's own tests go to `checker-tests/p<phase>/`, are named in no builder prompt and run on every later build; files in the run's `protected/` folder are copied over the clean checkout before the checks. At the round cap the run ends `capped` and the report says `Stopped: round cap, phase <p>`.
- Unattended workflow merge: after the last phase the kept build is branch `auto/<run-id>/kept` and the gallery is captured from it. Nothing reaches main until the user says yes to the evaluator, which then runs `autopilot.sh merge`; checks that fail on main undo the merge.
- Unattended workflow report: the run screen adds `Phase <p>: rounds <n>, best b<k>, set aside ...`, `Findings: found, fixed, left, open`, `Judge: <n> runs`, `Merge:`, `Not exercised:` and `Left out:` (what the dollars do not hold). `report --against <run folder>` puts `(was ...)` beside the dollars, the tokens and the four times, computed from that run's files by the same code; a session that ended without a result line is priced from its tokens. `claude --agent director "from <run folder>"` (`init --from`) reuses that run's directive, criteria and gallery and asks only phases, approaches, caps and the start.

- Unattended workflow report: shown, `REPORT.md` is the screen pictures and nothing else, so each title and line is read once. A screen's title and `Label: value` lines stay in the file as text, in a comment over its picture. `phone-shot.sh <out> md` hides comments, shows a picture that stands alone as wide as the page, and starts a new part at each block under a `<!-- part -->` line: every phone picture of a report begins with a screen's banner.
- Unattended workflow report: every screen line is `Label: value`, all filled in. Screen 1 ("The app") quotes the user's idea (`Asked:`, the first quoted bullet under `## The user's words` in `DIRECTIVE.md`) above `Start:`, `On main:` and `Checks:`; each output screen has `Input:` above the real output, which ends after the last whole line or table row that fits, then `More: gallery item <n>`; "What was checked" lists `Fail:` then `Pass:` by each check's `short`; "Open notes" lists the kept build's finding and note titles, then `Untitled notes:` and `Not-done lines:`. A screen picture is 780 px wide and as tall as its lines (1688 at most). `REPORT.md` is a heading, the lines and the screen picture per screen. `report` stops when a criterion has no `short`, the kept build recorded no start command or the directive quotes no idea; `validate` refuses a directive without a quoted idea.
- Checker: `finding:` and `note:` lines open with a title of 8 words at most, then ` | ` and the detail.
- `phone-shot.sh`: a picture is as tall as its content and a long page's parts end between text lines, table rows and pictures (measured in the page by `phone-cuts.js`, written beside the pictures as `<out>.cuts.json`).
- Unattended workflow report: no written sentences. Each screen and `REPORT.md` hold only titles, the real outputs, pass or fail per check, the start command and the run's numbers; the "Does not work yet" screen is gone (failed checks lead "What was checked", open notes are a count on the first screen). An older run's checks read "Check 1", "Check 2".
- `phone-shot.sh <out> md <file.md>` shows the pictures the file links by relative path: the page it builds in a scratch folder now carries the file's folder as its base address.
- Unattended workflow: the report is at most 10 phone screens about the app, in plain words with no build, checker or criterion ids: what was built and how to start it, one screen per gallery item, what was checked (each criterion's short line), what does not work yet, and the run's dollars, tokens and asking, waiting and working time beside a baseline run. After the merge `gallery` captures 1 to 4 real outputs into `gallery/index.html` and the evaluator starts in the pane with `auto <run-id>`. The director starts the run without asking again (a refused start prints the allow rule), the first build to pass ends the others, a round with no pass restarts every builder from the best build, and a check that starts a model passes on 2 of 3 tries. `docs/agent-style.md` gained rules 14 to 19; no agent's model or effort changed.
- WSL window tools open while a game runs: `win-app.sh`, `win.sh show/start/next/front/place` and `term-open.sh` no longer exit 3 with `a full-screen game is running` when Deadlock is open. `GAME_GUARD=refuse` brings the refusal back; `game-guard.sh` without arguments still says whether a game runs.
- Tests: a change under `local-tools/` took 21 s with Deadlock open (limit 10 s). `test/quick/wsl-tools.bats` is now five files sharing `test/helpers/wsl-tools.bash`, and the macOS evaluator tests and the whole-run test moved to `test/machine/` (`evaluator-macos*-quick.bats`, `evaluator-run-quick.bats`); the same change now takes about 9 s.
- Tests: plain `test/run` is now a change run under 10 s even with every core busy: it holds the core quick files (`# core`) and the quick files of the features the change touched (path prefixes in `test/features.txt`), prints `left out: <n> heavy tests of <feature>: test/run --only <feature>`, and fails with `FAILED time: run took <n> s (limit 10 s)` (`TEST_MAX_RUN_S`). 66 tests that failed for exactly the faults of a faster test were deleted, tmux and install tests share one start per file, and `bin/release/faults` writes `test/results/fault-catches.txt` and lists faults only macOS can catch as `mac-only`. Numbers: `docs/test-speed.md`.
- Tests: plain `test/run` went from about 340 s to 80 s here. It runs as many files at once as the machine has cores, fails a quick test over 5 s or a quick file over 60 s (`TEST_MAX_TEST_S`, `TEST_MAX_FILE_S`), and 172 slow tests moved unchanged to `test/machine/`. `test/run all`, `machine`, `docker`, `bin/release/faults` and `bin/release/repeat` now print `release-only: add --release` and exit 2 unless given `--release` or run in CI; `faults` runs only the tests tagged with each fault's feature. What went wrong and the seconds per file: `docs/test-speed.md`.
- New unattended workflow, separate from planner, worker and evaluator: `claude --agent director` asks through menus until every success criterion is a command or a screen capture, then an orchestrator runs 3 builders (1 to 5) in parallel git worktrees, a fresh checker tests each build from a clean checkout, a judge keeps one of the passing builds, and it is merged into main; checks that fail on main undo the merge and start another round. A stalled or crashed builder is restarted, the run waits out a usage limit, and the result is shown as numbered 780x1688 pictures. Run files are in `plans/auto/<run-id>/`; the script is `skills/autopilot/scripts/autopilot.sh`. Rerun `./install.sh` to link the new skill.
- Unattended workflow report: the run time is the wall-clock length from `start` to the merge, written as "14 min" under an hour and "2 h 5 min" above; it no longer reads "0.0 hours". The last screen is titled "Rounds and time".
- v1.3.1 installs recorded version 1.3.0 in `~/.claude/claude-config.json`: `pyproject.toml` still read 1.3.0. It now reads 1.3.1; rerun `./install.sh` to record it.

## v1.3.1 — 2026-11-29

### One test command and written records 🧪

- `install.sh --check` is faster, most of all on Windows (about 7 s of its 15 s there): `bin/find-personal-paths.sh` searches the clone's files with one `grep` instead of one per file.
- On Windows `test/run` no longer starts bats for a test file marked `# not on Windows: <why>`: it writes the same skip lines itself, and CI there waited about 2 s per skipped test. The runner's own tests are three files instead of one 12-minute file, and on macOS the tests share one python bytecode cache per file instead of compiling python's modules again in every throwaway home (a third of the quick tier's CPU).
- `test/run` starts the largest test files first and runs pytest beside the bats files, and CI runs six files at a time on Windows. The 300 shuffled runs of the quick tier per system are in `TESTING.md`, a row each: Ubuntu agreed 300 of 300, macOS 299 of 300. The one failure was a test that raced a 4-second timer; it and two like it now close the pane first and then fire the run.
- `test/run` writes `test/results/times.txt`, the seconds each test file took, slowest first. `TESTING.md` gives the suite's tests per 1,000 lines of code beside six bats projects, and `test/review.md` has the table.
- Tests with one setup that differed only in input are now one looped test each, in every test file: 666 tests became 578, all 78 planted faults are caught on a Mac (restore-sessions `apply.sh` now runs under bash 3.2), and `test/review.md` is one table per feature.
- `test/run` is the one test command, here and in CI: quick, machine and docker tiers on bats, ending `PASS <n> tests` or `FAIL <failed> of <n>`. The old `test/*.sh` scripts are gone.
- `test/features.txt` lists every feature; a test belongs to one by its tag, and a run fails when a feature has no test. A failing run names each failed test: `FAILED <feature>: <test name>`.
- `test/review.md` gives every test a verdict and a reason, one table per feature; 10 duplicate tests were deleted and 59 merged into 18 (805 tests to 757).
- The suite is pared down by rule: tests with one setup that differed only in input and expected answer are one test looping over a case list. 92 `/run-agent` parse tests became 15 holding the same 107 cases, and a failing case is named: `FAILED <feature>: <test name> [<case>]`. A feature with no test prints `FAILED features: <id> has no test`. Two tests deleted earlier with no covering test are back.
- A scheduled run whose claude exits with an error in its first two seconds is logged `failed: claude did not start`. Before, the runner could see the process just before it died and log `fired`.
- `TESTING.md` is the one page: run, read a failure, add a test, what a pass means. Planted faults, repeated runs and the trust report are `bin/release/faults`, `bin/release/repeat <n>` and `bin/release/trust-report`.
- `ARCHITECTURE.md` and `.claude/CLAUDE.md` are new. `test/run` fails when they name a missing path or outgrow their caps.
- Windows without WSL: `install.sh` now installs the status line from Git Bash (it needs `jq`); only tmux and the terminal setup are skipped. The report tools, the helper server and the weekly roundup read and write UTF-8 and print forward-slash paths there, and `.gitattributes` keeps every text file LF.
- `TESTING.md` opens with its three tables; run, read a failure, add a test and what a pass means follow, each a command block and one sentence. The repeated-runs cell reads `<system> agreed <k> of <n>` per system, with the failing tests named when a run failed.
- `TESTING.md` now says why each piece of the test setup is kept, names the 12 old bugs with the test that fails when each fix is taken out (`bin/release/redgreen.sh`), and gives each feature its counts on main, after the port and now.
- The usage-guard suite no longer fails now and then at "status line shows FE after the count": a background refresh could overwrite the value the test had just written. `bin/release/repeat 300` runs weekly on Ubuntu and macOS.
- Status line on Windows Git Bash: the unlock time and the day's launch count now follow US Eastern. Before, they silently followed UTC there.
- The README carries the last full run's result, written by `bin/release/trust-report all`.

### Evaluator on a Mac 🍎

- The evaluator now runs on a Mac as it does on a Windows PC. Its tools are split by OS: `local-tools/common/` installs everywhere, `local-tools/wsl/` on WSL and `local-tools/macos/` on a Mac. `wsl/local-tools/` is gone; `./install.sh` relinks.
- On a Mac each item opens at its question as a page in a separate Firefox: a file as its file page, a web page as itself, a terminal item as a snapshot page of its tmux session with colours kept. The line reads `shown: <id> <title> mode=firefox`.
- That Firefox runs on a fresh profile, so there is no welcome page and none of your tabs. It is closed when the next item is shown and at the end of the run. Your own Firefox is never signalled, and your terminal is never moved, resized or split.
- If Firefox is missing or does not stay up, the show prints `firefox failed: <reason>` and opens the page in your default browser (`mode=browser`), where it is yours to close.
- The tools need bash 3.2, `tmux`, `python3` and Firefox, and no Accessibility, Screen Recording or Automation permission.
- No picture is taken on a Mac: `evshow.sh path shown` prints `no picture (macOS)`.
- `agents/evaluator.md` has one Desktop helpers section for both computers. It says "window id" and quotes each helper's line as printed.
- `claude --agent evaluator "phone"` on a Mac sends the same pictures as on the PC: 780 px wide, a long page cut into 780x1688 parts. `phone-shot.sh` draws them with headless Firefox; Chrome and Playwright are not used there. When no picture comes the evaluator retries once, then sends the error line and goes on; it never makes one another way.

### Install 🧰

- On Windows without symlinks, rerunning `./install.sh` after an update now replaces the copies it made and you did not edit. Before, it kept the old copies as yours. Copies made by an earlier version are still kept: delete them once to get the new ones.
- `./install.sh --check` prints a PASS or FAIL line per evaluator tool, a FAIL for a tool of the other OS, and on a Mac a Firefox line (`WARN Firefox not installed: items open in the default browser, no phone pictures` when it is missing).
- New tests cover the evaluator tools against a stand-in Firefox, `tmux` and `open` (no window opened), real phone pictures from headless Firefox on a Mac, the author's own text, and installs on WSL and a Mac.

### The author's own text is out of what you install 🧹

- `CLAUDE.md` no longer tells Claude to commit and push to the config repo.
- write-readme takes the repo owner from `gh api user -q .login`, and asks you when that fails.
- The weekly-roundup's weeks live in `~/.claude/weekly-roundup/archive_weeks.json`, not in the repo.
- UPDATING.md says which four `autoMode.environment` entries to delete from a merged `settings.json`.

## v1.3.0 — 2026-11-25

1.3 improves the planner, worker and evaluator loop by adding three core features to it: run-agent, phone modes and the usage guard. Everything since v1.2.1 (2026-10-26) is here.

### Highlights ✨

- run-agent is now a main part of the workflow. The planner, worker and evaluator each end with the `/run-agent` line that starts the next agent in the same tmux pane, now or at a set time. Before, the next command was yours to type. 1.2 had an early form.
- Phone modes let you run the loop from your phone. `claude --agent evaluator "phone"` sends each item as a picture in the chat, the assistant sends a picture of the pane after each action, and reports come as phone-width cards. Before, a check needed you at the desktop.
- The usage guard reduces token waste. It's a hook that stops a worker before it starts more than 2 headless `claude` runs at once, 3 subagents at once or 30 launches a day in a project. Before, only the worker's prompt asked it to hold back.
- Planner, worker and evaluator fixes. The planner sends facts it can't know to up to three researcher subagents. The worker tries two other routes when a command is denied and never ends on a question. The evaluator opens every item hidden until its question comes up.
- Stability. Updating an install that has your own edits is now tested, and a Docker rehearsal types README's update sentence into Claude on an install of v1.2.1. The install workflow runs on every push. It still needs work, and Known issues says where.

### Agents 🤖

- The planner, worker and evaluator end with their next step in three lines: when to run it, the `/run-agent` line and the plain `claude --agent` line.
- There is one planner again. planner-fix10's prompt is now `planner.md`, and the two variants are deleted.
- The new assistant agent runs your tmux sessions from one chat and starts only in a project that links it.

### run-agent 🔁

- The run-agent MCP server has five tools (`next`, `schedule`, `handoff`, `jobs`, `cancel`) that auto mode allows by rule. The Bash form stays as the fallback.
- A typed `/run-agent` costs no tokens, because a hook runs it in place of a model turn.
- Scheduled runs survive a reboot or a WSL restart, and scheduling now works on macOS too.

### Install 🧰

- `install.sh` registers the run-agent MCP server, links `run-agent` and `guard` into `~/.local/bin`, and installs the usage-guard and `/run-agent` hooks with the settings merge.
- `install.sh` never makes a `.pre-link` copy. Your own agent, skill or command with one of this repo's names stays, and the run prints `kept yours: <path>`.
- New `bin/resolve-kept-edits.py` keeps your lines and adds the release's when an update stops on a conflict. UPDATING.md steps 6 and 7 run it.
- `UPDATING.md` has three new sections: "Coming from an install before v1.3", "Moving the clone" and "What no test covers".
- The run-agent and assistant MCP servers need `uv`, and Claude installs it during the update from 1.2.1.

### Settings ⚙️

- `settings.json` gains the usage-guard hooks, six narrow run-agent Bash rules and an allow rule for `mcp__run-agent__*`.
- The defer-artifact mod keeps the Artifact tool's schema out of every session until you ask for an artifact.

### Known issues

- usage-guard needs Claude Code 2.1.296 or newer and defer-artifact needs 2.1.293, so run `claude update` first.
- A session's first second or two can start before the run-agent MCP server connects.
- The Windows Sandbox test needs nested virtualization, which some PCs don't have.
- Stability still needs work. UPDATING.md's "What no test covers" names four things checked only by hand.

### Agent versions 📄

- planner.md at 751a899 (2026-11-17)
- worker.md at a839db2 (2026-11-18)
- evaluator.md at a839db2 (2026-11-18)
- helper.md at 723ebb1 (2026-11-09)
- report-writer.md at 8c5b81a (2026-11-09)
- report-checker.md at 81cd4b6 (2026-11-06)
- researcher.md at 238bb09 (2026-11-18)
- assistant.md at e472f6a (2026-11-18)

Every other change is on the wiki's [Release 1.3 Details](https://github.com/Gidntsquia/claude-config/wiki/Release-1.3-Details) page.

## v1.3.0-beta.5 — 2026-11-21

Pre-release that fixed updating a September install on a Mac and tested `install.sh` against four kinds of Mac. Its changes are under v1.3.0 above.

## v1.3.0-beta.4 — 2026-11-18

Pre-release with the first full set of 1.3 notes. Its changes are under v1.3.0 above.

## v1.3.0-beta.3 — 2026-11-18

Pre-release. Its install workflow passed on Ubuntu and Windows and failed on macOS (the `setsid` entry in the Full log on the wiki's Release 1.3 Details page). Its changes are under v1.3.0 above.

## v1.3.0-beta.2 — 2026-11-18

Pre-release. Its install workflow passed on Ubuntu and failed on Windows (the `UnicodeDecodeError` entry in the Full log on the wiki's Release 1.3 Details page), and macOS got no runner. Its changes are under v1.3.0 above.

## v1.3.0-beta.1 — 2026-11-18

Pre-release. Its install workflow failed on Ubuntu and Windows (the `UnicodeDecodeError` and `--check` entries in the Full log on the wiki's Release 1.3 Details page). Its changes are under v1.3.0 above.

## v1.2.1 — 2026-10-26

Installing this setup is now one sentence to Claude, and the install adds to what you already have instead of replacing it. Everything since v1.2.0 (2026-10-25) is here.

### Highlights ✨

- Paste `Install https://github.com/Gidntsquia/claude-config following its INSTALL.md` into Claude Code. Claude clones the repo to `~/.claude-config`, asks four questions (projects folder, terminal setup, status line, settings), runs the install, checks it and gives a five-step tour that ends with your first project.
- iTerm2 no longer crashes on a Mac that isn't mine. Older installs pointed iTerm2's whole preferences at this repo, with profiles for folders only my Mac has. The install now adds one "Claude tmux" profile and undoes the old setting.
- Your files win by default. `settings.json` is merged (your values stay, lists like `permissions.deny` are combined, the original is kept as `settings.json.pre-link`), your CLAUDE.md is left alone, and an agent or skill with the same name as one of mine stops the install so you choose: keep yours, use mine, or skip.
- Every push runs the install on Ubuntu, macOS and Windows in GitHub Actions, in an empty `~/.claude` and in one that already has its own settings, CLAUDE.md and planner agent. `test/docker-install.sh` runs the same two cases on a fresh Ubuntu, and `test/windows-sandbox/` on a clean Windows with WSL.

### Install 🧰

- `install.sh` takes `--projects`, `--terminal`, `--default-profile`, `--statusline squid|plane|keep`, `--settings merge|keep|replace` and `--agent-clash keep|replace|skip` (or per name, `planner=keep`). `--theme` still works.
- Choices are saved in `~/.claude/claude-config.json`. Running `./install.sh` with no flags reapplies them and prints "reusing saved choices".
- `./install.sh --check` prints one PASS, FAIL or SKIP line per installed item, including `claude doctor`, the status line preview, tmux, the Windows Terminal or iTerm2 profile and the volume task, and exits 1 on any FAIL.
- Terminal setup is a choice now. Without `--terminal` the install leaves tmux, starship, `.tmux.conf` and terminal profiles alone. With `--default-profile` it also makes the tmux profile the one new windows open with, and prints how to undo it.
- Native Windows without WSL installs the agents, skills, settings and CLAUDE.md from Git Bash and says what it skipped (status line, tmux, terminal setup).
- tmux-quad moved to `bin/` and opens its panes in your projects folder, falling back to your home folder.
- No file in the repo names my home folder anymore. Windows paths come from `%USERPROFILE%` and `%LOCALAPPDATA%`, and `wsl/local-tools/win-app.sh` finds Firefox, VS Code and Windows Terminal.

### Agents 🤖

- report-writer finds Playwright through `$PLAYWRIGHT_DIR`, the project's `node_modules`, your projects folder or the global npm folder, and says what to install when none has it.
- evaluator opens Firefox and VS Code through `win-app.sh`, and helper starts your first project in your projects folder, instead of using paths from my PC.

### Settings ⚙️

- The default model in `settings.json` is Sonnet. With the merge, your own `model` stays.
- `UPDATING.md` finds the clone through `~/.claude/claude-config.json`, so it works when `settings.json` is merged rather than linked.

### Known issues

- The Windows Sandbox test needs nested virtualization for WSL inside the Sandbox, which some PCs don't have.

### Agent versions 📄

- planner.md at 19ecb18 (2026-10-23)
- worker.md at 8206204 (2026-10-24)
- evaluator.md at 36b2e06 (2026-10-26)
- helper.md at 36b2e06 (2026-10-26)
- report-writer.md at 36b2e06 (2026-10-26)
- report-checker.md at 06a0875 (2026-10-25)

## v1.2.0 — 2026-10-25

A week of new skills and two new agents for writing reports, and every session now uses the one-hour prompt cache. Everything since v1.1.0 (2026-10-15) is here.

### Highlights ✨

- `/write-report` is a new skill for anything that compares or measures two options. It offers the report-writer agent, which turns a folder of study data into a short report that leads with the verdict and traces every figure back to a file, and has the report-checker agent read it a second time.
- `/run-agent` can schedule a run with `at 9pm`, `in 2h` or `after window`, and it understands loose phone typing such as `model=fable` or `fabel`. When the worker hits the usage limit it saves its work with a short note and schedules its own relaunch for when the window resets.
- `/restore-sessions` was rebuilt. It reopens one session per project with the model each one had, shows every tmux window in its own terminal, looks back 60 minutes from the stop and skips sessions you closed with `/exit`.

### Skills 🧰

- write-report is loaded by the planner when a plan compares or benchmarks something.
- run-agent: `until 7am` caps how long a scheduled run waits. If the pane is gone by then, the run starts in a new tmux window. `/run-agent jobs` lists the waiting runs and `cancel` drops one. `dry` shows the command and the start time without running anything. The script reads the arguments itself (`--parse`), fixes near-miss typos and shows the fix, and asks only about words it can't place. `--need-tmux` stops early outside tmux, and `--handoff` does the worker's usage-limit steps in one call.
- restore-sessions opens restored windows with the Ubuntu Windows Terminal profile, and they no longer stay always on top. It leaves out empty sessions, and `keep <id>` brings one back.
- weekly-roundup prices Sonnet 5.5 cache reads at 0.05x input and adds the Oct 11-18 week to the archive with its own project colors.

### Agents 🤖

- report-writer (model Fable) writes the report page and phone cards with the verdict, the deciding number, one chart and a list of what could be wrong. When the data can't decide, it writes `plans/DATA_REQUEST.md` with what to measure, and the worker collects it and reruns.
- report-checker (model Opus) answers the question cold from the data, then checks every claim and figure in the report and writes findings. The writer fixes what was flagged over up to two loops, and anything still open is listed in the report..
- worker writes a three-line note and a WIP commit at the usage limit. `docs/agent-style.md` lists the house rules for agent files, each with the Anthropic guidance it comes from.
- evaluator has a phone path. `claude --agent evaluator "phone"` shows each item as a phone-sized picture and opens no windows. The window-control rules moved into the agent file, and the file is shorter with every rule kept.
- helper knows the git-init fix for the MCP approval dialog that keeps coming back, and says the cache stays warm for about an hour.
- planner has the Skill tool and calls for a report-writer report when a plan compares or measures something.

### Settings ⚙️

- Default model is Opus.
- Main sessions and subagents use the one-hour prompt cache, including report-writer and report-checker. `promptCacheTtl` and `subagentPromptCacheTtl` are both `1h`, and `ENABLE_PROMPT_CACHING_1H` is set as a backup.
- `autoContinueAtUsageLimit` is off, so the worker's scheduled relaunch is the only thing that restarts work when the usage window resets.
- Deny rules hide the planner, worker, evaluator and helper from the Agent tool, since they run as main sessions.
- The `run-agent.sh` Bash call is allowed, so auto mode doesn't block the worker's handoff.
- The status line has a plane theme. Set `CLAUDE_STATUSLINE_THEME=plane` or run `./install.sh --theme plane`, and `bash statusline.sh --preview plane` lists every easter egg.
- `UPDATING.md` has the steps for an AI to update your clone to the latest release.

### Known issues

- None known.

### Agent versions 📄

- planner.md at 19ecb18 (2026-10-23)
- worker.md at 8206204 (2026-10-24)
- evaluator.md at 7a8394b (2026-10-23)
- helper.md at 06a0875 (2026-10-25)
- report-writer.md at 06a0875 (2026-10-25)
- report-checker.md at 06a0875 (2026-10-25)

## v1.1.0 — 2026-10-15

Full release of all four agents, plus new skills and a leaner Claude Code setup. Everything since v1.0.0 (2026-10-09) is here, including the Windows fixes from @dotcomstar.

### Highlights ✨

- **Helper agent added.** `claude --agent helper` guides beginners through the planner, worker and evaluator workflow.
- **`/run-agent` added.** Swap your current tmux session for any agent without leaving the pane.
- **Overall improvements to Worker / Evaluator / Planner.** Workers finish the plan, evaluators show results faster, and the planner now suggests the exact `claude --agent <name> "."` command to start the next session.

### Helper 🧭

- New agent for people starting out. Asks where you are in the workflow, then helps one step at a time in plain English.
- Answers only from the agent files, the wiki and the Claude Code docs, which it reads through the new helper-wiki MCP server.
- Walks first-time users through the setup page one section at a time, with pictures, using `~/my-first-app` as the example folder.

### Worker 🔧

- Keeps building until everything in the plan that isn't blocked is done, including after you give feedback. Anything it's unsure about is left for the evaluator.
- Never ends on "not checked" or "did not view", re-checks earlier criteria, and no longer asks permission for plan work.

### Evaluator ⚡

- Opens every item before the first question and places it next to the terminal the moment you answer. It only moves windows it opened and puts your terminal back exactly as it was.
- Points the planner at `plans/EVAL.md` when a change is too big, and suggests `claude --agent <name> "."` so the next session starts immediately.

### Planner 📝

- Builds the plan from menu questions, where each option is a specific idea and one is the default.
- Suggests `claude --agent <name> "."` for the next step.

### Skills 🧰

- **run-agent:** `/run-agent <agent> ["prompt"]` swaps the tmux pane's session for the chosen agent. `in <dir>` starts it in another folder (created after you say Yes), force words (`force`, `-f`, `now`, `go`, `worker!`) skip the question, sessions are named `<agent>: <repo folder> (<model>)`, and the planner with no prompt starts with an empty input box.
- **restore-sessions:** reopens the Claude sessions a Windows Update restart or WSL stop killed, in a tmux layout you approve.
- **weekly-roundup:** usage-by-day chart, per-person color palettes, pooling usage across machines on one account, double-tap a pie slice to jump to its deep dive, Haiku 5.5 pricing, and Windows fixes by @dotcomstar (PR #2).

### Settings and context trimming ✂️

- Default model is Sonnet. The dangerous-mode permission prompt is skipped.
- Workflow tool denied, `skillOverrides` hide unused skills, and claude.ai MCP servers are off, to save context.
- The tag `pre-trim-2026-10-08` is the way back to the config before the trimming.

### Known issues

- None known: the weekly-roundup tests (18) and run-agent tests all pass at this tag. PR #2 reported `test_shared_project_keeps_other_machine` failing on its own; it passes after the merge.

### Agent versions 📄

- planner.md — 2edf13f (2026-10-08)
- worker.md — 618d56b (2026-10-10)
- evaluator.md — 4063712 (2026-10-11)
- helper.md — 1985699 (2026-10-11)

## v1.1.0-beta.1 — 2026-10-12

Pre-release of all agents at b19fa96.

- New helper agent that guides beginners through the planner, worker and evaluator workflow.
- The worker finishes plans more reliably.
- The evaluator shows results faster and places its windows next to the terminal.
- The planner asks menu questions to build the plan.

### Helper 🧭

- New agent, run with `claude --agent helper`. Asks where you are first, answers only from the agent files, the wiki and the Claude Code docs (via the helper-wiki MCP server), and walks first-timers through setup with pictures.

### Worker 🔧

- Keeps building until everything in the plan that isn't blocked is done, including after feedback. Doubts are left for the evaluator.

### Evaluator ⚡

- Opens every item before the first question and places it next to the terminal as soon as you answer. Only moves windows it opened and restores your terminal.

### Planner 📝

- Builds the plan from menu questions with a marked default; uses the preferred stack if none is named (React + TypeScript + Vite + Tailwind + shadcn/ui with Bun, or Python with uv, FastAPI and PostgreSQL).

Agent versions: planner 2edf13f (2026-10-08), worker 618d56b (2026-10-10), evaluator 4063712 (2026-10-11), helper 1985699 (2026-10-11).

## v1.0.0 — 2026-10-09

All current config files (settings, skills, statusline, install scripts, iTerm2, WSL), with these agent definitions:

- planner.md: original, from 52646fe (2026-09-19)
- worker.md: from ae9707d (2026-09-19), pinned to Sonnet at low effort
- evaluator.md: from e083934 (2026-09-27), Opus at medium effort; the version used from 2026-09-27 to 2026-10-07

The trial evaluator-new agent is left out.
