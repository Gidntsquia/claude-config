# Safety net for a large cleanup of this repo: what tests cover, what goes live, how to prove nothing changed, what nothing uses
Answers: how well the tests cover each program, whether an edit in the clone goes live at once, which files a worker cannot edit, how to prove a refactoring changed nothing without adding tests, in which order to clean the parts, which tracked files and branches nothing uses, which checks pin a file's path or wording.

Found 2026-12-19, 12:34 ET, at commit 2582952, by a researcher who read the tests; no test or repo script was run.

## An edit goes live at once

- `~/.claude` links whole folders and files from the clone: agents, every skills/<name>, hooks/usage-guard, statusline.sh, CLAUDE.md, and local-tools one file at a time. So a half-finished split is live in every open session. A `git worktree` at another path avoids it.
- Never run the worktree's `./install.sh` with the real HOME: it would point every link at the worktree. A new file in local-tools/ or a new skill folder needs `./install.sh` in the main clone after the merge, and `--check` fails until then. settings.json is a generated copy.
- plans/, wiki/, archive/ are gitignored, so a worktree has none of them; check-wiki-quotes and stamp-wiki need wiki/. The usage guard names a project by its git root's folder, so a worktree has its own daily count.
- statusline.sh is copied alone on Windows without symlink rights: splitting it into sourced files breaks it there.

## What tests cover

- One smoke call or less: assistant/mcp/server.py (3,797 lines, only the 7 tool names), assistant/hooks/guard.py, check.py, build.py, gather_data.py, daychart.py, run-agent's MCP server, helper-mcp/server.py, resolve-kept-edits.py, file-page.sh, macos/win.sh, md2html.py, md2screens.py, phone-cuts.js.
- One chained story: restore-sessions, test-speedup, judge-loop (number mode only), evshow.sh, phone-bidi.py.
- More: autopilot.py (2 stories), run-agent.sh, jobs.py, launch.py, runner.sh (8 tests), parse.py, install.sh (9 plus 6 on the Mac CI), statusline.sh (11), phone-shot.sh (3).
- None: winctl.ps1, catalog.py, make_r5.py, install-dirty.bash, install-lib.bash, rehearsal.sh, session-waits, speed-screens, restore-sessions/evals/e2e.sh.
- Ceiling 72, suite 72 (70 `@test` plus 2 pytest): no free slot. A worker may add a check inside an existing test, or delete one and add one; only the user raises the ceiling.

## What a worker cannot edit

hooks/usage-guard/ (2,869 of about 31,360 code lines, 9%), settings.json and agents/worker.md. Corrected 12:45 ET: the three test files test/quick/hooks-missing.bats, test/quick/statusline.bats and test/machine/usage-guard-cases.bats were refused on 2026-12-18 for text in a Bash command, not by path, and assistant/hooks/guard.py is editable. File by file: code-cleanup-locks-and-reminder.md.

## Proving nothing changed, without new tests

**A. The old suite from git.** Commit 4e8cb43 (2026-12-18 16:58 ET) has 774 bats tests and 21 pytest tests: report-writer 27, restore-sessions 25, autopilot 33, test-speedup 13, helper 12, judge-loop 10, assistant 9 and more. Copy its test/ and skills/weekly-roundup/tests/ over a scratch checkout, never into the repo, and run the .bats files with bats. Run them first on 2582952: shipped code changed after the cut, so some already fail; that list is the baseline and only new failures count. Skip the tests of the old runner; read wsl/real.bats and machine/real-usage.bats before running them (real Windows, the real API). Not tried.

**B. Old against new.** Two checkouts, the same command in a scratch HOME; compare stdout, stderr, exit code and files written, with paths, pids, SHAs, run ids and times replaced. For a comment-only Python commit `ast.dump` without docstrings is equal; for a split the set of function trees is equal except for the changes the commit names; for Bash compare `declare -f`.

| Program | What to compare |
|---|---|
| assistant/mcp/server.py | load on test/fixtures/mcp-stub: tool names, signatures, docstrings; the read-only tools on a private tmux |
| autopilot.py | the two stories in test/helpers/autopilot.bash: status lines, prompts, REPORT.md, branches |
| judge-loop.py | the number-mode story, then judge mode with test/fixtures/judge-loop/{claude,two-rounds}: results.tsv, state.json, page.html (each command counts toward the guard's 30 launches a day) |
| check.py, build.py | `--mode phone --prose` on agents/report-writer/cases/{focus,slips}, golden/r5/{A,B}, test/fixtures/report-writer/tiny, on copies with REPORT_LEDGER set; every PASS/FAIL line, report.html byte for byte (focus and slips are meant to FAIL; the source data of all but tiny lies outside this repo) |
| weekly-roundup | logs from tests/make_fixtures.py; `--pool-out`; daychart `--part css` and `html` |
| run-agent | RUN_AGENT_NOW, _TZ, _USAGE_FILE, _HOME freeze clock and API; a table of `--next`, `--step`, `--jobs` inputs and every time spelling |
| install.sh | CLAUDE_CONFIG_INSTALL_OS=linux, wsl, mac, windows, then `--check`; links and settings.json; always `--no-terminal`, because on WSL the terminal step changes the real Windows Terminal |
| statusline.sh | a matrix of JSON inputs and `--preview`, raw bytes and time |
| restore-sessions | evals/shutdown-2026-10-15 and mid-task-2026-10-15, each with expected.txt |
| measure.sh | test/fixtures/test-speedup/*-bin |
| local tools | md2html, md2screens, file-page over the repo's .md files; WSL and Mac tools with their stand-ins |
| catalog.py | `build` (the other two start headless Claude calls) |
| winctl.ps1 | a parse check; real proof opens windows on the user's screen |

## Order of the parts

1. Delete dead files no comparison needs. 2. statusline.sh, install.sh, bin/. 3. Report writer, then weekly-roundup. 4. autopilot.py, then judge-loop.py. 5. restore-sessions, test-speedup, planner-mcp, helper-mcp, local-tools, winctl.ps1 last of these. 6. run-agent scripts, keeping the module names others import. 7. run-agent's MCP server. 8. The assistant server, because it imports launch, parse, jobs, proc. 9. Test code last, so the safety net stays still; then the fixtures nothing uses. Each step: a branch in a worktree, compare, test/run, CI, merge. No module shared across skills.

## Tracked files nothing uses

- **At the start**: docs/test-speed.md, docs/test-speed/ (0.42 MB), bin/release/speed-screens ("Nothing below is a rule any more"); bin/release/session-waits (edit ARCHITECTURE.md's "Release tools" row); bin/archive/windows-sandbox/ (remove the "Retired tools" row); test/fixtures/evaluator-tools/user-process.sh.
- **At the end, after the comparisons**: test/fixtures/judge-loop/two-rounds/, test-speedup/maven-bin and pytest-bin; golden/r5/A (1.6 MB), golden/make_r5.py, make-fixture.sh; skills/restore-sessions/evals/e2e.sh, local-tools/wsl/me-two-test.sh. The 6 PNGs in agents/report-writer/cases/focus/cards (1.16 MB) are byte-identical to golden/r5/B/cards (whether check.py needs them there was not checked). agents/evals/report-writer/run.sh: ask, the user may run it by hand.
- **Keep**: examples/first-project, check.py, ledger.jsonl, golden/r5/B, RUBRIC.md.
- **Branches**: 12 local loop/*; four are merged (r1-c3, r2-c1, r3-c1, r4-c1), the other eight each hold one unmerged losing candidate: ask. 14 other merged branches can go. Keep mac-handoff and sandbox-flag.
- **The user's, left alone**: `stash@{0}`, hooks/usage-guard/test.sh.bak, the untracked wiki/AI-Tells.md.

## The test code's own worst places

test/run:85, 88-90, 104, 111 (several statements a line, nested `||` chains, sed programs in assignments), :10 and :28 (a PATH rewrite and a regex parser; the file does five jobs; the 120-line limit was the old plan's and binds nothing now); common.bash:8-12 (patches bats' trap through `eval`), :80-85 = run-agent.bash:115-120, :73 = run-agent.bash:139; run-agent.bash:60-81 (five ways of killing), dead `ra_id` :213, `claude_ran` :220, `has` :171; install.bash:46-56; autopilot.bash:57, 72; skills.bats:22, agents.bats:17, iterm2.bats:51, runner.bats:45-58. Locked leftovers: usage-guard-cases.bats:59-81, and `# bats test_tags=feature:` lines from the old runner.

## Checks that pin a path or wording

- test/agents.bats "smoke agent-prompts": every `$CFG/…`, `$REPO/…` or backticked path in the 7 agent files must exist; run-agent.sh keeps its options in a `case "${1:-}" in` … `esac` block at column 0; tool names are read from the three MCP servers' files.
- Usage tests import `parse` from run-agent/scripts; "smoke helper" copies only helper-mcp/server.py and stamp-wiki; the Mac branch of the phone test copies phone-shot.sh, md2html.py, md2screens.py. MCP servers start with `--with-requirements <server.py>`, so the dependency block stays in server.py.
- statusline.bats wants exactly one jq start and no awk or tr. runner.bats pins install.yml's jobs and `timeout-minutes: 5`. test/run looks for `setup_file() { … story <name>; }` on one line.
- find-personal-paths.sh fails on home paths or the owner's name everywhere except wiki/, archive/, plans/, examples/ and agents/evals/, so moving a file out of agents/evals/ exposes it. check-wiki-quotes pins wording in planner.md, worker.md, evaluator.md, USAGE.txt.
- settings.json's allow rules name run-agent.sh, so it cannot move unless the user edits settings.json. UPDATING.md steps 3 to 8 are run by step number and opening words. File names in AGENTS.md, ARCHITECTURE.md and the wiki are checked by no test: updated by hand.
