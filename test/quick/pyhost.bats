#!/usr/bin/env bats
# bats file_tags=feature:pyhost
# test/fixtures/pyhost/server.py, the one long-lived Python a slow test file starts (test/helpers/pyhost.bash): a
# `python3` call that goes through it gives what the real python3 gives.
# not on Windows: the Python server forks and reads /proc
load ../helpers/common
load ../helpers/pyhost

setup_file() {
  REAL_PY="$(command -v python3)"
  export REAL_PY
  pyhost_start
}

teardown_file() { pyhost_stop; }

setup() {
  [ -n "${PYHOST_DIR:-}" ] || skip "the Python server forks and reads /proc"
  wait_until 5 test -f "$PYHOST_DIR/ready"
  SERVER_PID="$(cat "$PYHOST_DIR/ready")"
  cd "$BATS_TEST_TMPDIR"
}

# both <python3 arguments...>: the call through the server and the real python3 print the same and end the same
both() {
  local want_status=0 got_status=0
  "$REAL_PY" "$@" >want.out 2>want.err </dev/null || want_status=$?
  python3 "$@" >got.out 2>got.err </dev/null || got_status=$?
  assert_equal "$got_status" "$want_status"
  assert_equal "$(cat got.out)" "$(cat want.out)"
  assert_equal "$(cat got.err)" "$(cat want.err)"
}

@test "pyhost: a call runs in a fork of the server, with its own arguments, folder and variables" {
  SEEN=here run python3 -I -c 'import os, sys; print(os.getppid(), os.getcwd(), os.environ["SEEN"], sys.argv[1:])' a "b c"
  assert_success
  assert_output "$SERVER_PID $PWD here ['a', 'b c']"
}

@test "pyhost: output, errors and the exit status are the real python3's" {
  printf 'import sys\nprint("out", sys.argv)\nprint("err", __file__, file=sys.stderr)\nsys.exit(3)\n' >prog.py
  both prog.py one
  both -I -c 'import sys; sys.exit("said and left")'
  both -I -c 'print("é ✓")'
  both -I -c 'raise SystemExit'
  printf 'def f():\n    return 1 / 0\nf()\n' >boom.py
  both boom.py
  both missing.py
  PYTHONIOENCODING=cp1252 both -c 'import sys; print("é", sys.stdout.encoding, sys.stdout.errors, sys.stderr.encoding)'
  PYTHONIOENCODING=cp1252 both -c 'print("✓")'
  both -c $'def f():\n    return 1 / 0\nf()'
  echo 'print(1 / 0)' >in.py
  "$REAL_PY" - <in.py 2>want.err || true
  python3 - <in.py 2>got.err || true
  assert_equal "$(cat got.err)" "$(cat want.err)"
}

@test "pyhost: a program on standard input, piped input and a here-document are read" {
  run bash -c 'echo "print(6 * 7)" | python3 -I -'
  assert_output "42"
  run bash -c 'printf "a\nb\n" | python3 -I -c "import sys; print(len(sys.stdin.read().split()))"'
  assert_output "2"
  run python3 -I - seven <<'PY'
import sys
print("arg", sys.argv[1])
PY
  assert_output "arg seven"
}

@test "pyhost: output into a file lands where the shell's own writes leave off" {
  { echo first; python3 -I -c 'print("second")'; echo third; } >plain.txt
  assert_equal "$(tr '\n' ' ' <plain.txt)" "first second third "
  { echo first; python3 -I -c 'print("second")'; echo third; } >>plain.txt
  assert_equal "$(tr '\n' ' ' <plain.txt)" "first second third first second third "
}

@test "pyhost: every one of 60 calls in a row gets its own output" {
  local i out bad=0
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    out="$(python3 -I -c 'import sys; print("c", sys.argv[1])' "$i")"; [ "$out" = "c $i" ] || bad=$((bad + 1))
    out="$(echo "in $i" | python3 -I -c 'import sys; print(sys.stdin.read().strip())')"; [ "$out" = "in $i" ] || bad=$((bad + 1))
    python3 -I -c 'import sys; print("f", sys.argv[1])' "$i" >one.txt; [ "$(cat one.txt)" = "f $i" ] || bad=$((bad + 1))
  done
  assert_equal "$bad" 0
}

@test "pyhost: what the server does not take is run by the real python3, with the same result" {
  run python3 -I -c 'import os; print(os.getppid())'
  assert_output "$SERVER_PID"
  run env PYTHONIOENCODING=cp1252 python3 -c 'import os; print(os.getppid())'
  assert_output "$SERVER_PID"
  run python3 -I -m json.tool <<<'{"a": 1}'
  assert_success
  assert_output --partial '"a": 1'
  run env PYTHONHASHSEED=7 S="$SERVER_PID" python3 -c 'import os; print(os.getppid() == int(os.environ["S"]))'
  assert_output "False"
}

@test "pyhost: the server ends when its file does, and python3 still answers" {
  local dir="$BATS_TEST_TMPDIR/own" pid
  pyhost_start_in_subshell() { ( PYHOST_DIR=; BATS_FILE_TMPDIR="$dir"; pyhost_start; echo "$PYHOST_DIR" ); }
  mkdir -p "$dir"
  run pyhost_start_in_subshell
  assert_output "$dir/pyhost"
  wait_until 5 test -f "$dir/pyhost/ready"
  pid="$(cat "$dir/pyhost/ready")"
  run env PATH="$dir/pyhost/bin:$PATH" python3 -I -c 'import os; print(os.getppid())'
  assert_output "$pid"
  rm -f "$dir/pyhost/req"                          # what the end of a test file does to its folder
  wait_until 5 bash -c "! kill -0 $pid"
  run env PATH="$dir/pyhost/bin:$PATH" python3 -I -c 'print("still here")'
  assert_output "still here"
}

@test "pyhost: a program still running when the file ends is ended with its stand-in, so nothing waits for an answer" {
  local dir="$BATS_TEST_TMPDIR/own" standin fork
  mkdir -p "$dir"
  ( BATS_FILE_TMPDIR="$dir"; pyhost_start )
  wait_until 5 test -f "$dir/pyhost/ready"
  without_bats_fds "$dir/pyhost/bin/python3" -I -c 'import os, signal
open("fork", "w").write("%d\n" % os.getpid()); signal.pause()' </dev/null >/dev/null 2>&1 &
  wait_until 5 test -s fork
  fork="$(cat fork)"
  standin="$(pgrep -f "^/bin/sh $dir/pyhost/bin/python3")"
  [ -n "$standin" ] || fail "no stand-in is waiting"
  ( PYHOST_DIR="$dir/pyhost"; pyhost_stop )
  wait_until 3 bash -c "! kill -0 $standin 2>/dev/null" || { kill "$standin" "$fork"; fail "the stand-in still waits"; }
  wait_until 3 bash -c "! kill -0 $fork 2>/dev/null" || { kill "$fork"; fail "the program still runs"; }
}
