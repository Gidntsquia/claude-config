#!/usr/bin/env bats
# not on Windows: the macOS window tools need tmux and process tools Windows Git Bash lacks
# The macOS window tools (local-tools/macos) with stand-ins for Firefox, tmux and `open`: what is opened for each
# kind of item, what is closed, what happens when Firefox is missing or dies, and what ending a run leaves.
# This file: what a show leaves alone, refusals, Firefox missing.

load ../helpers/common
load ../helpers/evaluator-tools
load ../helpers/evaluator-macos

# bats test_tags=feature:evaluator-tools
@test "showing an item takes no screenshot and does not use the default browser" {
  file_item
  start1
  assert_equal "$(line1 "$out")" "shown: 1001 $T1 mode=firefox"
  assert_file_not_exist "$W/pic.png"
  assert_equal "$(cat "$OPEN_LOG")" ""
}

# bats test_tags=feature:evaluator-tools
@test "restoring the desktop on a Mac says nothing changed" {
  evo "$M/win.sh" setwin 2222 0 0 1440 900 0
  assert_equal "$out" "now unchanged"
}

# bats test_tags=feature:evaluator-tools
@test "win.sh refuses a window that is not this session's, an unknown item and an unknown command" {
  # refused <exit code> <words it says> <win.sh arguments>
  refused() {
    local want="$1" say="$2"; shift 2
    echo "case: $*"
    evo "$M/win.sh" "$@"
    assert_equal "$rc" "$want"
    has "$out$(cat "$W/err")" "$say"
  }
  refused 1 "refused: window 4242 was not opened by this session" close 4242
  refused 1 "not shown: no window matches" show nothing-here 1 2 3 4
  refused 2 "" bogus
}

# bats test_tags=feature:evaluator-tools
@test "the Firefox path is the program inside the app, or open when Firefox is not installed" {
  local c
  for c in "Firefox.app|$W/Firefox.app/Contents/MacOS/firefox" "no-Firefox.app|open"; do
    echo "case: ${c%%|*}"
    export EVSHOW_FIREFOX_APP="$W/${c%%|*}"
    evo "$M/win-app.sh" --path firefox
    assert_equal "$out" "${c#*|}"
  done
}

# bats test_tags=feature:evaluator-tools
@test "without Firefox installed the page opens in your default browser and says why" {
  export EVSHOW_FIREFOX_APP="$W/no-Firefox.app"
  file_item
  evo "$M/win.sh" show "$PT" 734 30 706 789
  assert_equal "$rc" 0
  assert_equal "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" 3
  assert_equal "$(line1 "$out")" "firefox failed: $W/no-Firefox.app is not installed"
  assert_equal "$(printf '%s\n' "$out" | sed -n 2p)" "shown: 1001 $PT mode=browser"
  assert_equal "$(cat "$OPEN_LOG")" "$PF"
}

# bats test_tags=feature:evaluator-tools
@test "closing a page that went to your browser leaves it there" {
  export EVSHOW_FIREFOX_APP="$W/no-Firefox.app"
  file_item
  evo "$M/win.sh" show "$PT" 734 30 706 789
  evo "$M/win.sh" close 1001
  has "$out" "closed: 1001 (the page stays in your browser"
}
