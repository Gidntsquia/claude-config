#!/usr/bin/env bats
# The runner itself: what makes `PASS <n> tests` trustworthy.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# usage_for <arguments>...: test/run with each refuses with its usage line
usage_for() {
  put a.bats true
  local args
  for args in "$@"; do
    echo "case: $args"
    # shellcheck disable=SC2086
    suite $args
    assert_failure 2
    assert_output --partial "usage: test/run "
  done
}

# bats test_tags=feature:test-runner
@test "test/run: an unknown tier and the old modes print the usage and exit 2" {
  usage_for "bogus" "--faults" "--faults x" "--report" "all --report" "--agree f"
}

# The two halves were one test: its 11 starts of test/run took 11.1 s of 15 s on Windows (run 50100928546).
# bats test_tags=feature:test-runner
@test "test/run: any extra argument prints the usage and exits 2" {
  usage_for "quick --repeat 2" "quick --seed 1" "--only" "--only x y" "quick machine"
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_TIMING=1 prints the milliseconds of each step and each file; without it no time line" {
  put a.bats true
  put b.bats true
  suite TEST_TIMING=1 CI=true
  assert_success
  local s
  for s in lint features records picking test/quick/a.bats test/quick/b.bats; do
    echo "case: $s"
    assert_equal "$(printf '%s\n' "$output" | grep -c -E "^time: $s [0-9]+$")" 1
  done
  suite CI=true
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -c "^time: " | cat)" 0
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_TIMING=1 names the slowest tests with their seconds, slowest first" {
  put a.bats true
  put b.bats "python3 -c 'import threading; threading.Event().wait(1.2)'"
  suite TEST_TIMING=1 CI=true
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -c -E '^time: slowest [0-9.]+ test/quick/[ab]\.bats: case$')" 2
  assert_equal "$(printf '%s\n' "$output" | grep -m1 '^time: slowest ' | sed -E 's/^time: slowest [0-9.]+ //')" "test/quick/b.bats: case"
}
