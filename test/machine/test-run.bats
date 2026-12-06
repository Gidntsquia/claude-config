#!/usr/bin/env bats
# Moved here from test/quick/test-run.bats: over 5 s there (docs/test-speed.md lists each test).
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
    assert_output --partial "lint: test/quick/c$i.bats:4: ${want[$i]}"
    i=$((i + 1))
  done
  echo "case: what the lint lets through"
  refute_output --partial "fine.bats:3"
  refute_output --partial "regex.bats:3"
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

# bats test_tags=feature:test-runner
@test "test/run: a lint problem and a feature with no test each get a FAILED line" {
  put a.bats "sl""eep 1"
  own "x | X | -" "beta | B | -"
  suite
  assert_failure 1
  assert_line "FAILED lint: test/quick/a.bats:4: sleep: use wait_until <seconds> <command>"
  assert_line "FAILED features: beta has no test"
}
