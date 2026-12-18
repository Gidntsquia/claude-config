#!/usr/bin/env bats
# heavy: 3 s, most of it waiting for planted tests to take measurable time
# The runner itself: the times it prints, and the files it leaves to another system.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: any extra argument prints the usage and exits 2" {
  usage_for "quick --repeat 2" "quick --seed 1" "--only" "--only x y" "quick machine"
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_TIMING=1 prints the milliseconds of each step and each file; without it no such line" {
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
  assert_equal "$(printf '%s\n' "$output" | grep -c -E "^time: [^ ]+ [0-9]+$" | cat)" 0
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

# bats test_tags=feature:test-runner
@test "test/run: a file marked linux only is left out on another system and counted in one line" {
  put a.bats true
  printf '# core\n# linux only: nothing here differs by system\n# bats file_%s=feature:x\n@%s "linux case" {\n  true\n}\n' tags test >"$R/test/quick/l.bats"
  suite TEST_UNAME=Darwin
  assert_success
  assert_line "left to Linux: 1 files"
  refute_output --partial "linux case"
  assert_equal "$(last_line)" "PASS 1 tests"
  suite TEST_UNAME=Linux
  assert_success
  refute_output --partial "left to Linux"
  assert_equal "$(last_line)" "PASS 2 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_TIMES_OF prints every test of the named files with its seconds, and TEST_STARTS adds up a tool's start log per file" {
  put a.bats true
  put b.bats true
  printf '1500 b.bats\n500 b.bats\n250 other.bats\n' > "$R/starts"
  suite TEST_TIMES_OF="b.bats none.bats" TEST_STARTS="$R/starts"
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -c -E '^time: test [0-9.]+ test/quick/b\.bats: case$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -c '^time: test .*a\.bats')" 0
  assert_equal "$(printf '%s\n' "$output" | grep '^time: starts ' | sed -E 's/of [0-9.]+ s$/of N s/')" "time: starts test/quick/b.bats 2.0 s in 2 starts of N s"
  suite
  refute_output --partial "time: test "
  refute_output --partial "time: starts "
}
