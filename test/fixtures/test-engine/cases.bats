#!/usr/bin/env bats
# Read by test/quick/test-engine.bats: one case for each way a test passes, fails or is skipped. bats and
# test/lib/fastbats must give every test here the same verdict. Not a test file of this repo.
# bats file_tags=feature:x

setup_file() {
  export EXPORTED=1
  NOT_EXPORTED=1
}
setup() { echo "setup said this"; }
teardown() { [ ! -f "$BATS_TEST_TMPDIR/break-teardown" ]; }

@test "passes" { echo hi; [ "$EXPORTED" = 1 ]; }
# bats test_tags=feature:y
@test "fails in the middle" {
  echo before
  false
  echo after
}
@test "skips" { skip "no tool"; }
@test "run keeps status, output and lines" {
  run sh -c 'echo a; echo; echo b; exit 3'
  [ "$status" -eq 3 ]
  [ "${lines[1]}" = b ]
  [ "${#lines[@]}" -eq 2 ]
}
@test "fails on its last line" { [ 1 = 2 ]; }
@test "a failed command substitution fails" { x=$(false); echo "not reached"; }
@test "a failure inside a condition does not" { false || true; if false; then :; fi; ! false; echo ok; }
@test "only exported variables leave setup_file" { [ -z "${NOT_EXPORTED:-}" ]; }
@test "leaving with exit 0 before the last line fails" {
  exit 0
  true
}
@test "a failing teardown fails a passing test" { : >"$BATS_TEST_TMPDIR/break-teardown"; }
@test "a failure in a function the test calls fails" {
  inner() { false; echo "not reached"; }
  inner
  true
}
@test "run after a failure in run goes on" { run false; [ "$status" -eq 1 ]; run true; [ "$status" -eq 0 ]; }
@test "a name with \"quotes\" and a # sign" { true; }
@test "each test has its own folder and the file's folder" {
  [ -d "$BATS_TEST_TMPDIR" ] && [ -d "$BATS_FILE_TMPDIR" ] && [ -d "$BATS_RUN_TMPDIR" ]
  [ -z "$(ls -A "$BATS_TEST_TMPDIR")" ]
  [ "${BATS_TEST_FILENAME##*/}" = cases.bats ] && [ "$BATS_TEST_DIRNAME" = "${BATS_TEST_FILENAME%/*}" ]
}
