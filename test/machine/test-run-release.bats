#!/usr/bin/env bats
# Moved here from test/quick/test-run-release.bats: over 5 s there (docs/test-speed.md lists each test).
# What keeps the suite fast: the long commands run only with --release (or in CI), a quick test or file over its
# time limit fails the run, and the files run one per core.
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
@test "test/run: a quick test over TEST_MAX_TEST_S fails the run with its name and its time" {
  put fast.bats true
  put slow.bats "$(waits 2)"
  suite TEST_MAX_TEST_S=1 --
  assert_failure 1
  assert_a_line_matches '^FAILED x: case took [2-9]\.[0-9] s \(limit 1 s\)$'
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED ')" 1
  assert_equal "$(last_line)" "FAIL 1 of 2"
  echo "case: the default limit is 5 s"
  suite
  assert_success
  assert_equal "$(last_line)" "PASS 2 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: a quick file over TEST_MAX_FILE_S fails the run with a FAILED time line" {
  put fast.bats true
  put slow.bats "$(waits 2)"
  suite TEST_MAX_FILE_S=1 --
  assert_failure 1
  assert_a_line_matches '^FAILED time: test/quick/slow\.bats took [2-9] s \(limit 1 s\)$'
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED ')" 1
  assert_equal "$(last_line)" "FAIL 1 of 3"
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
@test "test/run: runs as many files at a time as the machine has cores, unless TEST_JOBS says otherwise" {
  put a.bats true
  put b.bats true
  local cores
  cores="$(getconf _NPROCESSORS_ONLN 2>/dev/null || true)"
  case "$cores" in ''|*[!0-9]*) cores="$(python3 -c 'import os; print(os.cpu_count() or 4)')" ;; esac
  suite
  assert_success
  assert_line "== quick (2 files, $cores at a time)"
  suite TEST_JOBS=3 --
  assert_line "== quick (2 files, 3 at a time)"
}
