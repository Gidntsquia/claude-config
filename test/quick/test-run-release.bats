#!/usr/bin/env bats
# What keeps the suite fast: the long commands run only with --release (or in CI), a quick test or file over its
# time limit fails the run, and the files run one per core.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# waits <seconds>: a test body that takes that long (the lint refuses the usual word for it)
waits() { printf "python3 -c 'import threading; threading.Event().wait(%s)'" "$1"; }

# bats test_tags=feature:test-runner
@test "test/run: all, machine and docker without --release print release-only and exit 2, starting nothing" {
  local t
  mkdir -p "$R/test/machine" "$R/test/docker"
  put a.bats 'touch "$BATS_TEST_DIRNAME/../../ran"'
  cp "$R/test/quick/a.bats" "$R/test/machine/a.bats"
  cp "$R/test/quick/a.bats" "$R/test/docker/a.bats"
  for t in all machine docker; do
    echo "case: $t"
    suite "$t"
    assert_failure 2
    assert_output "release-only: add --release"
    assert_file_not_exist "$R/ran"
  done
}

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
@test "bin/release/faults and repeat without --release print release-only and exit 2, starting nothing" {
  fault_repo
  fault one "total 3" "total 4"
  put b.bats 'touch "$BATS_TEST_DIRNAME/../../ran"'
  local c
  for c in "faults" "faults x" "repeat 2"; do
    echo "case: $c"
    # shellcheck disable=SC2086
    tool $c
    assert_failure 2
    assert_output "release-only: add --release"
    assert_file_not_exist "$R/ran"
    assert_file_not_exist "$R/test/results/repeat.txt"
  done
  echo "case: CI=true repeat 1"
  tool repeat CI=true -- 1
  assert_success
  assert_equal "$(last_line)" "agreed 1 of 1"
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: each fault runs only the tests tagged with its feature, and says how many" {
  fault_repo
  mfile other.bats feature:y 'touch "$BATS_TEST_DIRNAME/../../other-ran"; false'
  features_are "x | one" "y | two"
  g add test && g commit -qm "a second feature"
  fault one "total 3" "total 4"
  fault two "total 3" "total 5"
  fault three "total 3" "sum 3"
  tool faults FAULT_LOGS="$BATS_TEST_TMPDIR/logs" -- --release x
  assert_success
  assert_line "x: each fault ran the 1 tests tagged feature:x (1 files)"
  assert_equal "$(last_line)" "caught 3 of 3"
  run cat "$BATS_TEST_TMPDIR"/logs/*.log
  refute_output --partial "other.bats"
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
@test "test/run: a test's time is not part of its name on a FAILED line" {
  put a.bats false
  suite
  assert_failure 1
  assert_line "FAILED x: case"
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
