#!/usr/bin/env bats
# The runner itself: what makes `PASS <n> tests` trustworthy.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: a looped test that fails names the case it stopped at, in brackets on its FAILED line" {
  put a.bats 'for c in "at 9pm" "in 2h" "at noon"; do echo "case: $c"; [ "$c" != "in 2h" ]; done'
  put b.bats 'echo "case: passes"; true'
  put c.bats 'echo "no case line"; false'
  suite
  assert_failure 1
  assert_line "FAILED x: case [in 2h]"
  assert_line "FAILED x: case"
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED ')" 2
  assert_equal "$(last_line)" "FAIL 2 of 3"
}

# bats test_tags=feature:test-runner
@test "test/run: a test file bats cannot read is a failure, not a pass" {
  put a.bats true
  printf '@%s "broken" {\n  if\n' test >"$R/test/quick/b.bats"
  suite
  assert_failure 1
  assert_a_line_matches '^FAIL [0-9]+ of [0-9]+$'
}

# bats test_tags=feature:test-runner
@test "test/run: bats dying part way through is a failure, not a pass" {
  put a.bats true
  put b.bats 'kill -9 "$(ps -o ppid= -p "$PPID" | tr -d " ")" "$PPID"'
  put c.bats true
  suite
  assert_failure 1
}

# bats test_tags=feature:test-runner
@test "test/run: an unknown tier, the old modes and any extra argument print the usage and exit 2" {
  put a.bats true
  local args
  for args in "bogus" "--faults" "--faults x" "--report" "all --report" "quick --repeat 2" "--agree f" "quick --seed 1" "--only" "--only x y" "quick machine"; do
    echo "case: $args"
    # shellcheck disable=SC2086
    suite $args
    assert_failure 2
    assert_output --partial "usage: test/run "
  done
}

# bats test_tags=feature:test-runner
@test "test/run: a failing run names each failed test with its feature just above the FAIL line" {
  tagged a.bats alpha 2
  printf '# bats test_%s=feature:beta\n@%s "beta: the total is right" {\n  false\n}\n' tags test >>"$R/test/quick/a.bats"
  printf '# bats file_%s=feature:gamma\n@%s "gamma works" {\n  false\n}\n@%s "gamma passes" {\n  true\n}\n' tags test test >"$R/test/quick/b.bats"
  own "alpha | A" "beta | B" "gamma | C"
  suite
  assert_failure 1
  assert_equal "$(printf '%s\n' "$output" | tail -n 3 | sort)" "$(printf '%s\n' "FAIL 2 of 5" "FAILED beta: beta: the total is right" "FAILED gamma: gamma works")"
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED ')" 2
}

# bats test_tags=feature:test-runner
@test "test/run: a failing pytest test is named with the feature of its file" {
  tagged a.bats alpha 1
  mkdir -p "$R/skills/s/tests" "$BATS_TEST_TMPDIR/py/pytest"
  printf '# feature:%s\ndef test_one():\n    assert 1 == 2\ndef test_two():\n    pass\n' py >"$R/skills/s/tests/test_s.py"
  own "alpha | A" "py | P"
  # pytest's own closing lines for that file, printed by a module of the same name: the scratch repo has no
  # project for uv to install the real one from
  : >"$BATS_TEST_TMPDIR/py/pytest/__init__.py"
  printf 'import sys\nprint("FAILED skills/s/tests/test_s.py::test_one - assert 1 == 2")\nprint("1 failed, 1 passed in 0.01s")\nsys.exit(1)\n' >"$BATS_TEST_TMPDIR/py/pytest/__main__.py"
  suite PYTHONPATH="$BATS_TEST_TMPDIR/py" --
  assert_failure 1
  assert_line "FAILED py: skills/s/tests/test_s.py::test_one"
  assert_equal "$(last_line)" "FAIL 1 of 3"
}

# bats test_tags=feature:test-runner
@test "test/run: a lint problem and a feature with no test each get a FAILED line" {
  put a.bats "sl""eep 1"
  own "x | X" "beta | B"
  suite
  assert_failure 1
  assert_line "FAILED lint: test/quick/a.bats:3: sleep: use wait_until <seconds> <command>"
  assert_line "FAILED features: beta has no test"
}
