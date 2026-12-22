# Code audit: install.sh, statusline.sh, run-agent.sh, runner.sh and the skills' shell scripts
Answers: where install.sh, statusline.sh, run-agent.sh, runner.sh, plan.sh, find-sessions.sh, apply.sh, verify.sh and measure.sh have bugs, dead code, duplicates, dense lines and embedded Python; how to restructure each without moving a path; which flags, output lines and files their callers and tests read; what the status line starts per draw.

Found 2026-12-19, 12:31 ET, by a researcher who read all 13 files in full. Fault letters: A comments, B size, C density, D duplication, E hidden errors, F dead code, G waste, H wrong tool, I names, J bugs.

## Size

| File | Lines | Shape |
|---|---|---|
| install.sh | 759 | 31 functions; `--check` 289-445 (157) and the terminal step 638-719 (82) sit outside any function; 80 lines over 120 characters (longest 447); 6 multi-line Python programs (87-124, 143-145, 222-260, 278-282, 377-384, 748-755), 7 one-line `python -c` (62, 72, 188, 330, 334, 340, 372), 1 PowerShell (684-687) |
| statusline.sh | 553 | 10 functions; `pick_squid` and `pick_plane` 107 each, `pick_tale` 57 |
| run-agent.sh | 586 | 20 functions; handoff block outside any function 393-454; 32 long lines; a plain run starts 3-5 pythons, about 31 ms each |
| runner.sh | 168 | `main` 105 with 4 nested functions |
| plan.sh | 383 | a Python program of about 315 lines (67-383) inside bash |
| verify.sh 166, find-sessions.sh 144 | | Python 67-165; Python 41-144 |
| apply.sh 154 | | main loop 73-142 |
| measure.sh | 236 | `baseline` 60 |

bin/run-agent 15 and bin/tmux-quad 22 have no functions. Bash 3.2 must stay for install.sh, statusline.sh, run-agent.sh, runner.sh, bin/run-agent, bin/tmux-quad, measure.sh; the restore-sessions scripts are Linux/WSL only in use, but test/skills.bats:22-59 also runs them on the macOS CI.

## Bugs, in order of effect (J)

1. install.sh:572, `--settings replace`: `cp` overwrites the installed settings.json before `settings_rules` (229-230) reads the user's `CLAUDE_CODE_PLUGIN_DIRS` from it, so his plugin folders are lost though 217-218 promises to keep them. Fix: build in a temp file, then `mv`, as the merge path does.
2. install.sh:747-756 pastes `--projects` and `--agent-clash` into Python source: a `"` in the value is a SyntaxError at the last step (reproduced on a copy). `--agent-clash` is never validated (176-177 check the other two). Fix: pass as arguments, validate the word.
3. measure.sh:112, 116: the jest and vitest baselines drop the user's `-- args`.
4. measure.sh:120, 151: the go branch writes only `$OUT.json` but FAILURES reads another file, so it is always empty.
5. verify.sh:78, 127: a model id with no minor version (`claude-opus-5`) gives an empty name and a false FAIL; `claude-sonnet-5-20260101` becomes `Sonnet 5.20260101` (reproduced).
6. install.sh:714, and the same shape at 266: `! fc-list | grep -qi` under pipefail can tell a user to install a font he has. Fix: `grep -i … >/dev/null`.
7. plan.sh:166-169 takes the last `cwd` in a transcript; find-sessions.sh:66 says the first is the session's folder.
8. run-agent.sh:96-101, 540, runner.sh:35, parse.py:76 print local time labelled "ET"; run-agent.sh:427 sets the zone properly.
9. plan.sh:27-33 and find-sessions.sh: a flag without its value ends in "unbound variable", not the usage text.

1-5 were found by reading unless marked reproduced.

## The other faults, worst places

- **A** Walls: run-agent.sh:2-27 (repeats USAGE 30-62), runner.sh:2-18, apply.sh:3-13, measure.sh:2-31. History: plan.sh:52, install.sh:603-616, run-agent.sh:170 and 552, runner.sh:14-15. Said twice: statusline.sh:389 and 432. Reasons to keep: install.sh:39, 50, 52, 60, 71, 213-218, 271, 375, 487-489, 505-506, 569-571, 679-680; run-agent.sh:67, 69-73, 235, 376, 532-533, 551; runner.sh:5, 114-118, 135, 160; statusline.sh:17, 417, 421, 524, 540, 547; apply.sh:34, 65, 73, 108; verify.sh:40-42; measure.sh:20-23, 37-38, 44.
- **C** Lines joining 3 or more statements: install 55, run-agent 48, statusline 37, measure 18, apply 16, plan 11. Worst: install.sh:334 (447 characters), 40, 55, 61, 66, 192, 317, 361, 372, 630; run-agent.sh:338, 553-558, 574; runner.sh:104-109; plan.sh:214-216, 251, 280, 301; verify.sh:130-133. One-letter globals R, C, W, S, D, P, E, L, J; 10-field tuples at find-sessions.sh:102, 139.
- **D** `real`, `inside`, `fmt`, `tm_guard`, `store_guard` are identical in run-agent.sh:87-125 and runner.sh:26-60; PATH line run-agent.sh:68 = runner.sh:22; WORKER_ENV 74 = 107; launch wrapper run-agent.sh:291, 574, runner.sh:104. install.sh: tool list 431 = 724, Windows Terminal loop 412 and 674, path rule 140, 220, 334, agent and skill clash blocks 525-535 and 542-554, Nerd Font message three times. statusline.sh: theme step twice (138-354), colours typed twice. tmux `-L` wrapper in plan.sh:21, apply.sh:18-21, verify.sh:14. measure.sh: 111-118, 168-169; 159 = 174.
- **E** run-agent.sh:396, 463-464, 534 (a failed check is silent); install.sh:230-232 (broken installed settings.json ignored), 633 (`claude mcp add` error hidden), 651; measure.sh:120, 151; apply.sh:154 exits 0 after warnings. Most other `2>/dev/null` sit on tmux and systemctl probes and are right.
- **F** install.sh NFLAGS (154, 174) and the `--theme` alias (164-165); statusline BLUE, PURPLE; run-agent.sh `base`, `jobfile`, `--fire-waiting` (309), the command-line `--from-agent` (307; jobs.py's own stays); measure.sh `profile` (231-233). Ask first: the old iTerm2 and `.pre-link` migration at install.sh:515-518, 603-616; runner.sh:13-15, 71-74, 79-87 (old jobs). The `.pre-link` warning at 361 is tested and stays.
- **G** run-agent.sh:217-225, 286-289 start jobs.py up to 5 times a job where `jobs.py fields` reads all at once; git status three times at 414-416; install.sh `--check` starts about 5 pythons on one settings.json and runs `repo_skills` three times. Polling at runner.sh:117-127 and apply.sh:45, 56, 60, 110 has no event to wait on: keep.
- **H** Python inside shell (install, plan, verify, find-sessions); regex over JSON plan.sh:168; sed over JSON bin/tmux-quad:8; path functions run-agent.sh:87-139; XML by grep measure.sh:160, 174-176.
- **I** `resolve` means two things (install.sh:72, run-agent.sh:142); `fill` uses `eval` on globals (install.sh:181-187); results returned through globals START, MOVED, RESOLVED.

## The structure

- **install.sh**: stays Bash (runs before python3 is checked). `install.sh` (usage, flags, saved choices, `main`, about 150 lines) sources `install/platform.sh`, `install/links.sh` (one `install_item` for agents and skills), `install/terminal.sh`, `install/check.sh` (one `check_*` per topic); JSON work in `install/config.py` with subcommands `saved`, `save`, `settings-rules`, `check-settings`, `mcp-registered`, `copies`. Saves 4-5 python starts in `--check`.
- **run-agent.sh**: stays Bash, because allow rules, a hook, a systemd unit and agent files name the path. `scripts/common.sh` (the D copies) sourced by it and runner.sh; `handoff.py` for 389-454; functions `parse_args`, `check_flags`, `build_command`, `print_dry_run`, `schedule`, `launch_now`, `main "$@"`; header cut to about 6 lines.
- **runner.sh**: keeps its name (jobs.py:135-155 finds a live runner by it); sources common.sh at its start.
- **statusline.sh**: stays one Bash file (a python start, 31 ms, costs more than its programs now, about 15-20 ms; it is copied alone on Windows). Replace about 270 lines of `pick_*` with a table, one row per theme and band: `name|counter|frames`. One colour table. Check: `--preview` byte-identical before and after.
- **plan.sh, find-sessions.sh, verify.sh**: become `plan.py`, `find_sessions.py`, `verify_report.py` with argparse and functions; the `.sh` names stay as `exec python3 -I …` wrappers, because SKILL.md, evals/e2e.sh and test/skills.bats call them.
- **apply.sh** stays Bash with the loop's cases as functions; **measure.sh** stays Bash, bugs fixed, `profile` dropped.

Order: D, F and J before anything is moved.

## Status line cost

Per draw: jq 1, cksum 1, git 2 (one more when detached, one more when project_dir differs from cwd), with a guard count also find, head, `date +%s`, sometimes `date -d`. 50 starts each: jq 3.7 ms, git 2.6, cksum 4.5, date 5.7, find 2.5, head 4.7, python3 31. Can go: the second git (`git rev-parse --show-toplevel --abbrev-ref HEAD`, tried in a scratch repo; `symbolic-ref` only on exit 128), `head -1` (545), `date +%s` (546, on bash 4.2+). Must stay: exactly one jq, no awk or tr, the cksum roll (test/quick/statusline.bats).

## What must not change, and who reads it

- install.sh flags `--projects --terminal/--no-terminal --default-profile/--no-default-profile --statusline --settings --agent-clash --check --help`; exit 0/1/2; first words `PASS/FAIL/SKIP/WARN/NOTE`; last line `all checks passed` or `<n> check(s) failed`; `reusing saved choices`; `  kept yours: <path> (repo's not installed)`; `  relinked <p> (was <t>, now missing)`; `WARN leftover from an older install, safe to delete: `; `FAIL local-tools/<n> is a <wsl|macos> tool`; `PASS skill <name>`; a PASS line with `iTerm2`; env `CLAUDE_CONFIG_INSTALL_OS`, `CLAUDE_CONFIG_FIREFOX_APP`.
- claude-config.json keys projects, terminal, defaultProfile, statusline, settings, agentClash, repo, version, itermDefault; indent 2; an update leaves saved choices identical.
- run-agent.sh: `--relaunch --hook --cli --step --group --next --open --list --reset-shown --clean --jobs --cancel --dry-run --handoff --failures --health --revive --resolve --parse`; exit 0/1/2; `scheduled #N: … at … ET …`; `running: …`; `not inside tmux; run:`; `opened <where> (<pane>): …`; `started in <folder> (you were in <folder>)`; ` ignored: …`; `Note:`, `Commit:`, `Relaunch:`; `## Stopped at usage limit` in WORKER_NOTES.md; `~/.claude/run-agent/jobs/<id>.json`, `jobs.log`, `logs/<id>.exit`; env `RUN_AGENT_*`, `RA_SOCKET`.
- statusline.sh: `--preview [squid|plane]` (25 lines a theme); `|` unless `CLAUDE_STATUSLINE_NF=1`; `CLAUDE_STATUSLINE_THEME`; red `48;2;204;36;29` at 90; weekly from 70; branch cut at 20; `guard n/30 … unlocked→HH:MM`; `STATUSLINE_GUARD_TZ`; CRLF input.
- restore-sessions: names and columns of candidates.tsv, plan.tsv, ops.tsv, skipped.tsv, panes-final.tsv, wt.tsv; actions.log, `sent-*.txt`, report.md; plan exit 3 on a refused correction; `--fix` grammar; `RS_TMUX_L RS_SEED RS_NO_WT RS_PROJECTS RS_SESSIONS`; no tmux kill command in the folder.
- measure.sh: lines `RUNNER WALL_SECONDS EXIT COUNT SLOWEST FAILURES DONE`; exit 3 and 4; `detect baseline time count unlock`; `RESULT_FILE`.

## Already good

stop-time.sh, bin/run-agent, bin/tmux-quad apart from its sed, bin/find-personal-paths.sh, measure.sh's mkdir lock, `in_clone` and `link` refusing to write into the clone, the test-mode guards, the status line's single jq and cached usage, the detached sleeper that starts runner.sh at fire time.

## Unverified

BSD `sed` reads `\t` in measure.sh:171, 176 as a plain `t`, and BSD `find` rejects `-newermt '-120 seconds'` in statusline.sh:541: no Mac here, so only the macOS CI shows it.
