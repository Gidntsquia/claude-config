# Code tour: the cleanup of claude-config (2026-12-19)

Compared: commit `2582952` (then) and `main` after part 10 (now). A program that was split kept its old path as a short entry file.

## Folders

| Then | Now |
|---|---|
| `bin/`: user tools, release scripts and an archive | `bin/` user tools only; `scripts/` and `scripts/release/` what only maintainers run |
| `wsl/`: install files mixed with tmux and starship settings | `wsl/` WSL only; `terminal/` tmux and starship |
| `install.sh`, one file | `install.sh` and `install/` (links, settings, checks, `config.py`) |
| `assistant/mcp/server.py`, 3,797 lines | 7 tools in `server.py`, one module a job beside it |
| `skills/autopilot/scripts/autopilot.py`, 2,726 lines | entry file and `autopilot_lib/` |
| `skills/judge-loop/scripts/judge-loop.py`, 1,327 lines | entry file and `judged_loop/` |
| `agents/evals/report-writer/check.py`, 2,643 lines | entry file and `checks/` |
| `test/run`, one file of five jobs | `test/run` and `test/runner/` |

## Before and after

**Part 2, the assistant: what it says after a launch** (`server.py:2423`, now `launching.py`, `_say`)

```python
say += (" in a new window below yours" if win_info.get("placed")
        else f" in a new terminal window that was not placed below yours ({win_info.get('note') or 'not placed'})" if win_info.get("opened")
        else f" in a new session that is not on screen ({win_info.get('note') or 'no window opened'})")
```
```python
if started.new_session and terminal["placed"]:
    running += " in a new window below yours"
elif started.new_session and terminal["opened"]:
    why = terminal["note"] or "not placed"
    running += f" in a new terminal window that was not placed below yours ({why})"
elif started.new_session:
    running += f" in a new session that is not on screen ({terminal['note'] or 'no window opened'})"
```

**Part 3, autopilot: reading a file** (now `autopilot_lib/files.py`). Before, a file it was not allowed to read counted as empty.

```python
except OSError:
    return default
```
```python
except (FileNotFoundError, NotADirectoryError):
    return default
```

**Part 4, the report writer: a report's lines become blocks** (`build.py:376`, now `blocks.py`)

```python
elif s.startswith("## "):
    flush(); blocks.append(("h2", s[3:].strip()))
elif s.startswith("~ "):  # nine such branches in all
    flush(); blocks.append(("who", s[2:].strip()))
```
```python
for start, kind in LINE_STARTS:
    if line.startswith(start):
        return Block(kind, line[len(start) :].strip())
```

**Part 5, run-agent: the helpers of its two scripts** (`run-agent.sh:87-125` and `runner.sh:26-60`, now `common.sh`)

```bash
real() { … }; inside() { … }; fmt() { … }; tm_guard() { … }   # typed out in both files
```
```bash
. "$HERE/common.sh"   # in both; each function stands there once
```

## Deleted

- `bin/archive/windows-sandbox/`, `docs/test-speed.md` and its four pictures, `bin/release/speed-screens`, `bin/release/session-waits`.
- `local-tools/wsl/open-streak.sh`, `me-two-test.sh`, `flash-test.sh`: window tests run by hand.
- 23 judge-loop fixtures, the report writer's second golden report with the two scripts that made such reports, 6 pictures of a case that are copies, and 5 more fixtures.
- In the files that stay: commands, switches and fallbacks nothing called, and the history told in comments.

## Bugs fixed

Each is a commit of its own that names the input showing it (`git log 2582952..`). The ones you could have met:

- Assistant: moving or closing a window's only agent could close the next window too (`f859783`, `8b715be`); a worker's note `not yet verified` counted as met (`5d09bed`).
- Autopilot: the pictures of criterion c1 were also those of c10 (`17a4652`). Judge loop: a candidate whose commit failed lost its work (`eae4fa9`).
- Report writer: a bad ledger line was dropped and the file written back without it (`786508b`); text with an `&` was escaped twice (`188e19e`, `7cca3a4`).
- run-agent: `at 12`, `noon tomorrow`, `9pm ET` and `this week` were misread or crashed (`78cfd5a`, `c8658db`, `5d64857`, `c304c97`).
- Window tools: a `|` in a title or address ended the field (`9d115d7`); closing `item-1` closed `item-12` (`36b4fcd`).
- Installer: `--settings replace` lost your plugin folders (`356abc1`); `--check` stopped at a broken settings.json (`62463d8`).
- Weekly roundup: commits of the window's first morning were not counted (`25dd972`). Restore: a pane tmux could not make shifted the others (`d5d21f7`); lines could be typed into a session made after the plan (`99bf5c2`).

## What the fresh readers found

Every part from 2 on was read by a new Claude session that did not know of the work, with three planted faults in its copy; a read that missed one did not count and was done again. Plants, the reader's lines and every finding: `plans/code-read.md`.

| Part | Findings fixed | Left, with the reason |
|---|---|---|
| 2 assistant, helper, planner servers | 47 | 15 |
| 3 autopilot, judge loop | 18 | 0 |
| 4 report writer | 18 | 7 |
| 5 run-agent | 35 | 19 |
| 6 local tools | 20 | 2 |
| 6b Windows window control | 6 | 4 |
| 7 installer, status line | 19 | 0 |
| 8 weekly roundup | 10 | 8 |
| 9 restore-sessions, test-speedup | 15 | 2 |
| 10 tests | 33 | 1 |

## Lines

| Code | Then | Now |
|---|---|---|
| Files | 158 | 319 |
| Product code, lines | 25,183 | 34,198 |
| Test code, lines | 3,778 | 4,800 |
| Product lines over 120 characters | 1,677 | 395 |
| Largest file, lines | 3,797 | 526 |

No Markdown, `hooks/usage-guard/` or archive. The code is longer, not shorter: one statement a line and wrapped lines cost more than the deletions saved.

## Where project names remain

- Recorded data: `skills/restore-sessions/evals/` (saved sessions), `agents/report-writer/cases/`, `agents/evals/report-writer/`.
- Your own settings of a skill: `skills/weekly-roundup/project_colors.json` and `people_and_folders.json`.
- Installed text models read: `agents/USAGE.txt`, `assistant/assistant.md`, three tool texts in `assistant/mcp/`, the `SKILL.md` of weekly-roundup and restore-sessions, `skills/write-readme/references/style.md`.
- Names that are paths or programs: `terminal-pet`, `~/.cache/assistant-agent/`, weekly-roundup's `--include-ai-sandbox`.
- `hooks/usage-guard/` (not edited), and the check in `test/agents.bats` that looks for two names.
