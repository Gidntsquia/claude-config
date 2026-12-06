#!/usr/bin/env bats
# Moved here from test/quick/test-run.bats: over 5 s there (docs/test-speed.md lists each test).
# The runner itself: what makes `PASS <n> tests` trustworthy.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: writes test/results/times.txt, one <seconds> <file> line per test file, slowest first" {
  put fast.bats true
  put slow.bats "python3 -c 'import threading; threading.Event().wait(2)'"
  suite
  assert_success
  run cat "$R/test/results/times.txt"
  # Windows needs seconds to start bats at all: the lines are checked for their shape and order, not for a fast file
  assert_equal "$(printf '%s\n' "$output" | sed 's/^[0-9][0-9]* //' | sort | tr '\n' ',')" "test/quick/fast.bats,test/quick/slow.bats,"
  assert_equal "$(printf '%s\n' "$output" | sort -k1,1nr -k2)" "$output"
  [ "$(printf '%s\n' "$output" | sed -n 's/^\([0-9][0-9]*\) test\/quick\/slow.bats$/\1/p')" -ge 2 ]
}
