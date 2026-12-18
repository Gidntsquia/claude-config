#!/usr/bin/env bats
# The runner itself: what makes `PASS <n> tests` trustworthy. The quickest of its tests, which a change run of the
# runner starts; the slower ones are in test-run-times, -features and -release.bats, each marked `# heavy:`.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: an unknown tier and the old modes print the usage and exit 2" {
  usage_for "bogus" "--faults" "--faults x" "--report" "all --report" "--agree f"
}

# bats test_tags=feature:test-runner
@test "test/run: every run ends with its seconds and its slowest files above the result, and TEST_MAX_RUN_S fails nothing" {
  put a.bats true
  suite TEST_MAX_RUN_S=0
  assert_success
  assert_equal "$(printf '%s\n' "$output" | tail -n 2 | head -n 1 | sed -E 's/[0-9]+\.[0-9]/N/g')" "time: N s; slowest: test/quick/a.bats N"
  assert_equal "$(last_line)" "PASS 1 tests"
}

# bats test_tags=feature:test-runner
@test "test/run --test: only the tests whose name holds the words run, with no lint or feature list; no such name exits 2" {
  printf '# core\n# bats file_%s=feature:x\n@%s "the first case" {\n  true\n}\n@%s "another one" {\n  false\n}\n' tags test test >"$R/test/quick/a.bats"
  put b.bats false
  suite --test "first case"
  assert_success
  assert_line "ok 1 the first case"
  refute_output --partial "another one"
  refute_output --partial "lint:"
  refute_output --partial "b.bats"
  assert_equal "$(last_line)" "PASS 1 tests"
  suite --test "no such words"
  assert_failure 2
  assert_output --partial "test/run: no test's name holds: no such words"
}

# bats test_tags=feature:test-runner
@test "test/run: a quick test skipped for a missing tool is a failure" {
  put a.bats 'skip "node missing"'
  suite
  assert_failure 1
  assert_output --partial "test/quick/a.bats: 1 skipped for a missing tool"
  assert_equal "$(last_line)" "FAIL 1 of 1"
}
