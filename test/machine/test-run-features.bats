#!/usr/bin/env bats
# Moved here from test/quick/test-run-features.bats: over 5 s there (docs/test-speed.md lists each test).
# The runner and the feature list: every test tagged, every feature tested, skips counted.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: a new tagged test passes with no other file edited, and so does deleting one" {
  tagged a.bats alpha 2
  own "alpha | A | -"
  suite
  assert_equal "$(last_line)" "PASS 2 tests"
  list_before="$(cat "$R/test/features.txt")"
  printf '# bats test_%s=feature:alpha\n@%s "a new case" {\n  true\n}\n' tags test >>"$R/test/quick/a.bats"
  suite
  assert_success
  assert_equal "$(last_line)" "PASS 3 tests"
  tagged a.bats alpha 1
  suite
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
  assert_equal "$(cat "$R/test/features.txt")" "$list_before"
}
