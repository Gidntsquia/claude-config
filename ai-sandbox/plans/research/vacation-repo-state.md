# Research: claude-config repo and GitHub state before the vacation (2026-12-21, 10:41–10:43 PM ET, tier repo)

Answers: what in claude-config is not on GitHub yet (unpushed commits, dirty files, branches, wiki, plans), is main green and releasable, is a worker running, which usage-guard items are unmet.

## Not on GitHub
- main is ahead of origin/main (3607108): 5fb2f1a (Dec 20, 5:13 PM, guard asks instead of blocking), e1b5bda (Dec 21, 12:11 AM), and b7153b5 (Dec 21, 10:43 PM, landed during research). origin/main has nothing missing locally.
- A worker was live in the clone (`claude --agent worker . --model fable --effort low`, pid 385837, tmux pane 0:1.4, started 10:39 PM), editing CHANGELOG.md and hooks/usage-guard/{README.md,test.sh,usage_guard.py}. Its diff matched both EVAL fixes (`save_past_days()`, `approved()`).
- Dirty and not the worker's: skills/weekly-roundup/project_colors.json (+1 color line), state.json (last run, artifact URL, cap 180).
- Branches on no remote: sandbox-flag (72b188b, Dec 17, +250 lines, `install.sh --sandbox-bridge`, not in main); loop/r1-c1, r1-c2, r3-c3, r4-c2, r4-c3 (1 commit each, no equal patch in main; they look like replaced speed candidates). loop/r2-c2, r2-c3, r3-c2 are in main as equal patches.
- 15 extra worktrees (14 under ~/.cache/claude-config-cleanup, 1 ~/.cache/claude-config-sandbox-flag), none with uncommitted work. One stash: a single `# x` line in statusline.sh.
- Wiki clone even with origin/master (e66389c, Dec 19); one untracked file AI-Tells.md (7.5 KB, Oct 21).
- Open PR #5 "Planner: one plan in phases" (draft, 26 commits, red on Windows, last updated Dec 13). Open issues #3 and #11.
- plans/ is git-ignored, 145 MB (511 .md files are 2.5 MB). archive/, wiki/, .claude/settings.local.json also ignored.
- The repo is public. A pattern scan of the unpushed commits, dirty files, AI-Tells.md and sandbox-flag matched 0 secrets (patterns only).

## CI
- install.yml runs on release published, manual dispatch, push to main and every pull request; five jobs (ubuntu, macos-15, windows, docker, wsl), each `test/run`. rerun-mac.yml reruns a macOS job that got no runner.
- origin/main 3607108 is green: run 50678280430 (Dec 20, 3:50 PM), all five jobs. Last 6 runs on main succeeded. v1.3.1 release run 46295883099 succeeded. The unpushed commits have had no CI.
- main had no branch protection on Dec 18.

## Usage-guard round (plans/EVAL.md, Dec 21, "rerun worker", 3 of 5 checks pass)
- Unmet: (1) daily totals saved only for the day before a worker start; (2) a launch approved with Yes is not counted; (3) ~/.claude/hooks/usage-guard is a real folder (old copy, Dec 20 4:45 PM), not a link into the clone; (4) `cleanupPeriodDays: 3650` and the PostToolUse matcher `Edit|Write|NotebookEdit|MultiEdit` are missing from ~/.claude/settings.json.
- Untried: a real scheduled run; the 12:05 AM self-booking. Leftovers: tmux servers gpane (pid 292983) and ugpane (pid 304893); two copies of the Claude login under /tmp/claude-1000/s/.
- `./install.sh --check`: 66 PASS, 0 FAIL, 1 SKIP (settings.json differs), "all checks passed". Its guard line passes with the old copy because check_guard only tests that the file exists (install/check.sh).
- Last recorded tests for e1b5bda: `test/run` PASS 72 tests; hooks/usage-guard/test.sh 338 passed.

## Recheck at 10:52 PM ET (after the user said the guard work is "done now and shipped")
- origin/main = local main = b7153b5e675eec4de45a7a0f0703c55548c89af6; nothing unpushed. Dirty: only the two weekly-roundup files.
- Install run 50966537439 for b7153b5 (10:49–10:51 PM): docker, ubuntu-latest, macos-15, windows-latest, wsl all succeeded.
- plans/EVAL.md now reads "second round", "Verdict: ship", 6 of 7 checks; the failed one is `cleanupPeriodDays`, left to the user.
- ~/.claude/hooks/usage-guard is a symlink into the clone (made 10:49 PM). ~/.claude/settings.json still lacks `cleanupPeriodDays`, and its only PostToolUse matcher is `Bash|Monitor`.
- Worker 385837 is gone; an evaluator (pid 414372) was still running; tmux servers gpane and ugpane still up.
- 531 commits in v1.3.1..main; `## Unreleased` is still the top CHANGELOG section (line 3; v1.3.1 at line 104).
- terminal-pet (Gidntsquia/terminal-pet): origin has only main (3737f4c), equal to local. `slowpoke` (6d536af, Dec 12) is not on origin; 196 of its 197 commits have an equal patch in main, so only 6d536af (the Slowpoke pet) is new; it sits on local `backup/main-before-reword`. No dirty files. 50 local-only branches (slowpoke, backup/main-before-reword, 12 loop/*, 36 r13/*). plans/ .md text: 1.3 MB (terminal-pet), 20 KB (terminal-pet-slowpoke). Memory folder exists, empty.
- `mac-handoff`: local 085954c (Nov 19), 103 files: LEFT-BEHIND.md, MAC-SETUP.md, archive/, memory/, plans/ text. `git branch -a -v` lists it on origin, while GitHub's activity API recorded its deletion on 2026-11-23 (vacation-mac-needs.md), so whether origin still has it is unverified. No script in scripts/ builds it; the November build steps are in plans/archive/PLAN-2026-11-19-mac-handoff.md.

## What stands between (as of 10:43 PM; the recheck above is newer) the clone and "everything on GitHub"
Recommended order: let the worker finish; evaluate; commit guard and roundup files separately; push main; wait for green CI; then push sandbox-flag as a backup branch and carry a scanned plans/ text copy. Fallback if time runs out: 3607108 is the last fully green commit and has neither guard commit.

## Is main releasable
origin/main is; local main is not until the two guard defects are fixed and CI has seen it. No test covers a signed-in Claude Code (TESTING.md: scripts/release/rehearsal.sh, Mac only). Release work left: version number, notes cut from the 7,700-word `## Unreleased` section (CHANGELOG.md lines 3–102).
