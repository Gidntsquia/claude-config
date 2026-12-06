# Shared by the evaluator-macos*.bats files: setup and stand-ins (split so each file ends in seconds).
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

watcher_judged() { grep -qE 'watcher: (answer was not Yes|answer seen)' "$D/log"; }
