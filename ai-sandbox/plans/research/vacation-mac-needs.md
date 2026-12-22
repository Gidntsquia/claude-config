# Research: what the Mac needs to carry on the PC's projects (2026-12-21, 10:41–10:43 PM ET, tier repo)

Answers: which projects were active in the last 30 days, which have work or no copy off this PC, what lives only on the PC, how to get plans text to a Mac, what changed since the November Mac handoff.

## Active projects (commits in 30 days; Claude sessions in 14 days)
| Folder | Commits | Sessions | GitHub | Not on GitHub |
|---|---|---|---|---|
| claude-config | 637 | 72 | public | 3 commits, 2 dirty files |
| deadlock-street-brawl-mod | 360 | 102 | public (repo deadlock-street-brawl-helper) | 0; 40 local loop branches |
| terminal-pet | 80 | 32 | public | 0 on main; ~50 local side branches |
| terminal-pet-slowpoke (worktree) | 46 | | same repo | 197 commits on branch `slowpoke` |
| dsbh-wiki | 36 | | public | 0 |
| rag-investigation | 26 | 35 | no remote | everything |
| pogo-gbl-team-generator | 12 | 4 | public | 1 untracked file; 23G out/ ignored |
| security-investigations | 8 | 5 | no remote | everything |
| mcps-assignment-creator-3 | 8 | | public | 2 commits |
| token-experiment | 7 | 9 | no remote | everything; 3.0G runs/ ignored |
| mcps-assignment-creator-2 | 4 | | public | 1 commit |
| mcps-assignment-creator | 4 | | no remote | everything |
| agent-eval-experiment | 3 | | private | 19 commits, 1 modified, 11 untracked |
| slay-the-spire-advisor | 2 | 14 | no remote | everything; 23G ignored |

Inactive with no remote: ai-sandbox, godot-test, loop-trial, next-model-proof, assistant-agent, badminton_simulator, base-context-cleanup, curling_simulator, evaluator-building, guardrail-builder, helper-agent-building, llc-advisor, open-picture-editor, planner-building, report-writer-agent-improver, run-agent-skill-improver, substitute_teacher_simulator, worker-building, workout-visualizer.

## Fit for a Mac
- deadlock-street-brawl-mod: install step targets the Windows game folder; code work only.
- terminal-pet: Rust, no PC paths in tracked files.
- rag-investigation: 67 tracked files name PC paths.
- slay-the-spire-advisor: dotnet core and tests; live mod is Windows-only.
- security-investigations: about this Windows PC.

## PC-only material
- ~/.claude: settings.json (model `fable` vs repo `sonnet`, modelSettings, 2 allow rules with PC paths, PostToolUse hook, env; `cleanupPeriodDays` unset), claude-config.json, run-agent/ (no job waiting), skills/synced 11M, plugins 39M, projects/ session logs 3.0G.
- Memory folders (named after each clone's full path): claude-config 4 files, NISAR-projects 14, agent-eval-experiment 3, ai-sandbox 3, archeaology-site-explorer 3, deadlock-optimal-build-finder 4, deadlock-street-brawl-helper 2, pogo-gbl-team-generator 4, wordbound-crescendo 4.
- plans/ folders (git-ignored): the .md files of the 8 main projects compress to about 2.6 MB; all projects' plans/research is 306 files, 2.2 MB.
- ~/.local/share/research-catalog/notes.tsv 20K.
- CLAUDE.local.md is a link to wsl/CLAUDE.local.md; no macOS CLAUDE.local.md exists and the installer links it on WSL only (install/links.sh:316-323).
- Credentials: claude-config needs only `claude` and `gh` logins. Elsewhere (names only, inactive folders): EARTHDATA_USERNAME/EARTHDATA_PASSWORD and ~/.netrc (nisar-archaeology, NISAR-projects/nisar-amazon); VERCEL_OIDC_TOKEN (archeaology-site-explorer).

## MCP servers on a fresh Mac (by reading, not run)
- run-agent: tracked code, starts through `uv`, needs no git-ignored file.
- research-catalog: starts, but reads `<projects>/*/plans/research/*.md`; answers "the catalog is empty" until those are copied. Needs ~/.claude/claude-config.json and a signed-in `claude` (planner-mcp/catalog.py:41-46, :132-140, :420).

## Since the 2026-11-19 handoff
- Branch `mac-handoff` was deleted from GitHub on 2026-11-23 7:54 PM ET; MAC-SETUP.md steps 10–12 fail. Commit 085954c is still returned by GitHub's API by id, so the old plans stayed readable.
- CI now runs on every push, so macOS can be proven before a release. MAC-SETUP step 9's test counts are old (72 tests, `test/run`). plans/HANDOFF.md is about v1.2.1.
- An older file names `/Users/jaxon/Files/2026/...`, so an earlier Mac setup may have used `~/Files`; the folder sets install.sh `--projects` and the memory folder names.

## Ways to carry plans/ text
| Way | Cost | Risk |
|---|---|---|
| One private repo with `<project>/plans/**/*.md` plus memory | new repo, a copy step each way | copies drift unless synced before leaving and on return |
| Tarball by cloud drive or USB | least setup | one-way |
| Release asset on claude-config | one command | public |
| Branch in claude-config (November) | scripted | public, readable after deletion |
| Tracking part of plans/ | .gitignore edits | public, permanent |

A pattern scan of every plans/ .md matched 0 secrets; logs, scripts and images were not scanned. Plans quote the user's messages; security-investigations describes this PC's defences. Recommended: the private repo.

## Unverified
- install, iTerm2 profile, Firefox tools and scheduled runs on the user's own Mac (no Mac reachable; macos-15 CI is the nearest evidence).
- Whether active projects other than claude-config build or pass tests on macOS.
