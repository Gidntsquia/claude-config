#!/usr/bin/env bash
# harness.bash <copy> <test file> <run folder> <file folder> <at once> <number>...   one test file without bats, for
# test/runner/drive.py. <copy> is the test file with each `@test "name" {` line turned into `bats_test_<number>() {`.
# The file is read once; setup_file runs in this shell, each test in a subshell of it (one process a test), with
# what bats gives a test: `load`, `run`, `skip`, setup and teardown, the BATS_* folders, and a stop at the first
# command that fails. At most <at once> tests of the file run side by side, so a test shares no file with another one
# (what two of them read is made in setup_file, or behind `once`).
# In <file folder>/.. a test leaves <number>.begin and <number>.end, whose times are its start and its end; the second
# holds its exit status, and <number>.out its output.
_d_copy="$1" BATS_TEST_FILENAME="$2" BATS_RUN_TMPDIR="$3" BATS_FILE_TMPDIR="$4" _d_at_once="$5"
shift 5
BATS_TEST_DIRNAME="${BATS_TEST_FILENAME%/*}"
_d_folder="${BATS_FILE_TMPDIR%/*}"
export BATS_TEST_FILENAME BATS_RUN_TMPDIR BATS_FILE_TMPDIR BATS_TEST_DIRNAME

load() {
  local file="$BATS_TEST_DIRNAME/$1"
  [ -f "$file" ] || file="$file.bash"
  # shellcheck disable=SC1090  # named by the test file
  . "$file"
}

# skip [why]: the test ends here as skipped; its teardown still runs
skip() {
  printf '%s\n' "${1:-}" > "$BATS_TEST_TMPDIR.skip"
  exit 0
}

# run <command...>: its output and exit status in $output, $status and $lines, whatever it exits with. The output goes
# through a file and a program starts from this shell: a $(...) was one more process a call. A function gets a subshell.
run() {
  local _d_status=0 _d_line _d_said="$BATS_TEST_TMPDIR.said"
  [ "$1" != without_bats_fds ] || shift # no pipe of bats is open here
  if declare -F "$1" > /dev/null; then
    ("$@") > "$_d_said" 2>&1 || _d_status=$?
  else
    "$@" > "$_d_said" 2>&1 || _d_status=$?
  fi
  IFS= read -r -d '' output < "$_d_said" || true
  while [[ $output == *$'\n' ]]; do output="${output%$'\n'}"; done
  # shellcheck disable=SC2034  # the tests read them
  status=$_d_status lines=()
  while IFS= read -r _d_line; do
    [ -z "$_d_line" ] || lines+=("$_d_line")
  done <<< "$output"
}

_d_failed() {
  echo "# the command at line $1 of ${BATS_TEST_FILENAME##*/} failed: $2" >&2
}

_d_end() {
  local status=$?
  trap - EXIT ERR
  set +eE
  if declare -F teardown > /dev/null; then teardown; fi
  echo "$status" > "$BATS_TEST_TMPDIR.end"
  exit "$status"
}

_d_one() {
  # shellcheck disable=SC2034  # the tests read them
  BATS_TEST_NUMBER="$1" BATS_TEST_TMPDIR="$_d_folder/$1"
  : > "$BATS_TEST_TMPDIR.begin"
  trap _d_end EXIT
  trap '_d_failed "$LINENO" "$BASH_COMMAND"' ERR
  set -eE
  if declare -F setup > /dev/null; then setup; fi
  "bats_test_$1"
}

# shellcheck disable=SC1090  # the copy drive.py wrote
. "$_d_copy"

if declare -F setup_file > /dev/null; then
  set -eE
  setup_file > "$_d_folder/setup_file.out" 2>&1 < /dev/null
  set +eE
fi
# in groups of <at once>; the longest tests come first, so the tests of a group are about equally long
_d_started=0
for _d_number in "$@"; do
  (_d_one "$_d_number") > "$_d_folder/$_d_number.out" 2>&1 < /dev/null & # in ( ): bash 3.2 runs no EXIT trap for a function with & alone
  _d_started=$((_d_started + 1))
  [ $((_d_started % _d_at_once)) -ne 0 ] || wait
done
wait
if declare -F teardown_file > /dev/null; then
  teardown_file > "$_d_folder/teardown_file.out" 2>&1 < /dev/null
fi
exit 0
