#!/usr/bin/env bats
# One real call of every tool in local-tools/, wsl/ and bin/tmux-quad, against stand-ins for Windows, Firefox and tmux.
load helpers/common

setup() { temp_home; W="$BATS_TEST_TMPDIR"; }
teardown() {
  [ -z "${TQ:-}" ] || { tmux -S "$TQ/s" kill-server 2>/dev/null; rm -rf "$TQ"; }
  [ -z "${STARTED:-}" ] || pkill -9 -f -- "$STARTED" 2>/dev/null || true
}

# as_wsl: the tools linked where an install puts them, stand-in .exe files and tmux first on PATH, no real Windows folder
as_wsl() {
  WFX="$FIX/wsl-tools"; T="$TEST_HOME/.claude/local-tools"; U=Users
  mkdir -p "$T" "$W/mnt/c/Program Files/Mozilla Firefox"
  ln -s "$REPO"/local-tools/wsl/* "$REPO/local-tools/common/evsession.sh" "$T/"
  local d path="" IFS=:
  for d in $PATH; do case "$d" in /mnt/?/*) ;; *) path="$path:$d" ;; esac; done
  unset XDG_CACHE_HOME GAME_GUARD GAME_GUARD_PROCS GAME_GUARD_CMD GAME_DEFERRED_LOG TERM_OPEN_PROFILE WSL_DISTRO_NAME
  unset WSLENV WIN_HOME WIN_HOME_W WIN_LOCALAPPDATA WIN_PROGRAMFILES TMUX TMUX_PANE EVSHOW_TERMHWND CLAUDE_CODE_SESSION_ID
  export PATH="$WFX/bin$path" STUB_WSL=1 STUB_MNT="$W/mnt/c" STUB_LOG="$W/stub.log"
  : >"$STUB_LOG"
}
said() { output="$(<"$STUB_LOG")"; : >"$STUB_LOG"; }

# why: branch local-tools/wsl/winctl.ps1:the request each WSL tool hands to Windows
@test "smoke wsl-tools: each tool asks Windows for its own thing and says what it did" {
  ! on_windows || skip "stand-in .exe scripts cannot run on Windows Git Bash"
  as_wsl
  run /bin/bash "$T/winenv.sh"
  assert_output "WIN_HOME=$STUB_MNT/$U/Test User
WIN_HOME_W=C:\\Users\\Test User
WIN_LOCALAPPDATA=$STUB_MNT/$U/Test User/AppData/Local
WIN_PROGRAMFILES=$STUB_MNT/Program Files"
  STUB_GAME=deadlock run /bin/bash "$T/game-guard.sh"
  assert_output --partial "game: deadlock"
  run /bin/bash "$T/screen-capture.sh" shot
  assert_output "$STUB_MNT/$U/Test User/shot.png"
  # Firefox gets a file URL for a Linux path
  cp "$WFX/app.exe" "$STUB_MNT/Program Files/Mozilla Firefox/firefox.exe"
  : >"$W/my page.html"; said
  run /bin/bash "$T/win-app.sh" firefox -new-window "$W/my page.html"
  assert_success
  said; assert_output --partial "app-arg file:///W:$W/my%20page.html"
  export EVSHOW_STATE="$W/state"
  STUB_PS_OUT="closed 123" STUB_PS_EXIT=7 run /bin/bash "$T/win.sh" close 123 -4 "two words"
  assert_failure 7
  assert_output --partial "closed 123"
  said; assert_output --partial "WINCTL_LINE=close|123|-4|two words"
  ln -sf "$WFX/win-app.sh" "$T/win-app.sh"
  run /bin/bash "$T/term-open.sh" demo-1 "$W" echo hello world
  assert_output "opened demo-1 HWND=4242 (hidden: 4242 10 10 stub-title (create 5 12))"
  said; assert_output --partial "tmux send-keys -t demo-1 -l echo hello world"
  ln -sf "$WFX/win.sh" "$T/win.sh"
  run /bin/bash "$T/term-close.sh" demo-1 4242
  said; assert_output "win.sh close 4242
tmux kill-session -t demo-1"
}

# why: branch wsl/wt-profile.py:main
@test "smoke wsl-profile: only this distro's Windows Terminal profile gets tmux-quad and the font" {
  local wt="$W/windows-terminal.json"
  cp "$FIX/wsl-tools/windows-terminal.json" "$wt"
  run python3 "$REPO/wsl/wt-profile.py" "$wt" Ubuntu "wsl.exe -d Ubuntu -- tmux-quad" "Test Nerd Font"
  assert_success
  assert_output --partial "Windows Terminal Ubuntu profile now runs tmux-quad in Test Nerd Font"
  run python3 -c 'import json,sys
s = json.load(open(sys.argv[1], encoding="utf-8")); p = {x["guid"]: x for x in s["profiles"]["list"]}
print(s["defaultProfile"], p["{ubuntu-guid}"]["commandline"], "commandline" in p["{debian-guid}"], p["{impostor-guid}"]["commandline"])' "$wt"
  assert_output --partial "{powershell-guid} wsl.exe -d Ubuntu -- tmux-quad False cmd.exe"
}

# why: branch bin/tmux-quad:new-session
@test "smoke terminal-setup: opening the Claude terminal shows four panes" {
  ! on_windows || skip "Windows Git Bash has no tmux"
  unset CLAUDE_CONFIG_DIR TMUX TMUX_PANE
  local real; real="$(command -v tmux)"
  TQ="$(mktemp -d "${TMPDIR:-/tmp}/tq.XXXXXX")"   # short: a socket path has a length limit
  mkdir -p "$W/bin"
  # the real tmux on a server of this test's own, detached because a test has no terminal
  printf '#!/bin/sh\nif [ "$1" = new-session ]; then shift; set -- new-session -d -x 200 -y 50 "$@"; fi\nexec "%s" -S "%s/s" -f /dev/null "$@"\n' \
    "$real" "$TQ" >"$W/bin/tmux"
  chmod +x "$W/bin/tmux"
  PATH="$W/bin:$PATH" SHELL=/bin/sh without_bats_fds bash "$REPO/bin/tmux-quad" >"$W/quad.log" 2>&1 </dev/null
  run "$real" -S "$TQ/s" list-panes -a -F pane
  assert_output "$(printf 'pane\npane\npane\npane')"
}

# ---- the evaluator's window tools -----------------------------------------------------------------------------
evaluator_tools() {   # the common and macOS tools side by side, as an installed ~/.claude/local-tools on a Mac has them
  T="$W/tools"; mkdir -p "$T" "$W/state/tr"; STARTED="$W/"
  ln -s "$REPO"/local-tools/common/*.* "$REPO"/local-tools/macos/*.* "$T/"
  export EVSHOW_STATE="$W/state" EVSHOW_TOOLS="$T"
}
tell() {   # tell <json of one content item>: a line in the transcript the readiness watcher follows
  printf '{"timestamp":"%s","message":{"content":[%s]}}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" >>"$EVSHOW_STATE/tr/s.jsonl"
}
asked() { [ "$(grep -c '^question emitted' "$EVSHOW_STATE/log")" -ge "$1" ]; }
# answered <n> <answer>: the watcher reads question <n> and its answer, and opens the item
answered() {
  wait_until 20 grep -q "watcher: following .* for the $3 answer" "$EVSHOW_STATE/log" || fail "no watcher: $(cat "$EVSHOW_STATE/log")"
  local i   # a question written just as the watcher notes the file's end is written again
  for i in 1 2 3 4 5; do tell "{\"type\":\"tool_use\",\"name\":\"AskUserQuestion\",\"id\":\"q$1\"}"; wait_until 2 asked "$1" && break; done
  tell "{\"type\":\"tool_result\",\"tool_use_id\":\"q$1\",\"content\":\"User has answered: \\\"Q\\\"=\\\"$2\\\"\"}"
  wait_until 30 test -e "$EVSHOW_STATE/done"
  run without_bats_fds bash "$T/evshow.sh" wait 20
}

# why: branch local-tools/common/evshow.sh:arm
@test "smoke evaluator-tools: after a Yes each item is shown in turn and the last one is closed" {
  ! on_windows || skip "the evaluator's readiness watcher needs tools Windows Git Bash lacks"
  evaluator_tools
  export EVSHOW_TRANSCRIPTS="$W/state/tr" EVSHOW_WIN="$FIX/evaluator-tools/win-stub.sh" EVSHOW_OS=mac
  : >"$W/state/tr/s.jsonl"
  run without_bats_fds bash "$T/evshow.sh" arm first "item-a x1" "item-b x2"
  assert_output --partial "armed first 'item-a x1'"
  answered 1 Yes first
  assert_output --partial "shown: 1001 item-a x1 mode=firefox"
  answered 2 Works next
  assert_output --partial "shown: 1002 item-b x2 mode=firefox"
  assert_output --partial "LAST item"
  run bash "$T/evshow.sh" end
  assert_output --partial "now unchanged"
  run cat "$W/state/calls"
  a_line '^start item-a x1 0 0 0 0 5 0 0 0 0 '
  a_line '^next 1001 item-b x2 '
  a_line '^close 1002'
  run bash "$T/evshow.sh" disarm
  assert_success
}

# why: branch local-tools/macos/win.sh:start
@test "smoke evaluator-tools: the Mac tools open a file and a terminal as pages in a Firefox of their own" {
  ! on_windows || skip "the macOS window tools need tmux and process tools Windows Git Bash lacks"
  evaluator_tools
  cp -R "$FIX/evaluator-tools/Firefox.app" "$W/Firefox.app"
  export EVSHOW_TMUX="$FIX/evaluator-tools/tmux-stub.sh" EVSHOW_OPEN="$FIX/evaluator-tools/open-stub.sh" TMUX_PANE=%7
  export EVSHOW_FIREFOX_APP="$W/Firefox.app" TMUX_LOG="$W/tmux.log" FF_LOG="$W/ff.log" OPEN_LOG="$W/open.log"
  : >"$TMUX_LOG"; : >"$FF_LOG"; : >"$OPEN_LOG"
  printf 'line one\nline two\n' >"$W/notes a.txt"
  run bash "$T/file-page.sh" "$W/notes a.txt"
  assert_success
  local page="${output#page: }" title
  title="${page#*|}"; page="${page%%|*}"
  grep -q 'line two' "$page"
  run without_bats_fds bash "$T/win-app.sh" --hidden --title "$title" firefox -new-window "$page"
  assert_success
  run without_bats_fds bash "$T/term-open.sh" term-1 "$W" 'echo hi'
  assert_success
  without_bats_fds bash "$T/win.sh" start "$title" 734 30 706 789 5 0 30 734 789 2222 "$W/pic.png" >"$W/out" 2>&1
  run cat "$W/out"
  a_line "^shown: 1001 .*mode=firefox"
  a_line_in "$FF_LOG" "-new-window .*/notes_a.txt"
  without_bats_fds bash "$T/win.sh" next 1001 term-1 734 30 706 789 5 2222 "" 0 30 734 789 >"$W/out" 2>&1
  run cat "$W/out"
  a_line "^shown: 1002 term-1 mode=firefox"
}
a_line_in() { grep -q -- "$2" "$1" || fail "no line in $1 holds: $2: $(cat "$1")"; }

# ---- pictures --------------------------------------------------------------------------------------------------
# why: branch local-tools/common/phone-shot.sh:md|screens
@test "smoke phone-pictures: a Markdown file and an eval become pages whose pictures and screens are in place" {
  local c="$REPO/local-tools/common" cap="$REPO/local-tools/common"
  mkdir -p "$W/bin" "$W/report"
  # both picture takers (node, and on a Mac phone-bidi.py beside the tool) are stand-ins that keep the page they get
  printf '#!/bin/bash\ncp "${3#file://}" "$2.html"\n' >"$W/bin/node"; chmod +x "$W/bin/node"
  if on_mac; then
    cap="$W/cap"; mkdir "$cap"; cp "$c/phone-shot.sh" "$c/md2html.py" "$c/md2screens.py" "$cap/"
    printf 'import shutil, sys\nshutil.copy(sys.argv[2][len("file://"):], sys.argv[1] + ".html")\n' >"$cap/phone-bidi.py"
  fi
  printf '# Run\n\n![screen 1](report/01.png)\n' >"$W/REPORT.md"
  cat >"$W/EVAL.md" <<'MD'
# Eval — 2026-12-09 — Notes app saves on every key
Verdict: rerun worker

**Answer:** The work goes back to the worker, because 1 of 2 criteria failed.

## Criteria
**Answer:** 1 of 2 criteria pass.

- [x] The page saved a note on every key. <!-- PASS R1 -->
- [ ] The note list forgets the last note. <!-- FAIL R2 -->
MD
  cd "$W"
  PATH="$W/bin:$PATH" run "$cap/phone-shot.sh" "$W/md" md REPORT.md
  assert_success
  output="$(<"$W/md.html")"
  assert_output --partial '<base href="file://'
  assert_output --partial '<img alt="screen 1" src="report/01.png">'
  PATH="$W/bin:$PATH" run "$cap/phone-shot.sh" "$W/eval" screens EVAL.md
  assert_success
  output="$(<"$W/eval.html")"
  assert_output --partial '<div class="bar">Eval 2026-12-09 - 2 of 2</div><h1>Criteria</h1><p class="ans"><b>Answer:</b> 1 of 2 criteria pass.</p>'
  refute_output --partial 'R2'
  run python3 "$c/md2screens.py" --check EVAL.md
  assert_output --partial "screens: 2, each opening with its Answer"
}

# why: branch local-tools/common/phone-shot.sh:html
@test "smoke phone-pictures: the real browser draws a three-screen page as three phone-wide pictures" {
  ! on_windows || skip "phone-shot.sh takes its pictures with Playwright or the Mac's Firefox, which the Windows runner lacks"
  printf '<!doctype html><meta name="viewport" content="width=device-width"><style>html,body{margin:0}div{height:2300px;background:linear-gradient(#fff,#36c)}</style><div>three</div>' >"$W/three.html"
  STARTED="$W/tmp/phone-ff-"; mkdir "$W/tmp"
  HOME="$REAL_HOME" TMPDIR="$W/tmp" run without_bats_fds "$REPO/local-tools/common/phone-shot.sh" "$W/three" html "$W/three.html"
  case "$output" in *" 780x"*) ;; *) on_mac || skip "phone-shot.sh has no Playwright here" ;; esac
  a_line "^png $W/three-p1.png 780x1688$"
  a_line "^png $W/three-p2.png 780x1688$"
  a_line "^png $W/three-p3.png 780x1224$"
}

# why: branch local-tools/common/phone-shot.sh:PHONE_FALLBACK_FIREFOX
@test "smoke phone-pictures: without Playwright a headless Firefox with a profile of its own takes the picture" {
  case "$OSTYPE" in linux*) ;; *) skip "only Linux and WSL have this fallback" ;; esac
  echo '<!doctype html><p>page</p>' >"$W/p.html"
  export PHONE_FALLBACK_FIREFOX="$FIX/phone/fallback-firefox" FF_ARGS_LOG="$W/args"
  run without_bats_fds env PATH=/usr/bin:/bin bash "$REPO/local-tools/common/phone-shot.sh" "$W/a" html "$W/p.html"
  a_line "^png $W/a.png 390x844$"
  a_line_in "$W/args" '^--no-remote$'
  a_line_in "$W/args" '^--profile$'
}

# why: branch local-tools/macos/phone-bidi.py:PHONE_KEEP
@test "smoke phone-mac-tool: two pictures come from one Firefox start and --stop ends it" {
  ! on_windows || skip "the Mac picture tool locks its folder with fcntl"
  local bidi="$REPO/local-tools/macos/phone-bidi.py" n pid
  export PHONE_FIREFOX_APP="$FIX/phone/BidiFirefox.app" BIDI_FF_LOG="$W/ff.log" TMPDIR="$W/tmp" PHONE_SETTLE_MS=0 PHONE_KEEP="$W/keep"
  STARTED="$W/keep"; mkdir "$W/tmp"; : >"$BIDI_FF_LOG"
  for n in a b; do
    run without_bats_fds python3 "$bidi" "$W/$n" "http://127.0.0.1:9/$n"
    assert_output "png $W/$n.png 780x240"
  done
  assert_equal "$(grep -c '^start' "$BIDI_FF_LOG")" 1
  pid="$(sed -n 's/^start //p' "$BIDI_FF_LOG")"
  run python3 "$bidi" --stop "$W/keep"
  assert_success
  wait_until 3 eval "! kill -0 $pid" || fail "the kept Firefox $pid is still running"
}
