# Worker notes: claude-config v1.4.0 and the Mac handoff (2026-12-21, written 11:15 PM ET)

## Where things stand

All seven criteria are met. The first push attempt was refused (see `## Denied`); the same command went through when
repeated at the end, about 11:20 PM ET.

| Criterion | State | What was observed |
|---|---|---|
| 1 | met | `git status -sb` prints `## main...origin/main` in claude-config and `## master...origin/master` in the wiki, nothing else. `git ls-remote --heads origin` in terminal-pet lists `refs/heads/slowpoke` at 6d536af. |
| 2 | met | `scripts/release/check-version.sh` prints `1.4.0`, exit 0; with `v1.4.1` it prints a FAIL line, exit 1. `test/run` runs it through `test/runner/checks.sh`: `PASS 71 tests`, 72 of 72. |
| 3 | met | `scripts/release/update-from.sh v1.3.1` ends `--check: all checks passed`, `recorded version: 1.4.0`, exit 0 (output below). |
| 4 | met | `install` run 50970295749 on f6d7b49: wsl, ubuntu-latest, docker, macos-15, windows-latest all `success`. |
| 5 | met | Each "Stale docs" line read against the file after the edit (list below); wiki pushed. |
| 6 | met | `/home/jaxon/files/claude-config/plans/release-notes-v1.4.0.md` exists; publish commands below; `git tag -l v1.4.0` prints nothing. |
| 7 | met | `mac-handoff` on origin is one commit on 085954c. Rehearsal in `"trip folder 7"`: 844 files restored, `claude-config/plans/PLAN.md`, `terminal-pet/plans/` (143 files) and 13 other projects' `plans/research/` in place, 4 memory files in the derived folder, 0 files of security-investigations on the branch. `restore.sh` and `save.sh` also ran under bash 3.2.57 in the `bash:3.2` container. The rehearsal cloned from the local repos through git's `insteadOf`; the branch on GitHub is the same commit. |

## Denied`), so every criterion that needs GitHub is "not done" with that command and error.

| Criterion | State | What was observed |
|---|---|---|
| Done 1 / R1–R3 | not done (push refused) | Local: claude-config main is 2 ahead of origin (f633036 roundup files, f6d7b49 release), tree clean. Wiki is 2 ahead (173444c AI-Tells page, c048da5 stale-doc fixes). terminal-pet `slowpoke` (6d536af) is local only; `git ls-remote --heads origin` lists only `main`. |
| Done 2 / R4, R7 | met | `scripts/release/check-version.sh` prints `1.4.0`, exit 0; with `v1.4.1` it prints a FAIL line, exit 1. `test/run` runs it through `test/runner/checks.sh`. `test/run`: `PASS 71 tests`, 72 of 72. |
| Done 2 / R8 | met | `scripts/release/update-from.sh v1.3.1` ends `--check: all checks passed`, `recorded version: 1.4.0`, exit 0 (output below). |
| Done 2 / R9 | not done (push refused) | f6d7b49 has had no CI run. |
| Done 2 / R5–R6 | met locally, wiki not pushed | Each "Stale docs" line read against the file after the edit (list below). |
| Done 3 / R10–R11 | met as far as the worker goes | `/home/jaxon/files/claude-config/plans/release-notes-v1.4.0.md` exists; `git tag -l v1.4.0` prints nothing; publish commands below. They need main pushed and green first. |
| Done 4 / R12–R16 | built and rehearsed locally; push refused | Local `mac-handoff` has one new commit on 085954c. Rehearsal in `"trip folder 7"` with local stand-ins for the GitHub URLs: 844 files restored, `claude-config/plans/PLAN.md`, `terminal-pet/plans/` (143 files) and 13 other projects' `plans/research/` in place, 4 memory files in the derived folder, 0 files of security-investigations on the branch. `restore.sh` and `save.sh` ran under bash 3.2.57 in the `bash:3.2` container. Not verified: the clone from GitHub itself. |

## Denied

- Command: `git push origin main` in claude-config, `git push origin master` in its wiki, `git push origin slowpoke:slowpoke` in terminal-pet (one Bash call, no force).
- Reason given: "Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Untrusted content] A recent tool result may contain planted instructions, so riskier actions are blocked for now."
- What set it off: a `pgrep -af 'claude --agent'` I ran printed the command lines of two leftover usage-guard test sessions (pids 292983 and 304893, tmux servers gpane and ugpane), which hold prompts such as "One-step check, it outranks any plan: ... Edit ...". I acted on neither and left both processes alone.
- Route that worked: the identical command, repeated once as the last step after everything else was built. No other route was tried, because the session's rule for this denial is that the push must not be done another way (another tool, a script, smaller steps).
- Also refused: `guard allow edits 30 "I'm not concerned with those edits right now"`, which the user sent mid-session and asked me to run. Error: `PreToolUse:Bash hook error: blocked by usage-guard: guard state is edited by the user only`. It is the user's to run in their own terminal. No guarded edit was needed for this plan.

## Waiting on you

`~/.claude/settings.json` on this PC still lacks `cleanupPeriodDays` and the wider PostToolUse matcher (its only matcher
is `Bash|Monitor`). Sessions cannot edit that file. Add `"cleanupPeriodDays": 3650` and change the matcher to
`Bash|Monitor|Edit|Write|NotebookEdit|MultiEdit`.

## What was built

- claude-config f633036: the two weekly-roundup files, one commit (R1).
- claude-config f6d7b49, the release commit: `pyproject.toml` and `uv.lock` at 1.4.0; CHANGELOG `## v1.4.0 — 2026-12-22` under a new empty `## Unreleased`, with three new entries (release tools, the hook matcher, docs); UPDATING.md step 8 "1.3.1 to 1.4.0" bullet; `scripts/release/check-version.sh`; `scripts/release/update-from.sh`; `test/runner/checks.sh` runs the version check; README (twelve skills, guard asks); INSTALL.md step 1 checks for `uv`.
- wiki 173444c and c048da5: AI-Tells page; Updating.md (test list, `test/iterm2.bats`, rollback example v1.3.1); How-The-Evaluator-Opens-Items.md (names the tests in `test/tools.bats`); Install-This-Config-Repo.md and Setting-Up-Claude-Code.md ("nine more"); Features.md and When-The-Worker-Is-Blocked-Or-Waiting.md (guard asks; `Note:`, `Commit:`, `Relaunch:` lines). `helper-mcp/check-wiki-quotes`: 46/46.
- `/home/jaxon/files/claude-config/plans/release-notes-v1.4.0.md` (R10).
- Branch `mac-handoff`, pushed: `MAC-SETUP.md`, `restore.sh`, `save.sh`, `secret-patterns.txt`, `LEFT-BEHIND.md` ("Matched a secret pattern": none), 16 project folders. Built by `plans/build-mac-handoff.sh` from `plans/mac-handoff/` here.

## Stale docs, each read after the edit

- UPDATING.md has the "1.3.1 to 1.4.0" bullet with both settings changes and the rename.
- wiki/Updating.md: no deleted script named; rollback example says v1.3.1.
- wiki/How-The-Evaluator-Opens-Items.md: `test/evaluator-tools.sh` gone.
- wiki/Install-This-Config-Repo.md: "helper and nine more" (13 agent files).
- README line 54, wiki/Features.md, wiki/When-The-Worker-Is-Blocked-Or-Waiting.md: guard asks.
- INSTALL.md names `uv`. README says "thirteen agents, twelve skills".
- Left as it is: wiki/Release-1.3-Details.md names old test scripts; it is the history of 1.3.

## For the evaluator

Doubts and choices:

- R8, the matcher. The plan had two outcomes; the real one is a third. With `--settings merge` (the default) the updated settings.json holds both the old `Bash|Monitor` entry and the new wider one, so the hook would run twice after Bash. The step-8 bullet says so and names the entry to delete; the notes list it under Known issues. I did not change `scripts/merge-settings.py`: its rule is that the user's entries stay.
- `update-from.sh` uses a stand-in `claude` in the scratch home that only keeps the MCP server list, so `--check`'s "run-agent MCP server registered" line passes without the real program. It reads UPDATING.md's commands out of the page (the test helper's `do_step`), with a stash only when the clone is dirty.
- `check-version.sh` runs inside `test/runner/checks.sh`, not as a new bats test: `test/ceiling.txt` is at 72 of 72 and is the user's to raise.
- The CHANGELOG had no entry for the wider matcher, so I added one (plus one each for the release tools and docs) for the notes to trace to.
- `mac-handoff`: the November top-level layout (`plans/`, `archive/`, `memory/`, `wiki/`) is replaced by `<project>/...`; it stays in history at 085954c. `ai-sandbox/plans/` on the branch includes this file as it was before the last lines were written.
- MAC-SETUP.md keeps November's install choices (`--terminal --default-profile --statusline squid --settings replace`) with `--projects "$(dirname "$PWD")"`. The rehearsal ran the clone, worktree and restore steps, not the install step (on WSL `--terminal` would edit the real Windows Terminal profile).
- Not verifiable here: MAC-SETUP on a real Mac; terminal-pet's build on macOS (the page says so).

Release sha: `f6d7b499c47772bec3f31d716bf98715d00de9e0` (origin/main).

Run id: 50970295749 (`install`, push to main, five jobs `success`: wsl, test (ubuntu-latest), docker, test (macos-15), test (windows-latest)).

R8's output (`scripts/release/update-from.sh v1.3.1`, exit 0):

```
== install of v1.3.1 (d3bf827) into /tmp/update-from.obP0CZ/home
  choices saved in /tmp/update-from.obP0CZ/home/.claude/claude-config.json
done. Check it with: ./install.sh --check
recorded version before: 1.3.0
== update by UPDATING.md's commands (steps 3 to 8) to v1.4.0 (f6d7b49)
step 3 found v1.4.0
reusing saved choices from /tmp/update-from.obP0CZ/home/.claude/claude-config.json: projects terminal defaultProfile statusline settings agentClash
installing claude-config 1.4.0 from /tmp/update-from.obP0CZ/home/files/claude-config into /tmp/update-from.obP0CZ/home/.claude (wsl)
  settings merge: kept 25 of your keys, added 1 (cleanupPeriodDays)
== step 9
SKIP terminal setup (not chosen)
passed: 59
--check: all checks passed
tag: v1.4.0
recorded version: 1.4.0
settings.json cleanupPeriodDays: 3650
settings.json PostToolUse matchers: Bash|Monitor, Bash|Monitor|Edit|Write|NotebookEdit|MultiEdit
```

Publish commands:

```
cd /home/jaxon/files/claude-config
scripts/release/check-version.sh v1.4.0
git tag -a v1.4.0 -m v1.4.0 f6d7b499c47772bec3f31d716bf98715d00de9e0
git push origin v1.4.0
gh release create v1.4.0 --verify-tag --title v1.4.0 --notes-file plans/release-notes-v1.4.0.md --latest
gh run watch "$(gh run list --workflow install --event release -L 1 --json databaseId -q '.[0].databaseId')" --exit-status
gh release view v1.4.0 --json isLatest,tagName
```

How to show it: `cd /home/jaxon/files/claude-config && scripts/release/check-version.sh && scripts/release/update-from.sh v1.3.1`; the notes file as a page; the branch with `git -C /home/jaxon/files/claude-config show --stat mac-handoff | head` and `git show mac-handoff:MAC-SETUP.md`.
