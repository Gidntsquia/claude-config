# Code audit: the assistant, helper, planner and run-agent MCP servers and the assistant's guard
Answers: where assistant/mcp/server.py (3,797 lines) and the other MCP servers have bugs, dead code, duplicates, giant functions and waste; how to split server.py into sibling modules with no import cycle; how each server starts; which tool names, fields, files and lines must not change.

Found 2026-12-19, 12:33 ET, by a researcher, by a full read, ruff and an `ast` script; only the helper path check was run. S = `assistant/mcp/server.py`. Fault letters as in code-audit-shell-scripts.md.

## How each server starts

- assistant: `uv run --script` on `mcp/server.py` beside the real folder of `assistant.md`; its guard `/hooks/guard.py` the same way, on PreToolUse for Bash, send, layout, launch. helper and planner: the same form from `helper.md` and `planner.md`. run-agent: its own shebang, registered by `claude mcp add` (install.sh:315-320). All have a PEP 723 header, `>=3.12`, `mcp>=1.2,<2`; catalog.py's list is empty.
- Siblings can be imported as they start now (the real folder is `sys.path[0]`; planner-mcp already does `import catalog`). Traps: S:61 puts run-agent's scripts folder first, so no sibling may be named `launch`, `parse`, `jobs`, `proc`, `startdir`, `trust` or `mcp`; guard.py:34-38 loads server.py by file path, so it must add `../mcp` to `sys.path`; test/agents.bats:169 copies only `helper-mcp/server.py` and `stamp-wiki`, so a new helper sibling is copied there too.

## Bugs (J), by reading

1. S:306-322: a background colour such as `48;2;r;g;b` is read as "dim", so text typed after ❯ on it is dropped as a ghost.
2. S:2222-2227: launch creates the folder and runs `git init` before the "not inside tmux" refusal at 2263; schedule does the same at 3607 before a bad `at` is refused at 3617.
3. S:1353 `tn >= tp` against 1207 `tn > tp`: with equal times the stage is "worked" but the next agent is "worker".
4. S:3747: assistant_jobs says readOnlyHint=True but can cancel a job.
5. S:3490: a retile dry run with busy panes asks for force instead of showing the plan.
6. helper-mcp/server.py:35-41: `wiki_read("../agents/worker")` returns a file outside the wiki, and so does an absolute path (the check was replayed on scratch files). Fix: accept a name only when it equals the stem of a page in `_pages()`. Also `wiki_search("")` matches every line.
7. stamp-wiki:12 leaves Workflow.md with mode 0600; line 14 drops the final newline.
8. check-wiki-quotes:24: KeyError when a section names e.g. `agents/helper.md`.
9. guard.py: an unexpected error exits 1, which does not block the call.
10. Windows: `%-I` (S:120, 1090, 2167, 3645, 3736), `os.killpg` (catalog.py:272), no encoding (catalog.py:180, 220).

## Dead code (F)

`_do_moves` S:3138, `plan_fill` S:3130; the retry loop in `_check_free` S:1826 never repeats (`_free_for` always returns False second); always-true conditions S:392, S:3062; unused parameters guard.py:105 `data`, S:2633 `force`, S:3004 `session` (S:1439 `self` is tool API: keep); `--classify` and `--usage` (S:3785-3796), `_test_fail`, `_test_hook` (S:1861-1885) are used by nothing in this repo. Keep `--classify` until the split is checked.

## The other faults

- **A** Text about another repo: S:8-11, S:92, S:3211. Rule tags defined nowhere ("R1", "R5", "R16"), about 18 lines. History: S:683, S:3130, planner-mcp/server.py:45-47, catalog.py:47-74. Walls: guard.py:6-23, skills/run-agent/mcp/server.py:6-16. Reasons to keep: S:161, 2387, 2626, 2646, 2936, 2972, 3156-3158, 3685. Tool docstrings and `Field` descriptions are text the model reads: changing them changes behaviour.
- **B** 17 functions over 40 lines in S, longest: assistant_layout 3172 (386), assistant_launch 2176 (264), classify 495 (143), assistant_send 1435 (123), answer_dialog 1558 (81), assistant_schedule 3584 (71), read_menu 360 (69), _project_step 1212 (69). Nesting over 3 in 14 functions, worst latest_transcript 2123 (7).
- **C** 278 lines of S over 120 characters, 61 over 200; 11 nested conditional expressions (worst S:2423); a 20-name tuple unpack S:697.
- **D** `native()` S:34 = catalog.py:95; projects root S:69 = catalog.py:116 (leave both: the two folders start separately); parent claude environment S:123 = skills/run-agent/mcp/server.py:42 (belongs in run-agent's launch.py); wait until idle-bash S:2809, 2844, 3341; launches.tsv parsing S:1178, 1964, 1994; ghost block S:297 = 325; `/exit` typing S:2654 = 3324; plan-file stage S:1198 and 1349; agent-file map helper-mcp/server.py:25, check-wiki-quotes:8, stamp-wiki:9.
- **E** 8 `except Exception` in S (115, 132, 1091, 1155, 3617, 3647, 3713, 3772; 3617 re-raises with a message and can stay); helper-mcp/server.py:53, 67 turn a git failure into "unknown" or "not dirty"; S:115, 1091 fall back to local time while the output says ET; 17 `open()` without `with` in S.
- **G** `/proc` is scanned once per pane (S:184); `list_panes` inside loops (S:2813, 2845, 3342, 3533); `_pane_by_id` lists all panes to find one; `_repos()` per pane (S:1338); python started for `jobs.py list` though `jobs` is imported (S:3776); for send and layout the guard loads all of server.py, and importing FastMCP alone took 1.9-2.2 s here (3 runs).
- **I** 7 module globals changed by functions (S:155, 755, 1888, 2778, 2821, 2822, 3001); work at import S:30, 59-98.

## The split of server.py

Siblings in `assistant/mcp/`, imported plainly. Checked with a script over every name reference: no import cycle. Line counts cover definitions only.

| File | Lines | Holds | Imports |
|---|---|---|---|
| settings.py | 76 | native, slashed, _home, _files_root, _flag, small helpers; the one `sys.path` edit | run-agent's launch, parse, jobs |
| clock.py | 21 | now_et, _fmt_ts, _fmt_day_et | |
| screen.py | 411 | strip_ansi, drop_ghost, read_menu, classify and friends: text in, dict out | settings |
| tmux.py | 184 | tm, in_tmux, _proc_tree, _pane_rows, type_into, _self_pane and friends | settings, screen |
| panes.py | 233 | claude_sessions, assign_names, list_panes, _find_pane and friends | settings, tmux, screen |
| launches.py | 144 | launches.tsv, _agent_model, latest_transcript | settings, clock |
| projects.py | 295 | stage and next step per project, resolve_project, duplicates | settings, tmux, panes, launches |
| models.py | 198 | the 13 pydantic classes | settings |
| terminal.py | 86 | open_terminal_below and friends | settings, tmux |
| quarters.py | ~350 | place_pane, ensure_quarters, plan_retile, tidy_window and friends | settings, tmux, panes, projects, terminal, models |
| closing.py | 146 | graceful_close, takeover, _loss | settings, tmux, panes, projects |
| dialogs.py | 155 | answer_dialog, pretrust, answer_dialogs | settings, tmux, screen, panes |
| launching.py, sending.py, layout.py, scheduling.py | 1,031 together | the tools' bodies; layout.py one function per action (close, swap, move, tidy, retile) | the above |
| server.py | | FastMCP, the seven decorated signatures with docstrings, `mcp.run` | |

Changing globals are read as `module.NAME`; better, LOSSES, LAST_TOOK, LAST_TAKEN, NEW_SESSIONS become return values. guard.py then imports only `tmux` and `panes`, its dependency list becomes empty, and send/layout checks skip the 2 s import. The other servers and catalog.py need no split. Also update ARCHITECTURE.md and wiki/Features.md:43.

Risk: the tests read seven tool names and run the guard twice, nothing else. Before the split save the full tool schemas and the `--classify` output for a set of saved screens, and compare after each move. Order: J and F, then the split.

## What must not change

- assistant: server name; tools `assistant_panes`, `_projects`, `_launch`, `_send`, `_layout`, `_schedule`, `_jobs`; their parameters and result fields (assistant.md, guard.py); the paths `assistant/mcp/server.py` and `assistant/hooks/guard.py`.
- guard.py: exit 2 with one reason on stderr blocks, exit 0 allows; the text keeps "assistant_send" for `send-keys`.
- Environment: `ASSISTANT_*` names stay (nothing in the repo sets them; the user's shell or an outside harness may), `TERM_OPEN_PROFILE`, `RUN_AGENT_*`.
- Files: `~/.cache/assistant-agent/launches.tsv` columns, `usage.json`, the tmux option `@name`, trust keys in `~/.claude.json`.
- run-agent server: name; tools run, cancel, jobs, handoff, next; the `scheduled #N: …` line (parsed at S:3635-3640). helper: `helper-wiki`; its five tools; `status()` keys `stale`, `differing`; the stamp line. planner: `research-catalog`, `pick`, the opening `No pick was made: `; catalog.py's subcommands and the two tsv files with the user's data.
- test/agents.bats finds tool names with sed, so in the run-agent, planner and helper servers `@mcp.tool` holds `name="…"` on the same line or is followed directly by `def`.

## Already good

catalog.py's structure, planner-mcp/server.py, the thin run-agent server, guard.py's tmux tables, `pretrust`'s atomic write.
