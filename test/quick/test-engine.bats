#!/usr/bin/env bats
# bats file_tags=feature:test-runner
# test/lib/fastbats, which runs the quick files on the user's machine without bats: it gives each test the verdict
# bats gives it, and test/run picks it only outside CI and a release.
load ../helpers/common
load ../helpers/test-run

# What bats itself says of the same cases, and the runs that must use bats, are in test/machine/test-engine.bats.

@test "fastbats gives every case its verdict: failures, skips, teardown, setup_file, run" {
  local f="test/fixtures/test-engine/cases.bats"
  cd "$REPO"
  run bash test/lib/fastbats "$f"
  assert_failure
  assert_equal "$(verdicts "$output" | sed -E 's/ [0-9]+ .*//' | tr '\n' ' ')" "$ENGINE_CASES"
  printf '%s\n' "$output" | grep -qE '^ok 3 skips in [0-9]+ms # skip no tool$'
  assert_line "# (in test file $f, line 17)"
  assert_line "# before"
  refute_output --partial "# after"
  assert_output --partial "# teardown failed (in test file $f, line 11)"
}

@test "fastbats --filter-tags runs only the tests with the tag, numbered from 1" {
  cd "$REPO"
  run bash test/lib/fastbats --filter-tags feature:y test/fixtures/test-engine/cases.bats
  assert_failure
  assert_line "1..1"
  printf '%s\n' "$output" | grep -qE '^not ok 1 fails in the middle in [0-9]+ms$'
}

@test "test/run: a plain run starts no bats for a quick file" {
  put a.bats '[ -z "${BATS_LIBEXEC:-}" ]'
  suite TEST_ENGINE= --
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
}
