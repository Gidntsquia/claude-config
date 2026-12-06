#!/usr/bin/env bats
# Moved here from test/quick/evaluator-macos.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: the macOS window tools need tmux and process tools Windows Git Bash lacks
# The macOS window tools (local-tools/macos) with stand-ins for Firefox, tmux and `open`: what is opened for each
# kind of item, what is closed, what happens when Firefox is missing or dies, and what ending a run leaves.

load ../helpers/common
load ../helpers/evaluator-tools

setup() {
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) skip "the macOS window tools need tmux and process tools Windows Git Bash lacks";; esac
  evt_setup
  M="$LT/macos"
  cp -R "$EVT_FIX/Firefox.app" "$W/Firefox.app"
  FFBIN="$W/Firefox.app/Contents/MacOS/firefox"
  export EVSHOW_STATE="$W/state" EVSHOW_TOOLS="$T" EVSHOW_TMUX="$EVT_FIX/tmux-stub.sh" EVSHOW_OPEN="$EVT_FIX/open-stub.sh"
  export EVSHOW_FIREFOX_APP="$W/Firefox.app" TMUX_LOG="$W/tmux.log" FF_LOG="$W/ff.log" OPEN_LOG="$W/open.log" TMUX_PANE=%7
  unset FF_DIE FF_SLOW TMUX_FAIL OPEN_FAIL
  mkdir -p "$EVSHOW_STATE"
  : > "$TMUX_LOG"; : > "$FF_LOG"; : > "$OPEN_LOG"
  D="$EVSHOW_STATE"
}

teardown() {
  if [ -n "${W:-}" ] && [ -x "${T:-/nonexistent}/evshow.sh" ] && [ -f "$W/state/log" ]; then evt "$T/evshow.sh" disarm >/dev/null 2>&1; fi
  evt_cleanup
}

# page <file-page.sh args>: register the page of a file; PT its title, PF the page, PO what win-app.sh printed
page() {
  local pg
  evo "$LT/common/file-page.sh" "$@"; [ "$rc" = 0 ] || return 1
  pg=${out#page: }; PT=${pg#*|}; PF=${pg%%|*}
  evo "$M/win-app.sh" --hidden --title "$PT" firefox -new-window "$PF"; PO=$out
  [ "$rc" = 0 ]
}

# the four kinds of item, registered in this order: 1001 a file, 1002 a terminal, 1003 a web address, 1004 own HTML
file_item() {
  F1="$W/notes a.txt"; printf 'line one\nline two\nline three\n' > "$F1"
  page "$F1" || return 1
  T1=$PT; P1=$PF
}
terminal_item() {
  TT="evtool-$$"
  evo "$M/term-open.sh" "$TT" "$W" 'echo hi'; [ "$rc" = 0 ]
}
web_item() {
  evo "$M/win-app.sh" --hidden --title "web k3" firefox -new-window "https://example.com/web%20k3"; [ "$rc" = 0 ]
}
own_item() {
  printf '<title>own k4</title>' > "$W/own k4.html"
  evo "$M/win-app.sh" --hidden --title "own k4" firefox "$W/own k4.html"; [ "$rc" = 0 ]
}
four_items() { file_item && terminal_item && web_item && own_item; }

item_pid() { cat "$D/item/$1.pid"; }
ff_last() { tail -n 1 "$FF_LOG"; }
died() { wait_until 5 gone "$1" || { echo "pid $1 is still running"; return 1; }; }
start1() { evo "$M/win.sh" start "$T1" 734 30 706 789 5 0 30 734 789 2222 "$W/pic.png"; }
next2() { evo "$M/win.sh" next 1001 "$TT" 734 30 706 789 5 2222 "" 0 30 734 789; }
user_process() {
  without_bats_fds bash "$EVT_FIX/user-process.sh" "$W/user.pid" >/dev/null 2>&1 &
  wait_until 10 test -s "$W/user.pid" || return 1
  USER_PID=$(cat "$W/user.pid")
}

# bats test_tags=feature:evaluator-tools
@test "a Firefox still running 10 seconds after its start counts as shown" {
  export FF_SLOW=1
  file_item
  t0=$SECONDS
  evo "$M/win.sh" show "$PT"
  took=$((SECONDS - t0))
  assert_equal "$(line1 "$out")" "shown: 1001 $PT mode=firefox"
  [ "$took" -ge 9 ] || { echo "printed after $took s"; return 1; }
  alive "$(item_pid 1001)"
}

# bats test_tags=feature:evaluator-tools
@test "a whole run on the Mac tools shows two items one after the other and ends with no Firefox left" {
  export EVSHOW_TRANSCRIPTS="$D/tr" EVSHOW_OS=mac
  mkdir -p "$D/tr"; TR="$D/tr/s.jsonl"; : > "$TR"
  user_process
  printf 'a\n' > "$W/a.txt"; printf 'b\n' > "$W/b.txt"
  page "$W/a.txt"; a=$PT
  page "$W/b.txt"; b=$PT
  evo "$T/evshow.sh" arm first "$a" "$b"; assert_equal "$rc" 0
  evt_question q0 first "$TR" "$D"
  evt_answer q0 Yes "$TR"
  wait_until 30 test -e "$D/done"
  evo "$T/evshow.sh" wait 20
  has "$out" "shown: 1001 $a"
  has "$out" "fired-by watcher"
  evt_question q1 next "$TR" "$D"
  evt_answer q1 Works "$TR"
  wait_until 30 test -e "$D/done"
  evo "$T/evshow.sh" wait 20
  has "$out" "shown: 1002 $b mode=firefox"
  second=$(item_pid 1002)
  alive "$second"
  evo "$T/evshow.sh" end
  has "$out" "now unchanged"
  died "$second"
  [ ! -e "$D/ffprof" ]
  assert_equal "$(evt_ff_count "$D")" 0
  evo "$T/evshow.sh" path shown
  assert_equal "$out" "no picture (macOS)"
  alive "$USER_PID"
}

watcher_judged() { grep -qE 'watcher: (answer was not Yes|answer seen)' "$D/log"; }

# bats test_tags=feature:evaluator-tools
@test "the next item closes the previous Firefox and deletes its profile" {
  file_item; terminal_item
  start1
  old=$(item_pid 1001)
  next2
  assert_equal "$(line1 "$out")" "shown: 1002 $TT mode=firefox"
  died "$old"
  [ ! -e "$D/ffprof/1001" ]
}

# bats test_tags=feature:evaluator-tools
@test "a web item is shown as its own address and the terminal page's Firefox is closed" {
  four_items
  evo "$M/win.sh" show "$TT" 1 2 3 4
  old=$(item_pid 1002)
  evo "$M/win.sh" show "web k3" 1 2 3 4
  assert_equal "$(line1 "$out")" "shown: 1003 web k3 mode=firefox"
  assert_equal "$(ff_last)" "-new-instance -profile $D/ffprof/1003 -new-window https://example.com/web%20k3"
  died "$old"
}

# bats test_tags=feature:evaluator-tools
@test "your own HTML file is shown as itself, in the only Firefox of the run" {
  four_items
  evo "$M/win.sh" show "web k3" 1 2 3 4
  evo "$M/win.sh" next 1003 "own k4" 1 2 3 4 5 2222
  assert_equal "$(line1 "$out")" "shown: 1004 own k4 mode=firefox"
  assert_equal "$(ff_last)" "-new-instance -profile $D/ffprof/1004 -new-window $W/own k4.html"
  assert_equal "$(evt_ff_count "$D")" 1
  assert_equal "$(cat "$OPEN_LOG")" ""
}

# bats test_tags=feature:evaluator-tools
@test "closing the items ends their tmux session, Firefox and profiles and kills nothing of yours" {
  four_items
  evo "$M/win.sh" show "own k4" 1 2 3 4
  shown=$(item_pid 1004)
  user_process
  # a stale pid file that now names a process of yours
  echo "$USER_PID" > "$D/item/1003.pid"
  evo "$M/term-close.sh" "$TT" 1002
  run grep -E "^kill-session -t $TT" "$TMUX_LOG"
  assert_success
  evo "$M/win.sh" close 1004
  assert_equal "$out" "closed: 1004"
  died "$shown"
  evo "$M/win.sh" close-cloaked
  [ ! -e "$D/ffprof" ]
  alive "$USER_PID"
}

# bats test_tags=feature:evaluator-tools
@test "a terminal item is shown as a page of the session's text with its colours kept" {
  file_item; terminal_item
  start1
  next2
  run grep -E "^capture-pane -e -p -S - -t =$TT:" "$TMUX_LOG"
  assert_success
  tp="$D/pages/term-1002.html"
  assert_equal "$(ff_last)" "-new-instance -profile $D/ffprof/1002 -new-window $tp"
  for want in '<span style="color:#c33">red words</span> then plain &lt;b&gt;' '<span style="color:#00ff00;font-weight:bold">bold green</span>' "<title>$TT</title>" '<header><b>terminal '; do
    grep -qF -- "$want" "$tp" || { echo "the page lacks: $want"; cat "$tp"; return 1; }
  done
}
