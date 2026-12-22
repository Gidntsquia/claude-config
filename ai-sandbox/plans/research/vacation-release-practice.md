# Research: how claude-config releases are made and what a high quality one needs (2026-12-21, 10:41–10:42 PM ET, tier repo)

Answers: where the claude-config version number lives, release steps and notes style, what changed since v1.3.1, stale docs, next version number, release quality gates, past release mistakes.

## Version and steps
- Version is in pyproject.toml (`version = "1.3.1"`) and uv.lock (package `claude-config`); install.sh:199 reads pyproject, :193 writes `version` to ~/.claude/claude-config.json.
- A release bumps pyproject.toml and uv.lock, turns CHANGELOG `## Unreleased` into `## vX.Y.Z — <date>`, adds a "1.3.1 to X" bullet to UPDATING.md step 8, and tags.
- Recorded way (git-ignored notes only): annotated tag `vX.Y.Z` with message `vX.Y.Z`, push the tag, `gh release create <tag> --title <tag> --notes-file <file> --latest` (or `--prerelease`). RELEASE_NOTES.md left the repo on Nov 24 (14ac3fc); notes need a scratch file.
- History: v1.3.0 had beta.1–5 and rc.1, then a full release Nov 25 8:07 PM; v1.3.1 went straight to full on Nov 29 1:33 PM and is Latest.
- No written version rule. Under ordinary semver this release is 1.4.0 (new agents and skills, renamed MCP tool, new settings defaults).

## Notes style (v1.3.1)
One opening sentence plus "Everything since v1.3.0 (date) is here." Headings: `## Highlights ✨` (4 bullets), `## Agents 🤖`, `## run-agent 🔁`, `## Install 🧰`, `## Settings ⚙️`, `## Known issues`, `## Agent versions 📄` (file at sha, date); closing links to CHANGELOG and TESTING at the tag. Bullets are 1–3 plain sentences on what a user notices, often "Before, ...". Voice rules: skills/write-readme/references/style.md. The user said of the beta notes: "We will need a closer look when we do the full release".

## Changes since v1.3.1 (530 commits, 602 files)
- Agents: six new (director, orchestrator, direction-setter, builder, checker, judge) for unattended runs; planner, researcher, worker, evaluator prompts changed; evaluator shows cards and asks one question.
- Skills: new autopilot, code-cleanup, judge-loop, judge-loop-setup, judge-loop-pilot; restore-sessions brings back every open session.
- run-agent: MCP tool `schedule` renamed `run`; model and effort as real flags; start folder marked trusted; next step is two lines.
- Usage guard: asks instead of blocking; launch plan; warnings at 24 and 29.
- Settings: `cleanupPeriodDays: 3650`; PostToolUse matcher also covers Edit, Write, NotebookEdit, MultiEdit.
- Install: install.sh split into install/; Windows paths fixed; wrong recorded version fixed.
- Tests: 795 cut to 72, one command (`test/run`).

## Stale docs
- UPDATING.md: no "1.3.1 to next" bullet (nothing on the two settings changes).
- wiki/Updating.md: "What no test covers" names five deleted test scripts; rollback example says v1.2.1.
- wiki/How-The-Evaluator-Opens-Items.md: names deleted `test/evaluator-tools.sh`.
- wiki/Install-This-Config-Repo.md: "planner, worker, evaluator, helper and four more".
- README line 54, wiki/Features.md line 53, wiki/When-The-Worker-Is-Blocked-Or-Waiting.md line 15: guard described as stopping, not asking; the last also says "the three lines the script printed".
- INSTALL.md never mentions `uv` (run-agent and assistant MCP servers start with it).
- README "thirteen agents, nine skills": 12 skill folders exist.

## macOS
- Needs git, bash, python3; tmux only with `--terminal`; Firefox, iTerm2, Nerd Font optional; `uv` missing gives only a note. Scripts are tested on bash 3.2.
- macOS CI covers a fresh install ending `all checks passed` and an update from a pre-v1.3 layout; passed at 3607108.
- No test updates from the real v1.3.1 (the update test uses made-up v9.0.0 and v9.1.0). scripts/release/rehearsal.sh defaults to v1.2.1 and v1.3.0-beta.5 and needs a Mac with Docker and a Keychain token.
- INSTALL.md step 2 clones main, not the latest tag. UPDATING.md moves to the latest full tag and skips pre-releases.

## Past mistakes a checklist should hold
- beta.1–3 were published and then failed CI: get CI green on the commit before tagging.
- The v1.3.1 tag has pyproject at 1.3.0: compare tag, pyproject, uv.lock.
- The v1.2.0 tag kept old settings and notes after a later commit: finish notes before tagging.
- Local and remote v1.1.0 tags differ: never move a published tag.
- Auto mode refused `gh release create` for v1.2.0 and v1.2.1: publishing needs the user's go-ahead.

## Quality gates
- Exist: five CI jobs green on the commit and again on the tag; fresh install then `./install.sh --check` (CI); update by UPDATING.md's commands with made-up versions (CI); Docker fresh install (CI); rehearsal.sh (Mac only, not run for the Dec 20 cleanup).
- Missing: update from the real v1.3.1 in a scratch home; a check that tag, pyproject, uv.lock and changelog heading agree; a docs pass over the stale list; a changelog-to-notes trace; a signed-in run on a real Mac.
- Online practice (see vacation-cross-machine.md): Keep a Changelog; pre-release then promote (`gh release edit`, `gh release create --verify-tag`); upgrade test from the previous tag (Zarf).

## Unfinished or risky
- Usage guard: finish first (recommended), or release from 3607108 without it, or ship with a Known issues line.
- `cleanupPeriodDays: 3650` reaches every installer lacking the key: say so in the notes.
- Leave out: sandbox-flag, mac-handoff, PR #5, loop/*, the stash.
- Mac window tools and the ten-part cleanup are green in CI but untried on a real Mac.

## Unverified
- Whether `--settings merge` updates the changed PostToolUse matcher in a settings.json that has the older hook entry (install/config.py and scripts/merge-settings.py not read).
- Whether a Mac cloned from main after the last tag passes UPDATING.md step 9 (`merge --ff-only "$TAG"`, `describe --tags --exact-match`).
- Whether tags are protected (`gh api repos/Gidntsquia/claude-config/rulesets` printed nothing; issue #11 mentions an "interim protection").
