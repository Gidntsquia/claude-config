#!/usr/bin/env bats
# not on Windows: the macOS window tools need tmux and process tools Windows Git Bash lacks
# The macOS window tools (local-tools/macos) with stand-ins for Firefox, tmux and `open`: what is opened for each
# kind of item, what is closed, what happens when Firefox is missing or dies, and what ending a run leaves.
# This file: failed opens, screen capture, the watcher, line ranges.

load ../helpers/common
load ../helpers/evaluator-tools
load ../helpers/evaluator-macos

# bats test_tags=feature:evaluator-tools
@test "a Firefox that exits at once is reported quickly and the page opens in your browser" {
  export FF_DIE=1
  file_item
  evo "$M/win.sh" show "$PT"
  # well under the 10 s a live Firefox is given
  printf '%s\n' "$(line1 "$out")" | grep -qE '^firefox failed: Firefox \(pid [0-9]+\) exited [0-4]\.[0-9] s after its start'
  has "$out" "shown: 1001 $PT mode=browser"
  assert_equal "$(cat "$OPEN_LOG")" "$PF"
  [ ! -e "$D/ffprof/1001" ]
}

# bats test_tags=feature:evaluator-tools
@test "when neither Firefox nor your browser opens, the failure says why" {
  export FF_DIE=1 OPEN_FAIL="No application knows how to open it"
  file_item
  evo "$M/win.sh" show "$PT"
  assert_equal "$rc" 1
  assert_equal "$(printf '%s\n' "$out" | tail -n 1)" "not shown: open: No application knows how to open it"
}

# bats test_tags=feature:evaluator-tools
@test "a terminal item whose session is gone is not shown and says what tmux said" {
  export TMUX_FAIL="can't find session: gone"
  evo "$M/term-open.sh" "gone-$$" "$W"
  evo "$M/win.sh" show "gone-$$"
  assert_equal "$rc" 1
  has "$out$(cat "$W/err")" "not shown: tmux: can't find session: gone"
  assert_equal "$(cat "$FF_LOG")" ""
}

# bats test_tags=feature:evaluator-tools
@test "screen capture on a Mac says it did not capture" {
  evo "$M/screen-capture.sh" x
  assert_equal "$rc" 1
  has "$out$(cat "$W/err")" "not captured: "
}

# bats test_tags=feature:evaluator-tools
@test "an answer other than Yes to the readiness question shows nothing" {
  export EVSHOW_TRANSCRIPTS="$D/tr" EVSHOW_WIN="$EVT_FIX/win-stub.sh" EVSHOW_OS=mac
  mkdir -p "$D/tr"; : > "$D/tr/s.jsonl"
  evo "$T/evshow.sh" arm first "item-a x1" "item-b x2"
  assert_equal "$rc" 0
  evt_question q1 first "$D/tr/s.jsonl" "$D"
  evt_answer q1 "Not yet" "$D/tr/s.jsonl"
  wait_until 20 watcher_judged
  run cat "$D/log"
  assert_output --partial "watcher: answer was not Yes"
  assert_file_not_exist "$D/answer"
  run cat "$D/calls"
  refute_output --partial "start"
}

# bats test_tags=feature:evaluator-tools
@test "the page of a line range starts with the first line asked for" {
  printf 'line one\nline two\nline three\nline four\nline five\n' > "$W/five.txt"
  evo "$LT/common/file-page.sh" "$W/five.txt" 2-4
  assert_equal "$rc" 0
  local pg=${out#page: }
  run cat "${pg%%|*}"
  assert_output --partial '<span class="note">lines 2-4</span>'
  assert_output --partial '<span class="n">2</span>line two'
  assert_output --partial '<span class="n">4</span>line four'
  refute_output --partial 'line one'
  refute_output --partial 'line five'
}
