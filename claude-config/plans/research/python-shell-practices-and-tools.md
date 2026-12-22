# Python and Bash best practices from primary sources, and what ruff, shellcheck and shfmt report here
Answers: which Python and shell best practices come from Google's style guides, PEP 8 and PEP 257, which of them fit command-line scripts in this repo, how to split a 3,000-line script without an install change, which ruff, shellcheck and shfmt settings to use, what they report here and what they cost per run.

Found 2026-12-19, 12:30-12:33 ET, by a researcher. Counts cover 36 Python files (18,897 lines) and 80 shell files (6,842 lines).

## The rules that fit, with sources

1. One statement per line. https://google.github.io/styleguide/pyguide.html
2. Functions do one thing; over about 40 lines, consider a split ("no hard limit", 3.18). Same page
3. Comments say why, not what; correct or delete stale ones. https://google.github.io/eng-practices/review/reviewer/looking-for.html
4. Build only what is needed now; generic code for a guessed future is over-engineering. Same page
5. Catch specific exceptions around the smallest `try`; a broad catch must record the error. https://peps.python.org/pep-0008/
6. No mutable module state unless the reason is written beside it (Google 2.5).
7. `subprocess.run()` with `check=` stated each time. https://docs.python.org/3/library/subprocess.html
8. Open files in a `with`.
9. Script logic in `main()`, nothing at import. https://docs.python.org/3/library/__main__.html
10. A script's docstring is its usage text. https://peps.python.org/pep-0257/
11. Messages and errors to stderr, non-zero exit on failure. https://clig.dev/
12. Shell: quote expansions, `local` variables, declaration and `$(...)` assignment apart, `main "$@"` at the bottom. https://google.github.io/styleguide/shellguide.html
13. Shell that handles data or has real control flow belongs in Python (Google: over 100 lines). Same page
14. Refactor in commits apart from behaviour changes, with tests covering the code first. https://google.github.io/eng-practices/review/developer/small-cls.html
15. Let a formatter settle layout. https://docs.astral.sh/ruff/formatter/

Not mechanically: rewriting every shell file over 100 lines (install.sh and run-agent.sh mostly call other tools); 79/80 columns (the code is written to 120); imports at the top (autopilot.py delays rare ones for start time); `set -e` everywhere (https://mywiki.wooledge.org/BashFAQ/105); a docstring on every function; `check=True` on all 62 `subprocess.run` calls (write `check=False` where the code is read); narrowing every broad catch (some are isolation points in servers); magic numbers, exception messages and complexity counts (judgement, not faults).

## Measured here

- 76 of 885 Python functions are over 40 lines, 12 over 100: `assistant_layout` 384 (assistant/mcp/server.py), `report` 275 (gather_data.py), `assistant_launch` 262 (server.py). 471 functions have no docstring.
- ruff, top counts: E501 837, E702 271, PLR2004 196, FURB167 196, TRY003 102, E701 101, C901 95, SIM115 95, PLR0912 70, PLW1510 62, UP031 50, E741 46, PLR0915 37, PERF401 28, I001 24, SIM105 19, E401 17, B007 14, ARG001 12, E731 9, BLE001 8, S110 8; likely real: B023 6, B904 6, F401 3, B006 2 (check.py:201, build.py:188).
- One-line statements sit in parse.py 119, phone-bidi.py 65, md2html.py 48, launch.py 29, termpage.py 27, evshow_watch.py 27.
- `ruff format` at 120: 594 hunks, all 36 files, 18,897 lines become 22,960 (+21%); at 100: 24,973. It clears every E701/E702; 376 lines still exceed 120.
- shellcheck: 128 findings, 0 errors, 65 warnings, 63 notes (SC2034 25, SC2016 23, SC1091 15, SC2088 7, SC2001 7, SC2337 6, SC2015 6), so today's `--severity=error` gate catches nothing.
- shfmt `-i 2 -ci`: 229 hunks, +3,593/-1,651 lines.
- Floors: pyproject `>=3.9`; autopilot.py's docstring says 3.8+ and trust.py `>=3.8` (pick 3.9); `>=3.12` in the six PEP 723 server files. Bash 3.2 on macOS. Unverified: the Python version of macOS `/usr/bin/python3`.
- Not below 3.10: `match`, run-time `X | Y`, `zip(strict=)`, `dataclass(slots=True)`. Not in bash 3.2: associative arrays, `mapfile`, `${x,,}`, `${x@Q}`, `local -n`, `|&`, negative indexes; an empty array under `set -u` needs `${a[@]+"${a[@]}"}`.

## Splitting a 2,000-3,800 line program

Measured on a copy of autopilot.py (2,726 lines), median of 10-20 runs; bare python 28 ms. https://docs.python.org/3/tutorial/modules.html

| Way | Start |
|---|---|
| One big file run directly (recompiled each start) | 130-142 ms |
| **Thin script plus sibling modules (recommended)** | 54-63 ms (144 ms uncompiled) |
| Package folder with `__main__.py` | 58 ms |
| `uv run --script` (PEP 723), imports siblings too | 70-82 ms |

- Works through a file symlink: Python puts the script's real folder on `sys.path`. Never name a sibling after a standard-library module.
- autopilot.sh already imports autopilot.py, so splitting it buys readability, not speed; assistant/mcp/server.py is started directly, so it should start faster too (not measured).
- On Windows install.sh copies files one by one, so new siblings of scripts installed singly must be on its list.

## Formatter and linter set-up

- ruff.toml: `line-length = 120`, `target-version = "py39"`, `preview = true`, `required-version = ">=0.17.8,<0.18"`; lint `explicit-preview-rules = true`, `select = ["E4","E7","E9","F","I","B","BLE","C4","PIE","PLW","PLW1514","S110","S112","SIM","UP","RUF100"]`, `ignore = ["SIM105","SIM108","SIM905","UP031","PLW2901","PLW0603"]`; py312 for the six server files; `[format] preview = false`; exclude hooks/usage-guard and test/fixtures. 713 findings now, 288 after the formatter and safe fixes (SIM115 95, PLW1510 62, E741 46, B007 14, E731 10, then 61 in small groups).
- .shellcheckrc: `source-path=SCRIPTDIR`, `external-sources=true`; fix the 65 warnings, then raise the gate to `--severity=warning`. shfmt: `-i 2 -ci -sr`, one commit. Bulk-format commits go in `.git-blame-ignore-revs`.
- Cost per run: ruff check 0.07 s, ruff format check 0.16 s, shfmt 0.09 s, shellcheck 13-16 s over all files (install.sh alone 2 s).
- Versions, all run here through uvx and none on PATH: ruff 0.17.8, shellcheck 0.12.0 (PyPI shellcheck-py 0.12.0.1), shfmt 3.15.0 (PyPI shfmt-py 4.3.0). So `test/run` on this machine skips its shellcheck and ruff steps today.
- Where to enforce: everything in test/run adds about half of today's 27 s; CI only shows faults late; **ruff check and format check in test/run, shellcheck there only on shell files changed since origin/main, all files in CI (recommended)**: about 0.3 s plus 1-2 s per changed large script; a pre-commit hook is one more install and blocks commits.
