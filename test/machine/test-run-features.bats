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

# bats test_tags=feature:test-runner
@test "test/run: a pytest file's test functions count for the feature its comment names" {
  tagged a.bats alpha 1
  mkdir -p "$R/skills/s/tests"
  printf '# feature:%s\ndef test_one():\n    pass\ndef test_two():\n    pass\n' py >"$R/skills/s/tests/test_s.py"
  own "alpha | A | -" "py | P | -"
  suite
  assert_line "features: 2 features, 3 tests, every feature has one"
  own "alpha | A | -"
  suite
  assert_failure 1
  assert_output --partial "features: skills/s/tests/test_s.py: feature:py names an id that is not in test/features.txt"
}

# bats test_tags=feature:test-runner
@test "test/run: on Windows a file marked 'not on Windows' has its tests counted as skipped without starting bats" {
  printf '# core\n# not on Windows: needs tmux\n# bats file_%s=feature:x\n@%s "first one" {\n  false\n}\n@%s "second" { false; }\n' tags test test >"$R/test/quick/a.bats"
  put b.bats true
  suite TEST_UNAME=MINGW64_NT-10.0 --
  assert_success
  assert_line "ok 1 first one # skip needs tmux"
  assert_line "ok 2 second # skip needs tmux"
  assert_output --partial "skipped 2 ("
  assert_equal "$(last_line)" "PASS 3 tests"
  suite TEST_UNAME=Darwin --
  assert_failure 1
  assert_equal "$(last_line)" "FAIL 2 of 3"
}
