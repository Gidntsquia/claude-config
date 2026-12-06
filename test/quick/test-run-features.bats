#!/usr/bin/env bats
# The runner and the feature list: every test tagged, every feature tested, skips counted.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: a list whose features all have tests passes and says how many it counted" {
  tagged a.bats alpha 2
  tagged b.bats beta 1
  own "# comment" "alpha | A" "beta | B"
  suite
  assert_success
  assert_line "features: 2 features, 3 tests, every feature has one"
}

# bats test_tags=feature:test-runner
@test "test/run: a new tagged test passes with no other file edited, and so does deleting one" {
  tagged a.bats alpha 2
  own "alpha | A"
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
@test "test/run: deleting a feature's last test fails the run and names the feature" {
  tagged a.bats alpha 1
  own "alpha | A" "beta | B"
  suite
  assert_failure 1
  assert_line "features: beta has no test"
  assert_line "FAILED features: beta has no test"
}

# bats test_tags=feature:test-runner
@test "test/run: a test with no feature tag, or an id the list lacks, fails the run" {
  tagged a.bats alpha 1
  printf '@%s "bare" {\n  true\n}\n' test >"$R/test/quick/b.bats"
  tagged c.bats stray 1
  own "alpha | A"
  suite
  assert_failure 1
  assert_output --partial "features: test/quick/b.bats:1: a test with no feature tag"
  assert_output --partial "features: test/quick/c.bats:2: feature:stray names an id that is not in test/features.txt"
}

# bats test_tags=feature:test-runner
@test "test/run: a bad line, a row with a third column and a double id each fail the run" {
  tagged a.bats alpha 1
  own "alpha | A" "gamma" "alpha | A again" "delta | D | feature:delta=1"
  suite
  assert_failure 1
  assert_output --partial "features: test/features.txt:2: wanted"
  assert_output --partial "features: alpha: listed twice"
  assert_output --partial "features: test/features.txt:4: wanted"
}

# bats test_tags=feature:test-runner
@test "test/run: a missing features.txt fails the run" {
  tagged a.bats alpha 1
  : >"$R/own-list"
  suite
  assert_failure 1
  assert_output --partial "features: test/features.txt is missing"
}

# bats test_tags=feature:test-runner
@test "test/run: a pytest file's test functions count for the feature its comment names" {
  tagged a.bats alpha 1
  mkdir -p "$R/skills/s/tests"
  printf '# feature:%s\ndef test_one():\n    pass\ndef test_two():\n    pass\n' py >"$R/skills/s/tests/test_s.py"
  own "alpha | A" "py | P"
  suite
  assert_line "features: 2 features, 3 tests, every feature has one"
  own "alpha | A"
  suite
  assert_failure 1
  assert_output --partial "features: skills/s/tests/test_s.py: feature:py names an id that is not in test/features.txt"
}

# bats test_tags=feature:test-runner
@test "assertions: --regexp reads the output as one string, the line helpers read it line by line" {
  output="$(printf 'first\nnot ok 2')"
  refute_output --regexp '^not ok '
  assert_output --regexp 'not ok [0-9]$'
  assert_a_line_matches '^not ok '
  refute_a_line_matches '^second'
  run assert_a_line_matches '^second'
  assert_failure
  output="$(printf 'first\nnot ok 2')"
  run refute_a_line_matches '^not ok '
  assert_failure
}

# bats test_tags=feature:test-runner
@test "test/run: skipped tests are counted on a line of their own" {
  put a.bats true
  put b.bats 'skip "macOS only"'
  suite
  assert_success
  assert_a_line_matches '^skipped 1 '
  assert_equal "$(last_line)" "PASS 2 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: a quick test skipped for a missing tool is a failure" {
  put a.bats 'skip "node missing"'
  suite
  assert_failure 1
  assert_output --partial "test/quick/a.bats: 1 skipped for a missing tool"
  assert_equal "$(last_line)" "FAIL 1 of 1"
}

# bats test_tags=feature:test-runner
@test "test/run: a machine test may skip for a missing tool" {
  mkdir -p "$R/test/machine"
  put a.bats 'skip "node missing"'
  list
  mv "$R/test/quick/a.bats" "$R/test/machine/a.bats"
  : > "$R/own-list"
  suite machine --release
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: on Windows a file marked 'not on Windows' has its tests counted as skipped without starting bats" {
  printf '# not on Windows: needs tmux\n# bats file_%s=feature:x\n@%s "first one" {\n  false\n}\n@%s "second" { false; }\n' tags test test >"$R/test/quick/a.bats"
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
