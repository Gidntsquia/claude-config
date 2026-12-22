# Failed opens: what the session logs and helper source show

Researcher reports, 2026-11-15 16:43–16:46 ET. Read-only: no window was launched. Paths are under `~/files/claude-config/wsl/local-tools` unless given in full.

## Log counts
- Source: 119 transcript files under `~/.claude/projects/*/*.jsonl` (incl. `subagents/`) changed since 2026-10-30 that mention `evshow.sh` or `win-app.sh --hidden`, about 15 projects.
- `not hidden: title not loaded within 20s/25s/30s (want 'ev-code-N'; hidden 0 window(s))`: 21, all VS Code, in evaluator-building session 3af82d72.
- `not found: N windows hold 'ev-N'` (N = 0 or 2–3; `win.sh me`/find): 14, in worker-building, pogo, curling, slay-the-spire, base-context.
- `not shown: a full-screen game is running`: 7. `~/.cache/claude-config/game-deferred.log` has 4 lines, only one after 2026-10-30 (2026-11-08 20:46:52 ET), so the log does not account for the 7.
- `Exception calling "Find" … Cannot marshal` (winctl.ps1): 4.
- Bare `Exit code 1` from `evshow.sh arm first`: 2 or more (latest 2026-11-15 16:44 ET, guardrail-builder).
- Most tool results carry no timestamp, so there are no per-event times.

## Root causes
Confidence: medium for (a), low-to-medium for (b) and (c). The per-session `hidden`, `log` and `zlog` files were not opened.
- (a) Error reported, VS Code: the hook saw no window from the `Code` process. The VS Code install has `Code.exe` (dated Nov 5 18:37) and `old_Code.exe` side by side with three version folders, 1.144.1 (261c84cb1e), 1.145.0 (a717861c07), 1.145.1 (6bab64e2d1): an update that did not finish. The launcher at `win-app.sh:40` may hand off to a running instance or another exe and exit, so `Mine()` (`winctl.ps1:110-114`, image name only) and the names list (`:296`) never match a new window.
- (b) Nothing opens: after `not hidden`/`not shown`, `evshow.sh:82` closes the cloaked window it opened. `not found: 0 windows hold` is the same miss from the `me`/find side. Game-guard exit 3 at `win-app.sh:31` prints nothing.
- (c) Blank page: `not found: 2–3 windows hold 'ev-N'` means duplicate windows hold one title, so an empty one can be uncloaked. For firefox, `--hidden` passes arguments unconverted (`win-app.sh:36,43-44`); only `code` arguments go through `wslpath -w` (`:41`), so a bare Linux path gives Firefox a path it cannot load. `Loaded()` (`winctl.ps1:~124`) treats any non-generic title as loaded when no `--title` is set, and the hide-and-register step (`:296-303`) can register a window that is still loading. Firefox is now 160.0; the helpers were measured on 158.0.1.
- Other code paths that end with no window: helper not found (`win-app.sh:29`), `Code.exe` missing (`:40`), window without a caption skipped (`winctl.ps1:115`), `not shown` with 0 or 2+ matches (`:213-214`), `not found: N windows hold` (`:319`). Uncloak is at `winctl.ps1:227`.

## Fix options
- (a) 1) resolve the real exe or refuse with "VS Code update pending, restart VS Code" when `old_Code.exe` exists; 2) widen `Mine()` to the process family; 3) launch through `bin/code -n` (brings back the Remote-WSL failure noted at `win-app.sh:38`).
- (b) 1) print a visible line on exit 3; 2) retry once with a fresh title before `close-cloaked`; 3) plain uncloaked open (shows a window before its question).
- (c) 1) `wslpath -w` for firefox arguments starting with `/`; 2) with 2+ windows on one title, keep the newest captioned window with a non-generic title and close the rest cloaked; 3) re-time the move-back on Firefox 160 (`win-app.sh:48-53`).
- The user chose "Both" for (a): options 1 (message) and 2 (family).

## Helper outputs
- `win-app.sh [--path] [--hidden [--title t]] firefox|code|wt [args...]`: unknown app exit 2; app not found exit 1 (`win-app.sh: <app> not found (tried: ...)`); game refusal exit 3; success prints `hidden: HWND <visible-ms> <hidden-ms> <title> (create <c> <hide-done>)` plus `hide-log:` lines; failure prints `not hidden: <reason>` exit 1 (`win-app.sh:2-40`).
- `win.sh show "<title>" X Y W H [s] [termHWND]` prints `shown: HWND title L T W H` or `not shown: reason` exit 1; `me` prints `me: HWND L T W H MAX` or `me: not found (...)` exit 1; `list-z` prints `HWND|topmost|cloaked|title`; `close HWND` exits 1 if the window is gone; game refusal on show/start/next/front/place/placefg/setwin/restore prints `not shown: a full-screen game is running (game-guard.sh)` exit 3 (`win.sh:2-37`).
- `evshow.sh`: arm first|next, path shown|gate|zlog|dir, noflash, gateloop, fired, wait, end, disarm, status, history; `wait` prints `not shown: nothing fired within Ns` exit 1 (`evshow.sh:8-172`). `term-open.sh <Title> <dir> <command...>` prints `opened <t> HWND=<h>`; game refusal `not opened: …` exit 3.
- `game-guard.sh`: exit 0 and `game: <name>` when a full-screen game runs, else exit 1; `GAME_GUARD=off` forces exit 1; a refusal appends `<YYYY-MM-DD HH:MM:SS> ET  game=<g>  refused: <request>` to the log (`game-guard.sh:2-17`).
- State: `~/.claude/local-tools/evshow.state/<Claude session id>` or `EVSHOW_STATE`; files `launched.txt`, `term`, `zlog`, `hidden` (`evsession.sh:2-11`).
- Rects: terminal `0 0 1020 1400`, item `1030 0 1530 1400`, overridable with `EVSHOW_TERM` / `EVSHOW_ITEM` (`evshow.sh:26,41`); 2560x1440 assumed (`flash-test.sh:5`).
- `agents/evaluator.md` (211 lines): `win.sh me` line 19; hidden openers and `evshow.sh arm first` lines 30-34; `evshow.sh wait` lines 37-43; Opening section lines 67-119. Failed-open rule lines 70-72: up to 3 opens, then `cmd.exe /c start` or VS Code `-n`; line 100: `not hidden` retries once, then the same fallback.
- Eval harness `~/files/agent-eval-experiment/evaluator`: cases `e1-fixture-pages`, `e2-no-flash`; checks T2–T5 (T5 = `not shown` reopen/fallback), `check_placement`, `check_preopen`, `check_hidden_log`, `check_hidden_quotes` (`checks.py:77-81,177-416`); `python3 test_checks.py [run id]`.
- Docs: `~/files/claude-config/wiki/Workflow.md:81-89`. Nothing tests or lints local-tools.
- claude-config HEAD 880d276, even with origin/main; installed helpers and `evaluator.md` are byte-identical to the repo.

## Streak script shape
- `flash-test.sh` (90 lines): `firefox|code|wt [launches=20]`; per launch a token HTML/md file in the state dir, a 2.5 s PowerShell GDI capture, `win-app.sh --hidden --title flash-test-<tok>`, cleanup with `win.sh close-cloaked` and `sleep 1`; never shows a window; game refusal `not run: ...` exit 3.
- Recommended: a new `open-streak.sh` that reuses that token/launch/cleanup pattern and stays independent of evshow's session watcher. One iteration: token file → `win-app.sh --hidden --title ost-<tok>` → `win.sh show "ost-<tok>" 1030 0 1530 1400 20` → rect → `list-z` cloaked=0 and title holds the token → capture of the rect not more than 98% one colour → `win.sh close HWND` → `close-cloaked`.
- Lines: `open N <app>: shown HWND L T W H title-ok cloaked=0 nonblank <p>% (<ms> ms)` or `open N <app>: FAIL <stage>: <reason>`; total `streak: firefox 10/10 shown, code 10/10 shown`.
