# Code audit: run-agent's Python (parse, launch, jobs, proc, trust, startdir) and the phone and evaluator Python tools
Answers: where parse.py, launch.py, jobs.py, md2html.py, md2screens.py, phone-bidi.py and the evshow scripts have bugs, dead code, duplicates and dense lines; how to split parse.py and launch.py; which helpers are copied across files; which time spellings, JSON keys and lines must not change.

Found 2026-12-19, 12:29-12:34 ET, by a researcher. "Ran" = the function was executed on that input; the rest is from reading. RA = `skills/run-agent/scripts`, LT = `local-tools/common`. Fault letters as in code-audit-shell-scripts.md.

## Bugs (J)

1. Ran: md2html `inline` applies emphasis inside code: `` `*.py` and `*.md` `` loses its stars and gives crossed tags; `` `_x_` `` turns italic.
2. Ran: `x \| y` in a table cell keeps its backslash.
3. Ran: `worker --at`, `--in` or `--after` with no value is passed to claude as a flag (`--until` is reported as unsure).
4. Ran: `worker at 9:40 PM ET`, the form the tool itself prints, leaves `ET` as an unsure word; skills/run-agent/mcp/server.py `_when` works around it.
5. Seen: install.sh:733 links `local-tools/common/__pycache__` into ~/.claude/local-tools, and `tool_names` (install.sh:45-47) lists it as a tool.
6. Two time-zone rules: parse.py uses RUN_AGENT_TZ or the machine's zone and prints "ET"; launch.py `now_et` uses New York.
7. termpage.py's fallback is a fixed UTC-5, an hour off in summer.
8. A non-numeric `x.json` in jobs/ raises ValueError in `jobs.pending`.
9. A transcript line with `"message": null` ends evshow_watch.

Waste to fix with them: md2html.py:76 calls `render_list` twice per list, so time doubles per nesting level (ran: 12 levels 0.1 s, 16 levels 1.9 s, 18 levels 7.7 s).

## Dead code (F)

launch.py `run_line` 142, `instructions` 363, `group_line` 316; parse.py `TIMEY` :41, the `--fmt` mode, `set_model`'s `typed`; jobs.py commands `pending`, `state`, `size` (the functions `pending`, `state`, `size_line` stay), :394-397 (second log removal); proc.py's `argv` command (the function stays); md2screens.py:189-190; trust.py's script header; evshow_noflash `analyze`'s unused return values. RUN_AGENT_PROJECTS is read only at parse.py:197 and set by nothing in the repo.

## The other faults

- **A** Docstring walls: launch.py:2-34, jobs.py:2-29, md2screens.py:2-20, phone-bidi.py:2-19, startdir.py:2-19, trust.py:6-21. Stale: parse.py:5. History: launch.py:160, 744, 777; three "parse of every older string is unchanged" notes in parse.py `main`. Reasons to keep: the id-race in `jobs.create`, process-id reuse in `alive`, "must not fire early" in `window_reset`, the Apple note at proc.py:38.
- **B** 18 functions over 40 lines: parse.py `run` 199 (561), phone-bidi.py `main` 134, parse.py `main` 130 (1056), jobs.py `main` 122, md2screens.py `parse` 76, parse.py `take_time` 72 (778), launch.py `relaunch` 66 (583), `take_day_phrase` 60, launch.py `step` 60, `cli` 56.
- **C** 363 joined statements: parse 119, phone-bidi 65, md2html 48, launch 29, evshow_watch 27, termpage 27, session-waits 23, evshow_noflash 15, jobs 10. launch.py passes state as bare tuples read as `st[1]`, `st[2]`, `st[3]`; md2html.py:92 is one condition of about 250 characters.
- **D** launch.py: "already past" regex 6 times (403-490), tmux check 5 times (331, 595, 606, 691, 725), make-missing-folder 4 times (328, 553, 601, 735), about 8 yes/no word lists. jobs.py: atomic JSON write 3 times (91, 113, 185). Across files: the default-model rule in parse.py:976 and run-agent.sh; time formatting in parse.py, run-agent.sh, runner.sh.
- **E** Silent `except Exception`: parse.py:67, 114, 126, 190 and in `list_agents`; jobs.py:388-392; launch.py:125; evshow_watch.py:34.
- **G** launch.py starts run-agent.sh, which starts parse.py, for every parse; group runs are parsed twice; `parse.main` asks the usage API for any time, though only window runs and dry runs need it.
- **I** `sys.path` edits in parse, launch:43, jobs:50, trust:30, md2screens:23; jobs.py:38-41 can exit at import; evshow_watch.py and wt-profile.py have no `main()`; launch.py:579 sets an environment variable as a hidden argument.

## Helpers copied across files

- Same body: `ans_h`, `clause_cut`, `title_h` in LT/md2screens.py (71, 79, 67) and autopilot.py (2436, 2062, 2027). Near copies: `rows`, `bar_h`, `line_h`, `pages`, `png_size`, `sentence` in md2screens.py and autopilot.py (`png_size` also phone-bidi:105, speed-screens:76); `now_et` launch:120, judge-loop.py:179, assistant server:111.
- check.py and build.py: `_match`, `_utf8_streams`, `aggregate`, `load_file`, `resolve_path`.
- Most other same-named functions (`load`, `save`, `git`, `parse`, `render`, `log`, `note`) do different jobs: leave them.
- No repo-wide utils module: skills install one folder at a time. One shared module is worth making, `local-tools/common/phone_screen.py` (rows, bar_h, title_h, ans_h, line_h, clause_cut, pages, png_size), for md2screens and autopilot; autopilot looks in ~/.claude/local-tools and the clone, as its `phone_shot` does; tools.bats:165 copies the tools by name and must copy it; it needs `./install.sh`.

## The split

- **parse.py** (1,189): `clock.py` (~45: now_ts, tz, local, fmt_et, fmt_in, now_et), `usage_window.py` (~190: cache_path to window_reset), `words.py` (~150: word lists, regexes, edit_distance, tokenize, split_bare, one time-word test shared with launch), `time_phrases.py` (~290: clock, span, delay, weekday, `take_*`), `agent_defaults.py` (~50), `parse.py` (~400: Parse with `run` cut into flag, keyword and target handlers, list_agents, check_flags, `describe(raw)`, a small `main`).
- **launch.py** (831): `launch.py` (~190: main, relaunch, hook, run_group, tmux and trust helpers), `decide.py` (~230, a NamedTuple in place of the tuples), `confirm.py` (~220: time_word, timey, apply_answer, step, group_step, do_run), `terminal.py` (~100: ask_line, words_to_raw, cli), `next_step.py` (~60). `run_group` is needed by confirm and launch: pass it in or give it `group.py`.
- Plain `import clock` works, also through the skill's symlink; the folder is linked whole, so no install step. Compile time on 3.12: parse 21 ms, launch 12, jobs 6, paid at every start of the started file only.
- md2html.py, evshow_noflash.py, evshow_watch.py, termpage.py run under `python3 -I`, which drops the script's folder: keep them single-file.
- test/agents.bats calls `parse.oauth_token`, `parse.fetch_reset` and patches `urllib.request.urlopen`: point those at `usage_window`.

Before the split, record the parser's output for every time spelling below and compare after.

## What must not change

- Modules the MCP servers import: `launch.claude_environ`, `.parse`, `.run_args`, `.S_REAL`, `.claude_argv`; `parse.fmt_et`, `.cache_path`; `jobs.pending`, `.load`, `.state`, `.LOG`, `.HOME`, `.__file__`; `proc.argv`. Keep them importable or edit both servers in the same commit.
- parse.py JSON keys: agent, agent_ok, prompt, dir, dir_state, dir_typed, flags, confirm, at, at_text, at_shown, at_error, until, until_shown, until_text, reset, reset_shown, reset_note, skipped, corrections, unsure, dry, error, start, moved, model_default, ignored, command, run, target, target_ignored. `--window-reset` prints `<epoch>\t<live|assumed (now + 5 h)>`; `--reset` an epoch; `--check-flags` NUL-ended items; times look like `9:40 PM ET`.
- jobs.py: `write` prints `<id>\t<path>`; `stale` `<id>\tfuture|overdue`; `fields`, `argv` NUL-ended; exit 2 for an unknown cancel, 1 for an unhealthy job; `--jobs` lines start `#<id>`; jobs.log lines `stamp  #id  outcome  shown  (note)`; every job-file key (scheduled jobs outlive an update), one-space indent of `"pid":`; `alive` needs `runner.sh` in the command line; a test hook keys on the name `jobs.py` with `write`.
- launch.py: exits 0, 1 (not in tmux), 2 (refused); the two `--next` lines; the hook's JSON; `header "Run?"`, `will be created`. trust.py: nothing on stdout, `trust not saved: <folder>`. startdir.py: `<start>\t<note>`, the exit code of `--banned`.
- md2screens: `screens: <n>, each opening with its Answer`, `not screens: `, `not a card: `, exit 1. phone-bidi: `png <path> WxH`, `no picture: <reason>`, `<out>.cuts.json`. evshow: state files question-ts, answer, history, log; `watcher: following ... for the <mode> answer`; `no-flash: PASS/FAIL`. resolve-kept-edits exit 0/1 and `LEFT <path>:`; merge-settings argument order, `--drop-key`, `--force-key`; wt-profile `--check`.
- Environment: RUN_AGENT_ with AGENTS_DIR, CONFIRM_ID, CONFIRM_S, CRED_FILE, FROM, HOME, HUMAN, IGNORE_TARGET, NOW, NO_RETRY, POLL_S, TEST, TEST_DIR, TEST_PID, TZ, USAGE_FILE; PHONE_*, EVSHOW_TOOLS, EVSHOW_STATE.
- Time spellings (skills/run-agent/SKILL.md:32 on, plus the code): `at 9pm`, `21:30`, `2130`, `in 2h`, `1h30m`, `in 2 hours 10 min`, number words, noon, midnight; tonight (7 PM), this morning/afternoon/evening (9 AM/3 PM/7 PM), `tomorrow [at] 1am`, `at 1am tomorrow`, weekday and `next <weekday>` (9 AM by default); `after window`, `when the window resets`, `<span> before|after the window` or a clock, `until <clock>`, and `--at`, `--in`, `--after`, `--until`.

## Already good

startdir.py, proc.py's shape, trust.py's lock and atomic write, jobs.py's id claim with `os.link`, merge-settings.py, resolve-kept-edits.py's merge functions, phone-bidi's two client classes; its WebSocket client and PNG reader are forced by stdlib-only.
