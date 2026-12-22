# Research: run-agent start folder (2026-12-09)

Written by the planner from five researcher replies: after round 1 at 9:01–9:02 PM ET (code, session logs, picture report), and after round 2 at 9:07 PM ET (a deeper log search the user asked for, and the two stray git repos). Code: `/home/jaxon/files/claude-config`, HEAD 3f8e53b.

## Start paths and folder choice
- MCP `run` now: `mcp/server.py:56-61` runs `run-agent.sh` in `CLAUDE_PROJECT_DIR` (the folder the calling session was launched in, not its current shell folder), else the server's `os.getcwd()`. `dir` is passed as `--cwd` (`server.py:112`).
- MCP `run` with `at`: same `_cwd()`; the job stores `--cwd "${dir:-$PWD}"` (`run-agent.sh:502`).
- `run-agent.sh` from Bash: `${dir:-$PWD}` at `:521` (window/split), `:526` (trust), `:531` (respawn). A bare-name `--cwd` resolves against `$PWD`, then a sibling of the git root (`:130-134`).
- Handoff: `cd "${dir:-$PWD}"`, then `cd` to `git rev-parse --show-toplevel` (`run-agent.sh:373-374`), the only path that moves to the git root. Its scheduling step is `run-agent.sh:369` (`--at 0 --at-text 'after window' --window`).
- `/run-agent` hook and confirm step (`--step`): `launch.py:606` `cwd = os.getcwd()`, used at `:621` (window), `:630` (trust), `:634` (respawn).
- `runner.sh` replay: the job's stored `cwd` (`runner.sh:63`), used at `:129` (trust), `:134` (new window), `:137` (respawn `-c`).
- Relaunch from the job store: `run-agent.sh:265-267` falls back to `$PWD` when the stored folder is gone.
- Session name label: `parse.py:1134-1137` and `run-agent.sh:428` take the basename of the git root, else of the current folder.
- `trust.py:37-42` (`project_key`): `git -C d rev-parse --show-toplevel`, else `d`, links resolved.
- Nothing in run-agent reads `projects` from `~/.claude/claude-config.json` or falls back to `/home/jaxon/files`.
- The MCP server is set up in `~/.claude.json` with command `~/.claude/skills/run-agent/mcp/server.py` (stdio). It knows the caller only through `CLAUDE_PROJECT_DIR`.
- `agents/planner.md`, `worker.md`, `evaluator.md` use `plans/` as a relative path (current folder only).

## Session log findings
- The `plans/` drift: planner e9f5f2d6 started at the repo root `run-agent-skill-improver` (7:14 PM ET) and ran `cd ".../plans" && mv …` at 7:31:58 PM ET. At 7:37:30 PM ET the user typed `/run-agent worker opus max` there, and worker 5ff47456 started in `plans/`. At 8:55:44 PM ET the user typed `/run-agent planner "run agent sometimes starts…"` in that worker, and planner ea73fbe2 started in `plans/` (8:55:47 PM ET). Typed `/run-agent` uses the shell's current folder (`launch.py:606`, `run-agent.sh:373,531`).
- The `files` case: job #87 was created at 5:36:17 PM ET (`from_agent=1`, `at_text` "after window") by the handoff's scheduling step and fired at 5:50 PM ET as `claude --agent worker "." --model opus --effort medium --name "worker: files (opus)"`. Its `cwd` was `/home/jaxon/files/slay-the-spire-advisor` and its `folder` was "files". Session 79564fab started in the project folder. Sources: `~/.claude/run-agent/done/87.json`, `jobs.log` line 85.
- `slay-the-spire-advisor` has no `.git` of its own; from there `git rev-parse --show-toplevel` returns `/home/jaxon/files`. It had `plans/` when #87 was booked.
- The handoff then cds to that git root (`run-agent.sh:373-374`) to write `plans/WORKER_NOTES.md` and commit, which puts both in `/home/jaxon/files`. At 5:37 PM ET the caller ran `cd /home/jaxon/files && … ls .git/index.lock`.
- Probable caller: session d5b18c2d in `slay-the-spire-advisor` (2:35–5:50 PM ET, 4 `mcp__run-agent__handoff` calls). The 5:36 PM call itself was not found in its log, so the link is inferred.
- Job #84 (that caller's direct `schedule` call with `dir` set, 4:01 PM ET) got the right name, "worker: slay-the-spire-advisor (opus)". It was cancelled at 5:51 PM ET, after #87 fired.
- Session e2fd032d (8:47 PM ET) also carries the agent name "worker: files (opus)". Not opened.
- No run-agent agent started in `/home/jaxon/files` itself. The two sessions there (c52770e3, 391d1f78) and the history.jsonl prompts with project `/home/jaxon/files` were typed by hand. No job has `cwd` `/home/jaxon/files`.
- Coverage: `cleanupPeriodDays` is unset (default 30 days). The oldest session file is from 2026-09-04, and `jobs.log` goes back to job #2 (2026-10-22, 98 lines).

## Stray git repos
- `/home/jaxon/files/.git`: created 2026-12-09 1:42 PM ET. 0 commits, no branches, remotes, stash or index, 0 tracked files, 1015M (52 loose objects nothing points at, plus one temp object), 47 untracked entries.
- `/home/jaxon/.git`: created 1:44 PM ET the same day. 0 commits, no index, 116K (the bare `git init` skeleton).
- Projects with their own `.git` (claude-config, run-agent-skill-improver) resolve to themselves. The parent has no submodules or gitlinks.
- Probable source: session a767365e in `/home/jaxon` (active 1:30–2:00 PM ET) advised running `git init` in a non-repo folder so Claude Code keeps `.claude/settings.local.json` approvals. The exact command was not found.
- claude-config has no `git init` aimed at `~/files` or `$HOME`. `assistant/mcp/server.py:2140` inits only a missing `~/files/<slug>`. `server.py:1282` lists git repos under `~/files` and keeps working without the parent repo. Nothing needs either folder to be a repo.

## Picture report (phone-shot.sh)
- It is the phone-pictures feature (`test/features.txt:23`): `local-tools/common/phone-shot.sh`, plus `md2screens.py`, `md2html.py`, `phone-cuts.js`. Used by the evaluator's "phone" path and by the orchestrator/autopilot `report` step (`agents/orchestrator.md:36`). Committed on main (latest 1488470, 12:39 PM ET).
- Run: `~/.claude/local-tools/phone-shot.sh <out-base> <kind> <src>`. Kinds: `url`, `html`, `md` (markdown with relative pictures), `screens`, `text [A-B]`, `tmux <session>`. Output: `<out-base>.png` or `<out-base>-pN.png` (780x1688 parts) plus `<out-base>.cuts.json`. It prints one `png <path> WxH` line per part.
- `plans/phone/01-replay*` and `02-replay*` here are md-kind pictures of a hand-written note. `03/04-eval*` are probably screens-kind.
- How it fits this proof: one md file with one `<!-- part -->` block per start path, each giving the caller folder and the folder chosen before and after the fix. It has no compare layout of its own and pulls no folders itself.

## Approaches
- (a) One resolver in `parse.py` (already shared by `launch.py` and the server), exposed to bash (e.g. `run-agent.sh --resolve-start`), called by `run-agent.sh`, `launch.py:606` and `server.py` `_cwd()`. (b) Resolve once at booking and store the result in the job's `cwd`, so `runner.sh` replays it unchanged. (c) Fix each file on its own, which lets the paths drift apart again.
- Researcher's pick: (a) plus (b). The stored `cwd` and the shared `parse.py` already exist, and `runner.sh` needs no change.
- `trust.py`, the label and the handoff must use the same rule. Otherwise they still reach a git root above the project. Old jobs keep their stored folder.

## Tests and repo state
- Folder tests now: `run-agent-tmux.bats:18`, `run-agent-step-quick.bats:87`, `run-agent-trust.bats:44,119,149,158,170`, `run-agent-handoff.bats:48`, `run-agent-schedule.bats:169`, `run-agent-targets-quick.bats:29`. None covers a folder nested in a parent repo or a `plans/` lookup.
- claude-config: `main`, 59 ahead of `origin/main`. Four `skills/weekly-roundup/` files are modified and not this work (`SKILL.md`, `gather_data.py`, `project_colors.json`, `state.json`).
