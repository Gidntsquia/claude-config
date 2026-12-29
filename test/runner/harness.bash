#!/usr/bin/env bash
# harness.bash <copy> <test file> <run folder> <file folder> <token> <number>...   one test file without bats, for
# test/runner/drive.py. <copy> is the test file with each `@test "name" {` line turned into `bats_test_<number>() {`.
# The file is read once; setup_file runs in this shell, each test in a subshell of it (one process a test), with
# what bats gives a test: `load`, `run`, `skip`, setup and teardown, the BATS_* folders, and a stop at the first
# command that fails. Each test's output goes to <file folder>/../<number>.out; this shell's own stdout carries
# only the lines drive.py times: `<token> begin <number>` and `<token> end <number> <status>`.
_d_copy="$1" BATS_TEST_FILENAME="$2" BATS_RUN_TMPDIR="$3" BATS_FILE_TMPDIR="$4" _d_token="$5"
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
  exit "$status"
}

_d_one() {
  # shellcheck disable=SC2034  # the tests read them
  BATS_TEST_NUMBER="$1" BATS_TEST_TMPDIR="$_d_folder/$1"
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
for _d_number in "$@"; do
  # the test's own subshell says `begin`: drive.py reads its process id then
  (
    echo "$_d_token begin $_d_number"
    exec > "$_d_folder/$_d_number.out" 2>&1 < /dev/null
    _d_one "$_d_number"
  )
  echo "$_d_token end $_d_number $?"
done
if declare -F teardown_file > /dev/null; then
  teardown_file > "$_d_folder/teardown_file.out" 2>&1 < /dev/null
fi
exit 0
