# Research: run-agent trust prompt, next line, starting the next agent

Three researchers, 2026-12-09, 2:27–2:35 PM ET. Repo: `/home/jaxon/files/claude-config` (main, 57 commits ahead of GitHub's d3bf827; GitHub has nothing newer).

## Session log findings
Source: `~/.claude/projects/-home-jaxon-files-deadlock-street-brawl-mod/*.jsonl` (11 sessions, 12-08 5:31 PM to 12-09 2:26 PM ET).
- Every finished turn that called `mcp__run-agent__next` printed the returned lines word for word (14 turns). No permission denial, tmux error or trust-dialog stop appears.
- The one failure: session a85962dd (worker, fable), lines 1427–1503.
  - 12:48:55 AM: user "… Send back to the planner for me wi[th …]". Worker called `next` {planner, long prompt, run: true}. Result ended `(pane %1 is replaced)`. No planner took over.
  - 12:50:32 AM: user "Start the planner now". Same call, same result, nothing started. Worker then told the user to type `claude --agent planner "..."` by hand.
  - 12:51:10 AM: user "Use run agent instead of next". Worker ran Bash `run-agent.sh planner "<prompt>"`; it returned `running: claude --agent planner "..." --name "planner: deadlock-street-brawl-mod (fable)"` and planner 818495f6 started at 12:51 AM.
  - Why the run=true start did nothing was not found.
- Once (4f772130, 12-08 6:08 PM) a worker ran `run-agent.sh --next evaluator "."` through Bash instead of the MCP tool; the output was correct.

## Start paths
- Now: `skills/run-agent/scripts/run-agent.sh:412-413` builds the command, `:493` the wrap; split/window through `open_target()` `:154` (`:494-498`); else `tmux respawn-pane -k` at `:504`.
- Typed `/run-agent`: `launch.py` relaunch, command `:584-590`, window `:592-600`, respawn `:602-605`.
- Scheduled and handoff: `start_runner()` `run-agent.sh:206`, job wrap `:263`; when it fires, `runner.sh:97` builds the wrap, `:105` `started()` watches the pane 30 s, start at `:131` (window) or `:134` (respawn). Handoff (`run-agent.sh:290/357-`) goes the same way.
- MCP `next`: `skills/run-agent/mcp/server.py:138-160`; run=True starts a detached `sleep 2; run-agent.sh --relaunch <args>`.
- MCP `schedule` description `server.py:88-91`; `handoff` `:123-125`; `next` `:140-143`.

## Next-line text and where it is stated
- `launch.py:727-742` `next_line()` (`next_sentence()` `:720-725`) prints: the sentence; `/run-agent <agent> "<prompt>"`; `Without run-agent: [worker env] claude --agent <agent> "<prompt>"` (`:741`).
- Live files that print, quote or test the fallback line or "three lines": `launch.py:33,741`; `run-agent.sh:67,356`; `SKILL.md:45`; `mcp/server.py:140-141`; `test/machine/run-agent-targets-quick.bats:42,43,50,65,69,80`; `agents/planner.md:67`; `agents/worker.md:119,152`; `agents/evaluator.md:52`; `wiki/Workflow.md:23,28,62,94,108,196,204`; `wiki/Glossary-and-FAQ.md:54`; `CHANGELOG.md:92` (history, stays).
- Other copies: `assistant/assistant.md`, `assistant/mcp/server.py`, `test/faults/agent-prompts/next-tool-renamed.patch`.
- Agents calling `mcp__run-agent__schedule`: `director.md:113`, `orchestrator.md:61`, `worker.md:134`. No agent file mentions run=True or starting the next agent on request.

## Trust dialog
- Claude Code 2.1.340. Trust is `projects["<abs path>"].hasTrustDialogAccepted` in `~/.claude.json`; the bundle's own hint names this key.
- Inside a git repo the key is on the repo root and covers the repo. Outside a repo a trusted folder covers its subfolders except nested git repos. `/home/jaxon/files` is trusted, so a plain new subfolder never shows the dialog; a new folder with its own `git init` does. Trust given in the home folder lasts one session only. Source: https://code.claude.com/docs/en/permissions#project-allow-rules-and-workspace-trust
- No flag, env var or setting skips the dialog in interactive sessions; only `-p` does.
- Dialog text: "Quick safety check: Is this a project you created or one you trust?" with "Yes, I trust this folder" (variant "… and its repository") and "No, exit".
- The repo already has an atomic writer for the key: `assistant/mcp/server.py:1969-1995`.
- Unverified: whether a running Claude Code rewrites `~/.claude.json` and drops an outside edit (`stat` showed it modified during a live session; no doc checked).

## Tests and repo state
- `test/run --only <feature>`; run-agent cases are `test/machine/run-agent-*.bats` (18 files), each on private tmux sockets (`test/helpers/run-agent.bash:3-4`). Latest full log `test/results/full-ubuntu.txt`: 0 failed, 11-27.
- `CHANGELOG.md` has an open Unreleased section above v1.3.1. `skills/run-agent-dev` no longer exists.
- Uncommitted and not the worker's: four files under `skills/weekly-roundup/`.
- `docs/agent-style.md` exists.
