# Showing files without VS Code: what the logs, the repos and the machine show

Researcher reports, 2026-11-18 00:58–01:00 ET. Read-only: no window was launched, nothing installed.

## Viewer options
- Installed, WSL: `markdown-it` (markdown-it-py 3.0.0), `less`, `node` v24.20.0, `bun`. Missing: `glow`, `bat`/`batcat`, `mdcat`, `pandoc`, `cmark`, `grip`, `nvim`, Python `markdown`, Python `pygments`.
- Installed, Windows: Firefox 160.0, Edge 152.0.4191.53, Windows Terminal 1.25.3131.0. Missing: Notepad with markdown view, Notepad++, Obsidian, Typora, MarkText, PowerToys. No Firefox markdown extension in any profile.
- Compared: (1) md2html.py to a self-contained HTML page in Firefox: nothing to install, reuses the hidden-open path that passed 10/10, `<title>` carries the token, renders tables and code, updates only on rebuild. (2) Firefox extension: none installed, `file://` needs extra setup. (3) Terminal renderer: all need installing. (4) Light editors: none installed. (5) Edge: adds nothing.
- The user chose (1), with md2html.py as the renderer.
- Non-markdown text: without Pygments a stdlib converter gives an HTML-escaped monospace `<pre>` with line numbers and no syntax colour; multi-MB files need a cap (last N lines) to keep Firefox fast.

## Where VS Code is named
- `~/files/claude-config/agents/evaluator.md` (211 lines): 87–88 routing rule ("`.md`, logs, text and source open in VS Code"); 89 "never bare … `code`"; 92 "VS Code new window: `win-app.sh --hidden --title "<file name>" code -n "<path>"`"; 97 `VS Code update pending, restart VS Code`. Related: 55 "Open the rendered page, never raw markup"; 130–131 phone path `md <file>` / `text <file> [A-B]`. Uncommitted changes on lines 6 and 49–50 (run-agent MCP) are unrelated.
- `wsl/local-tools/win-app.sh` (96 lines): accepts `firefox|code|wt`, other apps exit 2 (2, 33–38); exe lookup 36; Code.exe block 55–80 (own profile, `window.title` at 74, forced `-n` at 79); `EVSHOW_CODE_REGION` 92; Firefox path-to-`file:///` 81–82.
- `wsl/local-tools/winctl.ps1`: 133 (`old_Code.exe`), 234–236 (generic titles `Visual Studio Code`, `Code`), 406–408 (`code` → process `Code`), 421, 430–431. Load is detected when the window title contains `--title` (184).
- `wsl/local-tools/open-streak.sh`: 2, 3, 12, 21 (default apps `firefox code`), 36, 63. `flash-test.sh`: 2, 14, 21, 72. `evshow.sh`: none.
- `wsl/local-tools/md2html.py` (82 lines, stdlib only; `~/.claude/local-tools/md2html.py` links to it): `python3 md2html.py [src]`, stdin without an argument; writes an HTML body to stdout, no `<title>`, no file. Supports headings, nested lists, tables, ``` fences, quotes, rules, bold, em, code, links, images, strikethrough. Only caller: `phone-shot.sh:27`, whose `wrap()` adds the `<title>` (18–19).
- `wiki/Workflow.md:96`: table row for `not hidden: VS Code update pending, restart VS Code`.
- `~/.claude/CLAUDE.local.md`: line 5 ("`.md`, logs, text and source open in VS Code"), line 9 ("WSL VS Code: `win-app.sh code "<path>"`"). No other agent file under `~/files/claude-config/agents/` names VS Code.
- Harness `~/files/agent-eval-experiment/evaluator`: both cases list `items: a.html, b.html, note.md` (case.json line 5); fixtures' `plans/WORKER_NOTES.md:8` says "`{REPO}/note.md`, open in VS Code (`-n`)"; `checks.py:225,234`; `lib.py:22,356,375-376,397,464` (helper check 6a "Firefox page, VS Code .md and terminal"); `test_checks.py:125,143`; `evaluator_eval.py:75`; `README.md:4`; `variants/*.md`.
- claude-config HEAD 751a899 (2026-11-17 14:19 ET), even with origin/main; installed helpers byte-identical to the repo.

## Session logs
- worker-building session 8d9f3a44, 2026-11-17 15:07 ET: `win-app.sh code ".../worker/results/finish5/c18-stop-point.md"` returned `not hidden: a full-screen game is running`, rc=3; nothing opened. This is the example the user meant. The game guard refuses Firefox opens too.
- Since 2026-11-15, all projects: `not hidden: title not loaded within Ns` 7 times, each wanting a `.md`/`.txt` editor title; `not found: 2 windows hold 'ev-N'` 2; game refusal 1. Before that: 21 VS Code timeouts tied to an unfinished update (`open-failures.md`, "Root causes").
- Time to a visible frame: VS Code 375–984 ms, Firefox 453–782 ms. The cost is the 20–30 s timeouts, which Firefox did not have. `elapsed (answer -> shown)` ranged 1.01–13.48 s, not split by app.
- Both eval cases passed 3/3 on 2026-11-17 13:22 ET (`plans/ev-checks-1102219662.out`), which closes the last eval's R13.
- Not settled: what Firefox does with a raw `file:///` `.md`/`.log`/`.jsonl` (no handler entry, no registry content type). No requirement rests on it: every file is converted to HTML first.
