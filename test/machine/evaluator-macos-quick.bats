#!/usr/bin/env bats
# not on Windows: the macOS window tools need tmux and process tools Windows Git Bash lacks
# The macOS window tools (local-tools/macos) with stand-ins for Firefox, tmux and `open`: what is opened for each
# kind of item, what is closed, what happens when Firefox is missing or dies, and what ending a run leaves.
# This file: registering items and the first show.

load ../helpers/common
load ../helpers/evaluator-tools
load ../helpers/evaluator-macos

# bats test_tags=feature:evaluator-tools
@test "registering a file item opens nothing yet and remembers the file" {
  file_item
  assert_equal "$PO" "hidden: 1001 0 0 $T1 (deferred)"
  run grep -x 'kind=file' "$D/item/1001"
  assert_success
  run grep -xF "target=$P1" "$D/item/1001"
  assert_success
}

# bats test_tags=feature:evaluator-tools
@test "win-app.sh refuses what it cannot register and says why" {
  : > "$W/real.html"
  # refused <exit code> <words it says> <win-app.sh arguments>
  refused() {
    local want="$1" say="$2"; shift 2
    echo "case: $*"
    evo "$M/win-app.sh" "$@"
    assert_equal "$rc" "$want"
    has "$out$(cat "$W/err")" "$say"
  }
  refused 2 "" --hidden firefox "$W/real.html"
  refused 1 "not hidden: no such file" --hidden --title z firefox /no/such.html
  refused 2 "not opened: VS Code is retired" code x
  refused 2 "" --hidden --title z wt
}

# bats test_tags=feature:evaluator-tools
@test "win.sh me names the tmux pane and no window geometry" {
  evo "$M/win.sh" me
  assert_equal "$(cat "$W/out" "$W/err")" "me: %7 0 0 0 0 0"
}

# bats test_tags=feature:evaluator-tools
@test "opening a terminal item starts a tmux session and defers the window" {
  file_item
  terminal_item
  assert_equal "$out" "opened $TT id=1002 (deferred)"
  run grep -F "new-session -d -s $TT -c $W" "$TMUX_LOG"
  assert_success
}

# bats test_tags=feature:evaluator-tools
@test "nothing is opened while items are only registered" {
  four_items
  run cat "$FF_LOG" "$OPEN_LOG"
  assert_success
  assert_output ""
  [ ! -e "$D/ffprof" ]
}

# bats test_tags=feature:evaluator-tools
@test "showing the first item starts its own Firefox on a fresh profile" {
  file_item
  start1
  assert_equal "$rc" 0
  assert_equal "$(line1 "$out")" "shown: 1001 $T1 mode=firefox"
  assert_equal "$(cat "$FF_LOG")" "-new-instance -profile $D/ffprof/1001 -new-window $P1"
  alive "$(item_pid 1001)"
}

# bats test_tags=feature:evaluator-tools
@test "the shown Firefox profile has no default-browser, welcome or restore prompt" {
  file_item
  start1
  for pref in '"browser.shell.checkDefaultBrowser", false' '"browser.aboutwelcome.enabled", false' '"browser.sessionstore.resume_from_crash", false'; do
    grep -qF "$pref" "$D/ffprof/1001/user.js" || { echo "no $pref"; return 1; }
  done
}
