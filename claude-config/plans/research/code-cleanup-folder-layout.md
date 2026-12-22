# Where other projects keep each part of a Claude Code setup repo, and which folders of this one move
Answers: how Anthropic's plugin layout and well-used Claude Code setup and dotfiles repos lay out agents, skills, hooks, MCP servers, scripts, tests and terminal files; which folders of claude-config differ; the target tree; which moves are worth it, what each breaks, which links dangle until install.sh runs; whether python3 -I finds sibling modules.

Found 2026-12-19, 1:00-1:04 PM ET, at commit 2582952, by a researcher, read only. Line counts are of .py .sh .bash .bats .js .mjs .ps1 files and scripts with a `#!` line.

## What is at the top level now

| Entry | What it is | Files / code lines | Installed into ~/.claude (install.sh line) |
|---|---|---|---|
| agents/ | agent files, report writer, its checks | 76 / 4,316 | one folder link (:522); else one link per agent (:527) plus report-writer and evals (:537) |
| skills/ | 11 skills | 71 / 11,050 | one link per skill (:544); run-agent's MCP server is registered in ~/.claude.json (:633) |
| hooks/ | usage guard | 13 / 2,869 | yes (:624); `guard` to ~/.local/bin (:625) |
| local-tools/ | evaluator tools by OS | 30 / 3,020 | one link per file (:733) |
| statusline.sh, CLAUDE.md | status line, global file | 1 / 553, 1 / 0 | yes (:594, :558) |
| settings.json | settings source | 1 / 0 | a merged copy (:582) |
| mods/ | defer-artifact plugin | 5 / 9 | its absolute path is written into the installed settings.json (:217-242) |
| wsl/ | tmux, starship, WSL notes, volume pin | 6 / 88 | CLAUDE.local.md (:740); outside ~/.claude: ~/.tmux.conf (:648), starship.toml (:653), systemd unit (:689), the .ps1 copied (:683) |
| bin/ | two commands, install helpers, release tools, archive | 15 / 1,204 | run-agent (:621) and tmux-quad (:643), to ~/.local/bin |
| iterm2/ | Mac terminal profile | 2 / 0 | iTerm2's own folder (:696) |
| assistant/ | assistant agent, server, guard | 3 / 3,987 | no; three links in the assistant-agent project |
| planner-mcp/, helper-mcp/ | research pick server; wiki server and two wiki checks | 2 / 534, 3 / 200 | no; reached by path from agents/planner.md:13 and agents/helper.md:16 |
| test/, docs/, examples/, .github/ | tests, guides, sample project, CI | 98 / 3,246, 8, 22, 4 / 57 | no |

settings.json names one repo path, `~/files/claude-config/skills/run-agent/scripts/` (:9, :11); no move below touches a path it names.

## What others do

| Source | Top level, shortened |
|---|---|
| Anthropic's plugin layout, https://code.claude.com/docs/en/plugins-reference | skills/ commands/ agents/ hooks/ bin/ (commands on PATH) scripts/ (what hooks call) .mcp.json |
| https://github.com/anthropics/claude-code | .claude/ .github/ examples/ mods/ plugins/ scripts/ Script/ |
| https://github.com/anthropics/skills | skills/ spec/ template/ |
| https://github.com/obra/superpowers | assets/ docs/ hooks/ scripts/ skills/ tests/ |
| https://github.com/affaan-m/everything-claude-code | agents/ commands/ docs/ examples/ hooks/ mcp-configs/ scripts/ tests/ install.sh |
| https://github.com/wshobson/agents | docs/ evals/ plugins/ tools/ ARCHITECTURE.md |
| https://github.com/trailofbits/claude-code-config | commands/ hooks/ rules/ scripts/ settings.json |
| https://github.com/feiskyer/claude-code-settings | agents/ plugins/ scripts/ skills/ settings.json status-line.sh |
| https://github.com/citypaul/.dotfiles (stow) | claude/.claude/ docs/ evals/ test/ tmux/ zsh/ install.sh |
| https://github.com/denolfe/dotfiles (dotbot) | agents/ claude/ skills/ scripts/ tmux/ macos/ linux/ install |
| https://github.com/steipete/agent-scripts | docs/ hooks/ release/ scripts/ skills/ |

Already matching here: agents, skills, hooks, mods, examples, docs, settings.json and status line at the root, skill scripts and evals inside the skill. Differing: `bin/` mixes commands with maintainer scripts (others: `scripts/` or `tools/`); `test/quick` and `test/machine` name a retired speed split; tmux.conf and starship.toml sit in `wsl/` though Macs link them too (others: one folder per terminal tool); two loose MCP server folders (no repo looked at has a shared folder for server code; plugins keep it beside their owner); `agents/evals/` (others: one `evals/`), though its check.py is a run-time gate and no eval.

## Then and now

| Then | Now | Changes with it |
|---|---|---|
| bin/archive/, docs/test-speed.md, docs/test-speed/ | deleted | ARCHITECTURE.md's "Retired tools" row, usage-guard-cases.bats:2 |
| test/quick/{statusline,hooks-missing}.bats, test/machine/usage-guard-cases.bats | test/, same file names | `load ../helpers/common` to `load helpers/common` in 3 files; test/run:97; AGENTS.md:10, :16; comments in common.bash:39, suite.sh:8, mcp-stub, usage-guard-cases.bats:2-4 |
| bin/release/ | scripts/release/ | about 21 lines, fewer once session-waits and speed-screens are gone; 2 in install.yml; test/systems.bats; same depth, so `../..` holds |
| bin/find-personal-paths.sh, bin/merge-settings.py | scripts/ | 6 lines each: install.sh:356, :582, test/agents.bats, test/install.bats, ARCHITECTURE.md |
| wsl/tmux.conf, wsl/starship.toml | terminal/ | install.sh:648, :653, ARCHITECTURE.md; no test names them |
| planner-mcp/ | mcp-servers/planner/ | agents/planner.md:13, test/agents.bats:41, AGENTS.md, ARCHITECTURE.md |
| helper-mcp/ | mcp-servers/helper/ | agents/helper.md:16, test/agents.bats:25, :41, :166-182, test/helpers/stories.bash:21, 2 wiki lines; one folder deeper: server.py:22, check-wiki-quotes:6, stamp-wiki:5; outside: helper-agent-building/demo/staleness.sh:29, :40, :46 |
| every other top-level entry | stays | |

```
claude-config/
  agents/                  *.md USAGE.txt report-writer/ evals/report-writer/
  skills/<name>/           SKILL.md scripts/ evals/ (run-agent also mcp/)
  hooks/usage-guard/
  mods/defer-artifact/
  mcp-servers/             planner/ (server.py catalog.py)  helper/ (server.py stamp-wiki check-wiki-quotes)
  assistant/               assistant.md mcp/ hooks/
  local-tools/             common/ wsl/ macos/
  bin/                     run-agent tmux-quad resolve-kept-edits.py
  scripts/                 find-personal-paths.sh merge-settings.py release/
  terminal/                tmux.conf starship.toml
  wsl/                     CLAUDE.local.md terminal-volume.* wt-profile.py
  iterm2/
  test/                    run ceiling.txt *.bats helpers/ fixtures/
  docs/                    agent-style.md ai-tells.md report-style.md
  examples/first-project/
  install.sh statusline.sh settings.json CLAUDE.md and the record files
```

## Which moves are worth it, in order

1. Delete bin/archive and docs/test-speed*. 2. test/quick and test/machine into test/ (about 10 live lines; test names stay, so they count as added 0). 3. Maintainer scripts to scripts/ (about 30 lines, nothing installed). 4. tmux.conf and starship.toml to terminal/. 5. planner-mcp and helper-mcp to mcp-servers/: the researcher calls it optional (tidier, weak precedent, about 20 lines).

Moves 1-3 and 5 leave no installed link dangling; a planner or helper session open during move 5 cannot restart its server until it is started again. Move 4 dangles ~/.tmux.conf and ~/.config/starship.toml until install.sh runs. No gap: commit A adds terminal/ and points install.sh at it with the wsl/ originals kept; merge, `./install.sh`, `./install.sh --check`; commit B deletes the originals. None of the moves needs an edit of the user's own.

Not worth it, with the reason:

- `bin/resolve-kept-edits.py`: users follow UPDATING.md from GitHub main while merging a release tag, and its steps 6 and 7 name this path.
- `agents/evals/report-writer`: agent-eval-experiment and assistant-agent name check.py by repo path; the agent reads the ledger and the golden report there; find-personal-paths.sh exempts that folder.
- `local-tools/{common,wsl,macos}`: at least 8 scripts of rag-investigation name local-tools/common, and every tool link would dangle.
- `assistant/`: three links in assistant-agent; inside agents/ Claude Code would load the assistant everywhere (https://code.claude.com/docs/en/sub-agents).
- `iterm2/`, the rest of `wsl/`: UPDATING.md:52-57 and test/iterm2.bats pin the first; a systemd unit links into the second.
- `mods/`: its absolute path is in the installed settings.json.
- `test/` to `tests/`: `test/run` is a command the user and the agents type.
- Everything under one `claude/` folder (stow style): every link dangles, and the guard pins agents/worker.md and hooks/usage-guard/.

## python3 -I and sibling modules

Under `python3 -I` the script's own folder is not on `sys.path` (tried on Python 3.12.14: `No module named 'sibmod'`; https://docs.python.org/3/using/cmdline.html), so check.py and build.py each need `sys.path.insert(0, <folder of realpath(__file__)>)` before importing their modules.

## Unverified

That no project outside the ones searched names a moved path: the wide grep over /home/jaxon/files timed out at 60 s; agent-eval-experiment, rag-investigation/trial, deadlock-street-brawl-mod/scripts, security-investigations/box, helper-agent-building/demo, video-editor, godot-test and assistant-agent were searched.
