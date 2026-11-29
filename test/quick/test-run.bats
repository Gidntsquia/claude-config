#!/usr/bin/env bats
# The runner itself: what makes `PASS <n> tests` trustworthy.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run: the last line is PASS <n> tests with exit 0, or FAIL <failed> of <n> with exit 1" {
  local c
  for c in "true|0|PASS 2 tests" "false|1|FAIL 1 of 2"; do
    echo "case: one test is ${c%%|*}"
    put a.bats true
    put b.bats "${c%%|*}"
    suite
    c="${c#*|}"
    assert_equal "$status" "${c%%|*}"
    assert_equal "$(last_line)" "${c#*|}"
  done
}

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
@test "test/run lint: each thing a test may not do fails the run and names its file and line" {
  local body=() want=() i=0
  bad() { body[${#body[@]}]="$1"; want[${#want[@]}]="$2"; }
  bad "sl""eep 1" "sleep"
  bad "/bin/sl""eep 1" "sleep"
  bad "python3 -c 'import time; time.sl""eep(1)'" "sleep"
  bad "cu""rl https://example.invalid" "cu""rl or wget"
  bad 'ls "$HO''ME"' '$HO''ME'
  bad "v=$(printf '\176')/x" ""
  bad "sk""ip" "skip with no reason"
  bad "server --po""rt 8080" "fixed port"
  bad '! true' "a bare !"
  bad '[[ a == b ]]' "a bare !"
  while [ "$i" -lt "${#body[@]}" ]; do put "c$i.bats" "${body[$i]}"; i=$((i + 1)); done
  put fine.bats '[[ a == a ]] || false'
  put regex.bats 'v=a; [[ "$v" =~ a ]] || false'
  suite
  assert_failure 1
  i=0
  while [ "$i" -lt "${#body[@]}" ]; do
    echo "case: ${body[$i]}"
    assert_output --partial "lint: test/quick/c$i.bats:3: ${want[$i]}"
    i=$((i + 1))
  done
  echo "case: what the lint lets through"
  refute_output --partial "fine.bats:3"
  refute_output --partial "regex.bats:3"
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

# bats test_tags=feature:test-runner
@test "test/run: a test file that hangs is killed after the time limit and fails the run" {
  put a.bats true
  put b.bats 'mkfifo "$BATS_TEST_TMPDIR/never"; read -r line <>"$BATS_TEST_TMPDIR/never"'
  suite TEST_FILE_TIMEOUT=8 --
  assert_failure 1
  assert_output --partial "test/quick/b.bats: took longer than 8 s and was killed"
  assert_equal "$(last_line)" "FAIL 1 of 2"
}

# bats test_tags=feature:test-runner
@test "test/run: more files than slots all run and are all counted" {
  for i in 1 2 3 4 5 6 7; do put "f$i.bats" true; done
  put bad.bats false
  suite TEST_JOBS=3 --
  assert_failure 1
  assert_equal "$(last_line)" "FAIL 1 of 8"
}

# bats test_tags=feature:test-runner
@test "test/run: writes test/results/times.txt, one <seconds> <file> line per test file, slowest first" {
  put fast.bats true
  put slow.bats "python3 -c 'import threading; threading.Event().wait(2)'"
  suite
  assert_success
  run cat "$R/test/results/times.txt"
  # Windows needs seconds to start bats at all: the lines are checked for their shape and order, not for a fast file
  assert_equal "$(printf '%s\n' "$output" | sed 's/^[0-9][0-9]* //' | sort | tr '\n' ',')" "test/quick/fast.bats,test/quick/slow.bats,"
  assert_equal "$(printf '%s\n' "$output" | sort -k1,1nr -k2)" "$output"
  [ "$(printf '%s\n' "$output" | sed -n 's/^\([0-9][0-9]*\) test\/quick\/slow.bats$/\1/p')" -ge 2 ]
}
