#!/usr/bin/env bats
# What keeps the suite fast: the long commands run only with --release (or in CI), a quick test or file over its
# time limit fails the run, and the files run one at a time.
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

# wsl_repo: a quick file, and a test/wsl file that leaves `ran` when it runs
wsl_repo() {
  mkdir -p "$R/test/wsl"
  put a.bats true
  printf '# bats file_%s=feature:x\n@%s "in wsl" {\n  touch "$BATS_TEST_DIRNAME/../../ran"\n}\n' tags test >"$R/test/wsl/real.bats"
}

# One inner run a test: on Windows three in one test took 15.2 s of its 15 s (run 50095495059).
# bats test_tags=feature:test-runner
@test "test/run wsl: release-only like docker" {
  wsl_repo
  suite wsl
  assert_failure 2
  assert_output "release-only: add --release"
  assert_file_not_exist "$R/ran"
}

# bats test_tags=feature:test-runner
@test "test/run wsl: is no part of all" {
  wsl_repo
  suite all --release
  assert_success
  assert_file_not_exist "$R/ran"
}

# bats test_tags=feature:test-runner
@test "test/run wsl: runs test/wsl with --release" {
  wsl_repo
  suite wsl --release
  assert_success
  assert_line "== wsl (1 files, 1 at a time)"
  assert_equal "$(last_line)" "PASS 1 tests"
  assert_file_exist "$R/ran"
}
