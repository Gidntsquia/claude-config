# Code audit: local-tools (WSL, macOS, common), PowerShell, JavaScript, bin/release and CI helpers
Answers: where win.sh, winctl.ps1, win-app.sh, evshow.sh, phone-shot.sh, file-page.sh and the release scripts have bugs, dead code, duplicates and header walls; which tools nothing uses and can be deleted; how to split winctl.ps1; which arguments, output lines, exit codes and state files the agents and tests read.

Found 2026-12-19, 12:33 ET, by a researcher, by reading; nothing was run on Windows or a Mac. Paths are under `local-tools/` unless given in full. Fault letters as in code-audit-shell-scripts.md.

## Bugs (J), fixed first

1. wsl/win.sh:59 `out=$(… powershell.exe … | tr -d '\r'); rc=$?` takes `tr`'s status, always 0: a failed `win.sh me` never retries, exits 0 and writes an empty line to `<state>/term`. Fix: capture first, take `$?`, then strip with `${out//$'\r'/}`. Same at wsl/open-streak.sh:63.
2. `|` in a title, URL or file name shifts every later field: wsl/win.sh:67-68 and win-app.sh:62 join on `|`, winctl.ps1 splits on it. Join on 0x1F in all three; test/tools.bats reads `WINCTL_LINE` and changes with it.
3. win-app.sh:59 `q()` does not escape `"` inside an argument.
4. common/evsession.sh:12 makes the transcript folder with `tr '/' '-'`; assistant/mcp/server.py:2120 and autopilot.py:1261 replace every non-alphanumeric. A project path holding `.` or `_` ends in `no transcript found`.
5. common/evshow.sh:53-56, 66-69 compare clock times without a date: wrong across midnight.
6. common/phone-shot.mjs:14 names two of the author's own projects in an installed file, against AGENTS.md; `installed-text` (test/agents.bats:59) does not search for them. Drop the two paths, keep `PLAYWRIGHT_DIR` and the local `node_modules`, add the names to that test's search. Check that this machine sets `PLAYWRIGHT_DIR` first, or pictures fall back to Firefox.
7. phone-shot.sh:72 ends on the lexically last node, v9 over v20.
8. file-page.sh:50-51 and macos/termpage.py:73-74 show winter time in summer when no time-zone data exists.
9. Help printed by line number cuts its own text: phone-shot.sh:33, evshow.sh:215, macos/win.sh:185.

ARCHITECTURE.md's "Next" line about `win.sh geom` is stale: `agents/evaluator.md` no longer holds it. The one caller is agents/helper.md:75, on macOS, where `geom` prints nothing (macos/win.sh:184). Cut it from helper.md:75, macos/win.sh:16 and :184, and delete the "Next" line; restamp the wiki if it quotes it.

## Delete first (F)

- Nothing starts these, and they install into every WSL user's `~/.claude/local-tools`: `wsl/flash-test.sh` 88, `wsl/open-streak.sh` 84, `wsl/me-two-test.sh` 41 (a wiki page names the first two), with winctl.ps1's code only for them: `showcheck` (500-509), class `Blank` (337-366), `$NoClick` (252), `list-all` (403). If kept, they move to `bin/release/`, which is not installed.
- `bin/archive/` (README.md, windows-sandbox/, 101 lines) with its ARCHITECTURE.md row. `bin/release/session-waits` 108 and `speed-screens` 119 are named only in ARCHITECTURE.md.
- winctl.ps1 actions with no caller: `prep`, `bottom`, `min`, `rect`, `fgrect`, `placefg`, `list-z`, `cover`, `unhide` (the functions `Bottom`, `Rect`, `[W]::Cover`, `[W]::Unhide` stay), with wsl/win.sh header lines 10, 11, 14, 21, 22 and the words at :39. Also `Cands` (251), `Hider.Launched` (144), the 3-argument `Linger` (198), the `SetCloak` call (its comment at 33 says it always fails), the non-layered branches (72, 182), the empty-title branches (155-156, 452-453, 457).
- evsession.sh:33 `ev_sid`. bin/release/install-lib.bash: `grep_clean`, `closing`, `run_in`, `can_link`, `copy_clone`, `kc_begin`, `kc_end`, `real_keychains`, MOD, SEP, FLAGS, SCN_OUT. bin/release/install-dirty.bash: `update_steps`, `scn_dirty_from`, `scn_dirty_v121`, `scn_dirty_beta5`.
- Env overrides nothing sets: EVSHOW_WT, EVSHOW_HIDE_DEBUG, EVSHOW_TEST_NOTOP, EVSHOW_LINGER_OUT, SCN_NO_KEYCHAIN.

In use though rarely named: `iterm2/DynamicProfiles/claude-tmux.json`, `wsl/terminal-volume.*`, `rehearsal.sh` (by hand), `docker-image.sh`, `.github/scripts/*.sh`, mods/defer-artifact.

## The other faults

- **A** 9 header walls: wsl/win.sh 2-35 (34 of 68 lines), evshow.sh 2-32, phone-shot.sh 2-30, macos/win.sh 2-29, wsl/win-app.sh 2-27, open-streak.sh 2-22, rehearsal.sh 2-24. Plan labels that mean nothing now: "R3-R7" in winctl.ps1:7, 132, 244, 246, 294, 301, 426, 427; "R7-R9" in bin/release/install-dirty.bash:167, 173, 206. History: evshow.sh:157, 172, phone-shot.sh:82-85, winctl.ps1:45-46, 167-168, 221-222, 258-261. Reasons to keep: winctl.ps1:1-2, 57-58, 66-68, 227, 326-327, 429-435; win-app.sh:51; evshow.sh:50; maclib.sh:2-9; phone-cuts.js:12, 29, 77, 80, 101-102; install-lib.bash:88-92, 98-99.
- **B** 10 blocks over 40 lines: phone-shot.sh `page()` 76, install-dirty.bash `dirty_asserts` 79 and `dirty_setup` 68, winctl.ps1 `ShowIt` 51 and its `hidden` arm 40, macos/win.sh `ff_open` 51, evshow.sh `fire` 44, phone-cuts.js one 98-line function, file-page.sh one 119-line Python heredoc, the C# class `Hider`.
- **C** 622 lines over 120 characters, 66 over 200; winctl.ps1 has 247 and 43. Worst: winctl.ps1:123-124, 141-143, 216-218, 271-273, 330-332, 361-365, 452-460; evshow.sh:186-187, 199-205; wsl/win.sh:50-53; win-app.sh:62-71.
- **D, one home each** WSL check, 9 times: `is_wsl` in evsession.sh (keep the literal `grep -qi microsoft /proc/version`, a stand-in answers it). `powershell.exe … winctl.ps1`, 4 times: `winctl()` in winenv.sh, with the separator and PowerShell's own exit code. Eastern clock `et`, 6 places (evshow.sh:43-46, maclib.sh:18, win-app.sh:44, 65, game-guard.sh:17, open-streak.sh:71): evsession.sh. Game-refusal log line: game-guard.sh. Walk to the ancestor's terminal (wsl/win.sh:49-51, maclib.sh:52-57): evsession.sh. evshow.sh's own repeats: `use_session`, `start_watcher`, `stop_gateloop`. ANSI to HTML (phone-shot.sh:131-179, macos/termpage.py:8-52): `common/ansi_html.py`, after comparing the two outputs. Inside winctl.ps1: registry parsing 4 times, wait-for-match 2, overlap 2, close message 5.
- **E** Empty `catch` at winctl.ps1:50, 273, 446, 475 and wsl/terminal-volume.ps1:20, 23; phone-shot.sh:102 hides Firefox's own error and its timeout. Most in evshow.sh are right (a file may not exist yet).
- **G** winctl.ps1 compiles class `Hider` on every call though only `hidden`, `linger`, `zlog` need it; win-app.sh:64-70 pipes one text five times, :48 one python per path; wsl/win.sh:52-53 four tmux calls for one format string; phone-shot.sh:41, 56, 116 start python separately.
- **H** Python inside shell: file-page.sh:24-144, phone-shot.sh:42-51, 131-179, rehearsal.sh:105-141, install-dirty.bash:105-125, 160-166, 177-203. C# inside strings: winctl.ps1:9-237, 337-366.
- **I** One-letter globals (T, W, D, S, p, c, m, q) that change meaning by file; `cloaked`, `hidden`, `layered` for one state; winctl.ps1:423 assigns the automatic variable `$args`.

PSScriptAnalyzer's always-on rules that apply: AvoidUsingEmptyCatchBlock, AvoidAssignmentToAutomaticVariable, UseDeclaredVarsMoreThanAssignments, UseApprovedVerbs (readability only: the 20 functions are private). https://learn.microsoft.com/en-us/powershell/utility-modules/psscriptanalyzer/rules/readme

## The structure

Keep `common/`, `wsl/`, `macos/` and the same-named tools: install.sh:722-733 links them flat, so `~/.claude/local-tools/win.sh` is one name everywhere. New files there need `./install.sh` before `--check` passes.

- **winctl.ps1** (528 lines, 61 KB) becomes, in `wsl/`: `winctl.ps1` (reading `WINCTL_LINE`, the action switch, small actions; keeps its name), `winctl-windows.ps1` (Get-WindowRect, Find-Window, Set-WindowTopmost, Move-Window, Restore-Window, Register-Window, Get-OwnedWindow, registry, close), `winctl-show.ps1` (`ShowIt` cut into find, place, verify, report; `start`, `next`), `winctl-hide.ps1` (`hidden`, `linger`, `zlog`, `close-cloaked`), `Win32.cs` and `Hider.cs` loaded with `Add-Type -Path`, `Hider.cs` only from winctl-hide.ps1 and compiled together with Win32.cs. Dot-source by `$PSScriptRoot`.
- **file-page.sh**: `common/file_page.py` plus a thin `file-page.sh`. **phone-shot.sh**: `common/phone_page.py` for `page()`.

Risk: tests use a stand-in `powershell.exe`, so test/run cannot see a winctl.ps1 mistake. Check on this WSL machine: parse each file with `[System.Management.Automation.Language.Parser]::ParseFile`, then by hand open hidden, `find`, `show`, `front`, `untop`, `close`, `close-cloaked`, `me`. Unverified: the start-time change; time `win.sh fginfo` ten times before and after.

Order: bugs, deletions, shared helpers, then winctl.ps1 as its own commit, then layout at 120 columns.

## What must not change, and who reads it

- `evshow.sh arm first|next`, `wait`, `end` (evaluator.md:218-219, test/tools.bats:107); its watcher calls `fired`, it calls itself with `gateloop` and `disarm`.
- `win.sh me` (evaluator.md:216, assistant/mcp/server.py:2892), `fginfo`, `find`, `reg`, `place` (server.py:2944-2958), `front`, `untop` (restore-sessions apply.sh:47-65, verify.sh:64), `close`, `show` (helper.md:75), `start`, `next`, `setwin`, `zlog`, `list-topmost`, `close-cloaked` (evshow.sh). On the Mac `front|untop|place|list-topmost|quit` are accepted with exit 0.
- `win-app.sh --hidden --title <t> firefox -new-window <x>` (evaluator.md:217), `--path wt` (apply.sh:24), plain `win-app.sh firefox <x>` (CLAUDE.local.md); `win-app.sh code` prints `not opened: VS Code is retired; ...`.
- `term-open.sh <Title> "<dir>" [cmd]`, `term-close.sh`, `file-page.sh <path> [A-B]`, `phone-shot.sh <out> card|set|screens|md|html|tmux ...`, `screen-capture.sh <name>` (last line is the PNG path), `game-guard.sh`.
- Output lines: `page: <path>|<title>`, `not built:`, `shown:`, `not shown:`, `fginfo ...`, `me: HWND L T W H MAX`, `<HWND> <title>` from `find` and `... windows match`, `hidden: <id>`, `hide-log: fg0`, `opened <T> HWND=<h>`, `closed:`, `game: <name>`, `no session`, `screens: <n>`. `wiki/How-The-Evaluator-Opens-Items.md` quotes the win.sh lines.
- Exit codes: 0 done, 1 failed, 2 usage, 3 refused for a game; game-guard.sh without arguments exits 0 when a game runs; `close` passes PowerShell's 7 back (test/tools.bats:45).
- State: `~/.claude/local-tools/evshow.state/<session id>/` with `launched.txt`, `term`, `queue`, `idx`, `current`, `log`, `done`, `pid`, `zlog`, `gates`; on the Mac `item/`, `ffprof/`. `<out>.cuts.json` {height, cuts, parts}. `~/.cache/claude-config/game-deferred.log`.
- Environment: WINCTL_LINE, EVSHOW_STATE, EVSHOW_OS, EVSHOW_TOOLS, EVSHOW_WIN, EVSHOW_TRANSCRIPTS, EVSHOW_TERMHWND, EVSHOW_TMUX, EVSHOW_OPEN, EVSHOW_FIREFOX_APP, GAME_GUARD, GAME_GUARD_CMD, GAME_DEFERRED_LOG, PLAYWRIGHT_DIR, TERM_OPEN_PROFILE, PHONE_FALLBACK_FIREFOX, PHONE_FF_WAIT, PHONE_FIREFOX_APP, PHONE_KEEP, PHONE_PORT_WAIT, PHONE_OVERLAY_SCROLLBARS, PHONE_SETTLE_MS.
- `common/` and `macos/` run under bash 3.2.

## Already good

.github/scripts/rerun-mac.sh and bash32.sh, install.yml's shape, mods/defer-artifact/register.js and its test, wsl/wt-profile.py, wsl/screen-capture.ps1, both term-close.sh, the algorithm in phone-cuts.js, the small named functions of macos/win.sh, winenv.sh's cache, wsl/tmux.conf.
