# Research: handoff commit and the worker's repo step

Two researcher runs, 2026-12-10, 9:53 and 9:56 AM ET. Code: `/home/jaxon/files/claude-config`, HEAD eec40e6, `main` 60 ahead of origin, four `skills/weekly-roundup/` files modified and unstaged (SKILL.md, gather_data.py, project_colors.json, state.json).

## Handoff code today
`skills/run-agent/scripts/run-agent.sh`: comment 376 and 386, `git init` 391, exclude `printf` 394, `dirty=` 398–399, `title=` 412, `git add -A` 413, `Commit:` echoes 408, 409, 417. Only `agents/worker.md:149` calls the handoff. The MCP tool is `skills/run-agent/mcp/server.py:149` (`def handoff(...)`), docstring 150–152: "…and commit the project files as WIP. Returns the Note: / Commit: / Relaunch: lines."

## Texts that describe the handoff
- `skills/run-agent/SKILL.md:53` ("`git init` first when it is in no repo…"), also :44 and :69.
- `CHANGELOG.md:5` ("running `git init` there first… `(new repo: git init in <project>)`").
- `skills/run-agent/mcp/server.py:150-152` (docstring).
- `agents/worker.md:152` (the `Commit:` line), `agents/README.md:6`, `agents/USAGE.txt:7`.
- `run-agent.sh` comments at 376 and 386.

## Tests today
`test/machine/run-agent-handoff.bats`:
- :34 "handoff with no text on a clean tree…" (`Commit: nothing to commit` at :39)
- :74 "handoff prints the note, the commit and the relaunch" (title at :78)
- :93 "handoff commits the work and leaves a clean tree without plans/" (title at :95)
- :108 "handoff outside tmux…" (title at :113)
- :120 "handoff with no reset…" (title at :125)
- :129 "handoff outside a git repository runs git init there, writes the note and commits the work" (`(new repo: git init in nogit)` at :134) — asserts git init
- :140 "a handoff keeps plans/ out of the commit…"

`test/machine/run-agent-start-folder.bats`:
- :125 "start folder: #87 handoff names the next agent after <project>, inits it and commits there…" (`(new repo: git init in proj)` at :133, title at :142) — asserts git init
- :192 case with `Commit: no git (files is never a commit target)` at :218

No case greps the exclude lines. Cases that create new files and expect them in the commit (:74, :93, :108, :120) change with "tracked changes only".

`test/quick/agent-prompts.bats` (12 cases, lines 43–207) asserts on agent definition files, e.g. :43 "each agent's frontmatter carries the file's name and a description", :148 "every run-agent option an agent uses is one the script dispatches". No case asserts a sentence in worker.md, and no test limits its size.

Run: `cd ~/files/claude-config && TEST_JOBS=2 test/run --only run-agent` (last total, 12-09 ~11:10 PM ET: `PASS 176 tests`); plain `test/run` (PASS 31).

## slay-the-spire-advisor a5df38d
708 files, 260 under a `bin/`, `obj/` or `dist/` path. Title 236 characters. Largest files: `data/jorbs_eval/lab_cache.pkl` 7.4 MB, `data/raw/nb_tier.html` 2.0 MB, `tests/fixtures/act2-card-reward/screenshot.png` 1.5 MB. A `.gitignore` existed in that commit: `plans/`, `data/jorbs_eval/vods/`, `data/jorbs/transcripts/`, `data/jorbs_eval/frames/`; it had no build folders. 7d262db ("Round 12: … untrack build outputs") added `bin/ obj/ dist/ __pycache__/` and removed `dist/SpireAdvisor/**` from tracking.

## worker.md today
`agents/worker.md`, 2118 words; frontmatter lines 1–9 (model sonnet, effort medium, permissionMode acceptEdits). Lines 12–14: "Read `AGENTS.md` and `CLAUDE.md` before starting. Start: if `plans/WORKER_NOTES.md` ends with a `## Stopped at usage limit` section, read it first and begin with its Next line (the section stays in the file as history)." Line 18: `## Who you answer to`. Lines 107–108: "Commit as you go with `git add <paths>`, never `git add -A`. A path that git ignores (`plans/` usually is) is ignored on purpose; leave it out unless the user or the spec wants it in." Line 112: secrets in a gitignored `.env`. Lines 139–155: `## At the usage limit` (command at 149, the three lines at 152). It has no line on `git init`, `.gitignore` or build output. `ls -l ~/.claude/agents/worker.md` showed a plain file, so the symlink into the repo was not confirmed.

Other agents: none runs `git init`. `agents/builder.md:25-26`: "Commit every file the checks need, and keep build output and installed packages out of the commit, because a clean checkout has only what is committed." `agents/planner.md:15,67` adds `plans/` to `.gitignore`.

## Agent design research
Files reviewed in claude-config besides `docs/agent-style.md`: `plans/research/` autonomous-workflow.md, autopilot-audit*.md, autopilot-key-areas.md, autopilot-redesign.md, autopilot-review-*.md, builder-diversity.md, hands-off-systems.md, mcps-run-review.md, unattended-trial.md; `agents/README.md`; `AGENTS.md`. What bears on the worker's step comes from `docs/agent-style.md`:
- Rule 8 (:26): one place per rule, where it applies. The step happens before anything is built, so it sits at the start, not beside line 107.
- Rule 2 (:8): ordered work is a numbered list. For one step, one or two sentences after the Start sentence (line 14) keep the file short; a list is for when the start grows past two actions.
- Rule 11 (:35-36): Sonnet reads literally, and the worker is Sonnet at medium effort, so a list such as `bin/ obj/ dist/` would be applied as written. The step says what to cover, or labels folders as examples.
- Rule 4 (:14): the reason in one clause. Rule 10 (:32): a default with an escape hatch. Rule 16 (:52): `git init` only when the folder has no repo.
- No word budget for worker.md was found; no finding about skipped start steps. `plans/research/unattended-trial.md:11`: autopilot refuses a folder that is not a git repo.

Recommended form: one or two sentences, 40–60 words, at the end of the Start sentence. It covers: `git init` only with no repo; `.gitignore` covers the build output and installed packages of the plan's stack; the reason; line 107 unchanged.

## Title cap
Nine distinct past `WIP: stopped at usage limit` titles across the repos under `~/files`: byte lengths min 49, median 296, max 1074; 8 of 9 over 72. Git convention (from memory, not checked): subject 50, at most 72; GitHub cuts list subjects near 72. Recommended: 72 characters ending `…`, whole In-progress line in the body.
