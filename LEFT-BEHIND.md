# Left behind: what is on this branch and what stayed on the PC

Written 2026-12-22 ET for the vacation handoff. Setup steps for the Mac: [MAC-SETUP.md](https://github.com/Gidntsquia/claude-config/blob/mac-handoff/MAC-SETUP.md).

## Matched a secret pattern

Every file bound for this branch was matched against `secret-patterns.txt`. A matching file stays on the PC and is listed here by path.

none

## On this branch

| Item | Where |
|---|---|
| Every `.md` under `plans/` of claude-config, terminal-pet and terminal-pet-slowpoke | `<project>/plans/` |
| `plans/research/*.md` of every other project under the PC's projects folder | `<project>/plans/research/` |
| The plan, research and worker notes of this handoff and the v1.4.0 release | `ai-sandbox/plans/` |
| claude-config's 4 memory notes | `claude-config/memory/` |

## Stayed on the PC

| Item | Why |
|---|---|
| security-investigations, all of it | left out by the plan: it describes the PC's defences |
| Logs, screenshots, scripts and eval folders under every `plans/` | only `.md` text was asked for |
| Plans text other than `plans/research/` of projects besides claude-config and terminal-pet | not asked for |
| Projects with no GitHub remote (rag-investigation, token-experiment, slay-the-spire-advisor and others) | not asked for; only their research notes are here |
| Memory notes of other projects, `~/.claude/projects/` session logs, `~/.claude/settings.json` | not asked for |
| claude-config's local branches `sandbox-flag` and `loop/*`, its one stash, draft PR #5 | the plan leaves them as they are; PR #5 is on GitHub |
| The November layout of this branch (`plans/`, `archive/`, `memory/`, `wiki/` at the top) | replaced; still in this branch's history at commit 085954c. `wiki/AI-Tells.md` is now a page of the wiki |
