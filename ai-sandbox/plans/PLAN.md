# Spec: claude-config fully on GitHub and ready to release as v1.4.0, with a Mac handoff for it and terminal-pet

## Ask

First message: "I'm going to go on vacation. I want to set myself up where I can continue working on my main projects from my PC on my Mac. Specifically, I want the Claude config project to be up to date on GitHub and with a new high quality release."

- How the release treats the usage-guard work: "It's done now and shipped."
- Projects besides claude-config: "terminal-pet"
- How plans text travels: "Public branch, as in November"
- What would convince you: "Green tests on the release, Real update from v1.3.1"
- Leftovers that also go to GitHub: "Weekly-roundup files, AI-Tells wiki page, Slowpoke pet branch"
- Publishing: "OPtion 3; evaluator will publish it" (Option 3 = "Prepare, then wait for me")
- Mac projects folder: "None of these. We shouldn't need to know"
- What the branch holds: "Those plus all research files"

Open: none.

## What to build

"I'm going to go on vacation. I want to set myself up where I can continue working on my main projects from my PC on my Mac. Specifically, I want the Claude config project to be up to date on GitHub and with a new high quality release.": everything of claude-config is on GitHub, v1.4.0 is prepared and proven so the evaluator can publish it, and a public branch lets a Mac pick up claude-config and terminal-pet with their plans text.

## Done when

1. `git status` in `/home/jaxon/files/claude-config` is clean with nothing unpushed, the wiki shows the AI-Tells page, and `Gidntsquia/terminal-pet` has a `slowpoke` branch (R1–R3).
2. The release commit on `main` records 1.4.0 everywhere, all five `install` jobs are green on it, and a scratch home installed at the real v1.3.1 updates to it and ends `all checks passed` with version 1.4.0 (R4–R9).
3. The notes file and one publish command are waiting for the evaluator; once the evaluator runs it, v1.4.0 is Latest and its release run is green (R10–R11).
4. In an empty folder of any name, the steps of `MAC-SETUP.md` from branch `mac-handoff` give clones of claude-config and terminal-pet with their plans text in place (R12–R16).

## Facts

Research ran before round 1 (the repo had files and an EVAL, and the ask named a release and a Mac) and after round 1 (the user said the guard work had shipped); tiers `repo` and `external`, 5 researchers, 2026-12-21 10:41–10:52 PM ET.

- `origin/main` = local main = b7153b5, green on docker, ubuntu, macos-15, windows, wsl (run 50966537439); guard EVAL says ship; dirty: only the two weekly-roundup files: `plans/research/vacation-repo-state.md`, "Recheck at 10:52 PM ET".
- Version lives in `pyproject.toml` and `uv.lock`; the release also needs the CHANGELOG heading and an UPDATING.md step-8 bullet: `plans/research/vacation-release-practice.md`, "Version and steps".
- Notes follow the v1.3.1 shape and `skills/write-readme/references/style.md`: same file, "Notes style (v1.3.1)".
- Docs that no longer match: same file, "Stale docs".
- Earlier release mistakes (tag before green CI, pyproject not bumped, moved tag): same file, "Past mistakes a checklist should hold".
- `install` runs on push to main and on `release: published`; no test updates from the real v1.3.1: same file, "macOS".
- terminal-pet: `slowpoke` (6d536af) is not on origin; plans text is 1.3 MB plus 20 KB: `plans/research/vacation-repo-state.md`, "Recheck".
- Local `mac-handoff` is 085954c; November's build steps are in `/home/jaxon/files/claude-config/plans/archive/PLAN-2026-11-19-mac-handoff.md`; research folders across projects: 306 files, 2.2 MB: `plans/research/vacation-mac-needs.md`.
- Unverified: whether origin still has `mac-handoff` (`git branch -a -v` lists it; GitHub's activity API recorded a deletion on 2026-11-23). R12 builds both outcomes.
- Unverified: whether `--settings merge` updates the PostToolUse matcher in an older settings.json (`install/config.py` not read). R8 builds both outcomes.
- Unverified: terminal-pet building on macOS (not run). R14 says so on the page.

## Requirements

Parts from: "I want the Claude config project to be up to date on GitHub and with a new high quality release", then "continue working on my main projects from my PC on my Mac".

A. Up to date on GitHub: serves done-check 1

1. (user, "Weekly-roundup files") `skills/weekly-roundup/project_colors.json` and `state.json` are one commit on claude-config main, pushed.
2. (user, "AI-Tells wiki page") `wiki/AI-Tells.md` is committed and pushed in the wiki clone.
3. (user, "Slowpoke pet branch") Local branch `slowpoke` of `/home/jaxon/files/terminal-pet` is pushed to origin as `slowpoke`, unmerged, with no force.

B. The release: serves done-checks 2 and 3

4. (default) The version is 1.4.0 (assumed: semver, new agents and a renamed tool): `pyproject.toml`, `uv.lock`, and CHANGELOG `## Unreleased` renamed `## v1.4.0 — 2026-12-22` with a new empty `## Unreleased` above it.
5. (default) UPDATING.md step 8 gains a "1.3.1 to 1.4.0" bullet naming `cleanupPeriodDays: 3650`, the wider PostToolUse matcher and the `schedule` to `run` rename.
6. (default) Every item under "Stale docs" is corrected in README, INSTALL.md, UPDATING.md and the wiki, and the wiki is pushed.
7. (default) A script `scripts/release/check-version.sh` exits 0 only when pyproject, uv.lock and the top released CHANGELOG heading name the same version, and takes an optional tag name to compare as well; `test/run` runs it.
8. (user, "Real update from v1.3.1") A script `scripts/release/update-from.sh v1.3.1` installs that tag into a scratch HOME, tags the release commit `v1.4.0` in a scratch clone only, runs UPDATING.md's commands and prints the `--check` result and recorded version. If the updated settings.json holds the wider matcher: the step-8 bullet says the update sets it; else: the bullet gives the line to add by hand.
9. (user, "Green tests on the release") The release commit is pushed to main and all five `install` jobs pass on it before anything else in group B is called done.
10. (user, "OPtion 3; evaluator will publish it") The worker creates no tag and no release in the real repo. It writes `/home/jaxon/files/claude-config/plans/release-notes-v1.4.0.md` in the v1.3.1 shape, each bullet traceable to a CHANGELOG entry, with a `## Known issues` section listing: Mac window tools untried on a real Mac; a scheduled run under the new guard untried.
11. (user, same answer) `plans/WORKER_NOTES.md` here ends with "For the evaluator": the release sha, the run id, R8's output, and the publish commands (annotated tag `v1.4.0` on that sha, push the tag, `gh release create v1.4.0 --verify-tag --title v1.4.0 --notes-file <that file> --latest`, then watch the release run).

C. The Mac handoff: serves done-check 4

12. (user, "Public branch, as in November") Branch `mac-handoff` of claude-config gets one new commit on top of 085954c and is pushed without force. If origin has the branch: it fast-forwards; else: the push creates it.
13. (user, "Those plus all research files") The branch holds, as `<project>/plans/...`: every `.md` under plans/ of claude-config, terminal-pet and terminal-pet-slowpoke; `plans/research/*.md` of every other project under `/home/jaxon/files` except security-investigations; claude-config's 4 memory files; this folder's `plans/` text.
14. (user, "We shouldn't need to know") `MAC-SETUP.md` on the branch names no projects folder: its steps run from whatever folder the reader is in, clone both repos there, run `./install.sh`, sign in to `claude` and `gh`, and run R15's script. It states that terminal-pet's build on macOS is untested.
15. (default) `restore.sh` on the branch copies each `<project>/plans` into the sibling clone of that name beside the branch checkout, makes missing project folders, and copies memory into the folder Claude derives from the clone's path; it runs under `/bin/bash` 3.2.
16. (default) Before the push, every file bound for the branch is scanned with November's secret patterns; a matching file stays off the branch and is listed by path in `LEFT-BEHIND.md`; with none, that section reads "none".

also, built after the above: `save.sh` on the branch, which commits the Mac's plans text back to `mac-handoff` for the return trip; a line in WORKER_NOTES telling the user that `~/.claude/settings.json` still lacks `cleanupPeriodDays` and the wider matcher.

## Constraints

- Repos by absolute path: `/home/jaxon/files/claude-config`, its `wiki/`, `/home/jaxon/files/terminal-pet`. This plan lives in ai-sandbox because it spans them (default).
- claude-config's stack as it is: bash that passes under 3.2, Python via uv, `test/run`.
- No published tag is moved, nothing is force-pushed, branch `sandbox-flag`, PR #5, `loop/*` and the stash stay as they are.
- Doc and notes wording follows `skills/write-readme/references/style.md`.

## Acceptance criteria

- [ ] Done 1 / R1–R3: `git status -sb` in claude-config and wiki shows nothing dirty or ahead; `git ls-remote --heads` of terminal-pet lists `slowpoke`.
- [ ] Done 2 / R4, R7: `scripts/release/check-version.sh` exits 0 and prints 1.4.0.
- [ ] Done 2 / R8: `scripts/release/update-from.sh v1.3.1` ends `all checks passed` and prints version 1.4.0.
- [ ] Done 2 / R9: `gh run list` shows the release sha with five green jobs.
- [ ] Done 2 / R5–R6: each "Stale docs" line is read against the file and no longer holds.
- [ ] Done 3 / R10–R11: the notes file and the publish commands exist; `git tag -l v1.4.0` in the real clone prints nothing until the evaluator publishes; afterwards `gh release view v1.4.0` shows Latest and its run is green.
- [ ] Done 4 / R12–R16: in a scratch folder with an arbitrary name, MAC-SETUP.md's clone and `restore.sh` steps leave `claude-config/plans/PLAN.md`, `terminal-pet/plans/` text and other projects' `plans/research/` in place; the branch has no file from security-investigations.
