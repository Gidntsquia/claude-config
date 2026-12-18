#!/usr/bin/env bats
# Moved here from test/quick/test-run-release.bats: over 5 s there (docs/test-speed.md lists each test).
# What keeps the suite fast: the long commands run only with --release (or in CI), a quick test or file over its
# time limit fails the run, and the files run one at a time.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# waits <seconds>: a test body that takes that long (the lint refuses the usual word for it)
waits() { printf "python3 -c 'import threading; threading.Event().wait(%s)'" "$1"; }

# bats test_tags=feature:test-runner
@test "test/run: a release-only tier runs with --release, before or after the tier, and with CI=true" {
  mkdir -p "$R/test/machine"
  put a.bats true
  cp "$R/test/quick/a.bats" "$R/test/machine/a.bats"
  echo "case: machine --release"
  suite machine --release
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
  echo "case: --release all"
  suite --release all
  assert_success
  assert_equal "$(last_line)" "PASS 2 tests"
  echo "case: CI=true machine"
  suite CI=true -- machine
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: plain, quick and --only never ask for --release" {
  put a.bats true
  local args
  for args in "" "quick" "--only x" "quick --release"; do
    echo "case: test/run $args"
    # shellcheck disable=SC2086
    suite $args
    assert_success
    assert_equal "$(last_line)" "PASS 1 tests"
  done
}

# bats test_tags=feature:test-runner
@test "test/run: the time limits are for the quick tier; a slow machine test and --only pass" {
  mkdir -p "$R/test/machine"
  put slow.bats "$(waits 2)"
  cp "$R/test/quick/slow.bats" "$R/test/machine/slow.bats"
  put fast.bats true
  suite TEST_MAX_TEST_S=1 TEST_MAX_FILE_S=1 -- machine --release
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
  suite TEST_MAX_TEST_S=1 TEST_MAX_FILE_S=1 -- --only x
  assert_success
}

# bats test_tags=feature:test-runner
@test "test/run: runs one file at a time, so a run leaves the other cores free, unless TEST_JOBS says otherwise" {
  put a.bats true
  put b.bats true
  suite
  assert_success
  assert_line "== quick (2 files, 1 at a time)"
  suite TEST_JOBS=3 --
  assert_line "== quick (2 files, 3 at a time)"
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_BUDGET=1 holds the quick files' seconds to test/budget.txt, and says so without a number" {
  put a.bats true
  echo "case: no budget file"
  suite TEST_BUDGET=1 CI=true
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^budget: the quick files took [0-9]+ s; test/budget.txt holds no number$')" 1
  echo "case: under the budget"
  printf '# seconds\n100\n' >"$R/test/budget.txt"
  suite TEST_BUDGET=1 CI=true
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^budget: the quick files took [0-9]+ s of 100 s \(test/budget.txt\)$')" 1
  echo "case: over it"
  # bash 3.2 (macOS) has a clock of whole seconds: a file that waits 1.1 s passes a second's end on every system
  put a.bats "python3 -c 'import threading; threading.Event().wait(1.1)'"
  echo 0 >"$R/test/budget.txt"
  suite TEST_BUDGET=1 CI=true
  assert_failure
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^FAILED time: the quick files took [0-9]+ s \(budget 0 s, test/budget.txt\)$')" 1
  echo "case: without TEST_BUDGET"
  suite CI=true
  assert_success
  refute_output --partial "budget"
}
