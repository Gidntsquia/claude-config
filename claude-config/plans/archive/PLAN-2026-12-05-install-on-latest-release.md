# Spec: This PC's claude-config install is on the latest release (v1.3.1) and says so

## Ask
"I want to update my claude config to the latest version"
- Update to: "Latest release, per UPDATING.md"
- Machines: "This PC only"
- Your edits: "Keep mine, report it"
- What to do (after research showed the install is already on v1.3.1): "Fix the version number"
- Publish: "Commit on main, no release"
- Session proof: "Agents and run-agent tools load", "A full hand-off runs", "Version reads 1.3.1", "Status line looks right"
- Leftover `~/.claude/local-tools/__pycache__.pre-link`: "Delete it"
- Refocus: "Yes, lead with the install being current"

## What to build
"I want to update my claude config to the latest version": this PC's install is on the latest release and says so; the version-number fix, its commit and the leftover cleanup are how it gets there.

## Done when
1. In a fresh session, `~/.claude/claude-config.json` shows `"version": "1.3.1"` and `git describe --tags` starts with `v1.3.1` (R1–R4).
2. A fresh `claude --agent planner` session starts without errors and lists the run-agent tools and the researcher subagent (R5–R6).
3. In one tmux pane, the planner ends with its `/run-agent` line and the worker starts from it in the same pane (R5).
4. The squid status line draws in the fresh session with usage numbers, as before (R5).
5. `./install.sh --check` ends `all checks passed` with no WARN line, and `plans/UPDATE-REPORT.md` names what changed and what was kept (R7–R9).

## Facts
Research ran after round 1, because round-2 options rested on the live release and install state; tier repo. Details: `plans/research/update-to-latest.md`.
- v1.3.1 is the latest full release and HEAD, main and origin/main all sit on it: "Release and clone state".
- `install.sh` copies `version` from `pyproject.toml` (1.3.0 at the v1.3.1 commit) into `claude-config.json` on every run: "Where the version number comes from".
- `--check` passes with one WARN for the `.pre-link` leftover; the 1.3.0-to-1.3.1 settings step has nothing to delete; Claude Code 2.1.337, uv 0.12.10, run-agent registered: "Install state on this PC".
- UPDATING.md has no step left to run on this PC: "What UPDATING.md still has to change".

## Requirements
Parts from: "I want to update my claude config to the latest version"

A. The install reads the latest version: serves done-check 1
1. (user, "Fix the version number") `pyproject.toml`'s `version` reads `1.3.1`; if `uv.lock` records this project's own version, that entry reads `1.3.1` too, with no other lock entry changed.
2. (user, "Latest release, per UPDATING.md") After `./install.sh` is rerun from the clone, `~/.claude/claude-config.json` reads `"version": "1.3.1"` and every other key keeps its current value.
3. (user, "Commit on main, no release") The fix is one commit on main with a `CHANGELOG.md` line under `## Unreleased` saying v1.3.1 installs recorded 1.3.0; no tag, no GitHub release, no push.
4. (default) `git merge-base --is-ancestor v1.3.1 HEAD` exits 0 and `test/run` ends `PASS <n> tests`; no new guard test is added (the user chose the fix without the guard).

B. The updated config works in a fresh session: serves done-checks 2–4
5. (user, "Agents and run-agent tools load", "A full hand-off runs", "Status line looks right") No agent file, run-agent file, status-line file or `settings.json` changes; the only tracked files changed are `pyproject.toml`, `CHANGELOG.md` and, per R1, `uv.lock`.
6. (default) `claude mcp list` still shows run-agent connected after the reinstall.

C. Cleanup and report: serves done-check 5
7. (user, "Delete it") `~/.claude/local-tools/__pycache__.pre-link` is gone and `./install.sh --check` prints no WARN line and ends `all checks passed`.
8. (user, "Keep mine, report it") Any `kept yours: <path>` line the reinstall prints leaves that path byte for byte and is copied into the report; with none, the report reads "kept: none".
9. (default) `plans/UPDATE-REPORT.md`, at most 20 lines: old and new recorded version, the release tag, the commit hash, the deleted leftover path, the kept list, the last line of `--check`, and that running sessions need a restart.

## Constraints
- Stack as the repo has it: bash `install.sh`, `pyproject.toml` with uv, bats through `test/run`.
- UPDATING.md's rules hold: no `git reset --hard`, `git checkout -- .`, `git clean` or force-push; nothing the user wrote is lost.
- `settings.json` is not edited (a Claude session cannot write it, and nothing in it needs to change).
- `claude-config.json`'s version is written only by the installer, never by hand.
- This PC only; no Mac steps.
- The local v1.1.0 tag stays as it is.

## Acceptance criteria
- [ ] Done 1 / R1–R2: in a new session, `grep version ~/.claude/claude-config.json` prints 1.3.1; `grep '^version' pyproject.toml` prints 1.3.1.
- [ ] Done 1 / R3–R4: `git log -1 --stat` shows one commit touching only the R5 files; `git status -sb` shows main 1 ahead of origin; `git tag` unchanged; `test/run` ends `PASS`.
- [ ] Done 2 / R5–R6: the user starts `claude --agent planner` in a new tmux pane and sees it start clean with the run-agent tools and the researcher listed.
- [ ] Done 3 / R5: the user sees the planner's `/run-agent` line start the worker in the same pane.
- [ ] Done 4 / R5: the user sees the squid status line with usage numbers.
- [ ] Done 5 / R7: `./install.sh --check | grep -c WARN` prints 0 and the last line is `all checks passed`; the `.pre-link` path does not exist.
- [ ] Done 5 / R8–R9: `plans/UPDATE-REPORT.md` exists, is 20 lines or fewer and has every item R9 names.
