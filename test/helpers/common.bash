# Loaded by every .bats file:   load helpers/common
# The assertions (the names and arguments of bats-assert), a home for the test, waiting, and starting a process that
# may outlive its test.
REPO="$BATS_TEST_DIRNAME"
until [ -f "$REPO/test/run" ] || [ -z "$REPO" ]; do REPO="${REPO%/*}"; done
FIX="$REPO/test/fixtures"
REAL_HOME="${REAL_HOME:-$HOME}" # the home of the person running the suite; temp_home gives a test its own
export REPO FIX REAL_HOME TZ=UTC LC_ALL=C
# after a commit git starts `git maintenance` in the background, two processes and more that no test reads; and a
# scratch repository need not wait until each of its objects is on the disk
export GIT_CONFIG_COUNT=2 GIT_CONFIG_KEY_0=maintenance.auto GIT_CONFIG_VALUE_0=false
export GIT_CONFIG_KEY_1=core.fsync GIT_CONFIG_VALUE_1=none
# bats notes every command before it runs, to name the line that failed, most of them in the helper files. A failure is named by its line in the test file (*.src: bats' copy of it), so only those count.
if declare -F bats_debug_trap > /dev/null; then
  _trap="$(declare -f bats_debug_trap)"
  eval "${_trap/\{/{ [[ \$1 == *.src ]] || return 0; }"
fi

# ---- assertions: each prints what it saw when it fails ------------------------------------------------------------
fail() {
  printf '%s\n' "${*:-failed}" >&2
  return 1
}
_show() {
  printf '%s\n' "-- $1 --" "status: ${status:-}" "output:" "${output:-}" >&2
  return 1
}
assert_success() { [ "${status:-1}" -eq 0 ] || _show "wanted exit 0"; }
assert_failure() {
  if [ $# -gt 0 ]; then
    [ "${status:-0}" -eq "$1" ] || _show "wanted exit $1"
  else
    [ "${status:-0}" -ne 0 ] || _show "wanted a non-zero exit"
  fi
}
assert_equal() { [ "$1" = "$2" ] || fail "$(printf '%s\n' "-- values differ --" "got:    $1" "wanted: $2")"; }
# assert_output [--partial] <text>
assert_output() {
  case "${1:-}" in
    --partial) case "$output" in *"$2"*) ;; *) _show "output lacks: $2" ;; esac ;;
    *) [ "$output" = "${1:-}" ] || _show "output is not: ${1:-}" ;;
  esac
}
# refute_output --partial <text>
refute_output() {
  [ "$1" = --partial ] || fail "refute_output takes --partial only" || return 1
  case "$output" in *"$2"*) _show "output holds: $2" ;; esac
}
# a_line <extended regexp>: one line of $output matches (^ and $ are that line's ends); no_line: none does
_a_line() {
  local l
  while IFS= read -r l; do
    [[ $l =~ $1 ]] && return 0
  done <<< "${output:-}"
  return 1
}
a_line() { _a_line "$1" || _show "no output line matches: $1"; }
assert_a_line_matches() { a_line "$1"; } # the name test/usage-guard-cases.bats calls it by
no_line() { if _a_line "$1"; then _show "an output line matches: $1"; fi; }
# fhas <file> <grep regex>
fhas() { grep -q -- "$2" "$1" 2> /dev/null || fail "no line matches: $2" "in $1:" "$(cat "$1" 2>&1)"; }
assert_file_exist() { [ -f "$1" ] || fail "no such file: $1"; }
assert_file_not_exist() { [ ! -e "$1" ] || fail "file exists: $1"; }

# ---- steps and stories: run something once, read it in several tests ------------------------------------------------
# step <name> <command...>: run it now and keep its output and status; saw <name>: they are $output and $status again
step() {
  local n="$BATS_FILE_TMPDIR/step.$1" rc=0
  shift
  "$@" > "$n" 2>&1 < /dev/null || rc=$?
  echo "$rc" > "$n.rc"
}
saw() {
  local d="$BATS_FILE_TMPDIR"
  # a step the test made itself stands in its file's folder, also where the file reads a story (CI's agents.bats)
  [ -f "$d/step.$1.rc" ] || d="${STORY:-$d}"
  [ -f "$d/step.$1.rc" ] || fail "never got as far as '$1': $(cat "$d.log" 2> /dev/null)" || return 1
  IFS= read -r -d '' output < "$d/step.$1" || true
  if on_windows; then output="${output//$'\r'/}"; fi # Python ends its lines with CRLF there; $(...) took that off
  while [[ $output == *$'\n' ]]; do output="${output%$'\n'}"; done
  read -r status < "$d/step.$1.rc"
}
# story <name> (in setup_file): the long scenario helpers/stories.bash calls by that name; its steps are in "$STORY".
# A full run has a folder for it in $TEST_STORIES and runs it beside the tests; this waits for its end.
story() {
  export STORY="${TEST_STORIES:-}/$1"
  if [ ! -d "$STORY" ]; then
    STORY="$BATS_FILE_TMPDIR/stories/$1"
    bash "$REPO/test/helpers/stories.bash" "${STORY%/*}" "$1"
  fi
  wait_until 600 test -e "$STORY/end" || fail "the $1 story has not ended: $(cat "$STORY.log")"
}
# slow_story <name>: a scenario only tests tagged `slow` read; a run of yours leaves those out (test/run sets TEST_SLOW=0)
slow_story() { [ "${TEST_SLOW:-1}" = 0 ] || story "$1"; }

# ---- the test's own home -----------------------------------------------------------------------------------------
# temp_home: a home under $BATS_TEST_TMPDIR, exported as HOME and TEST_HOME. No test reads or changes the home of the
# person running the suite; REAL_HOME names it.
temp_home() {
  local h="${1:-${BATS_TEST_TMPDIR:?temp_home: no test folder in setup_file, name one}/home}" from="$PWD"
  [ -d "$h" ] || mkdir -p "$h" # test/runner/drive.py makes a test's folder with its home in it
  cd -P "$h" || return 1       # the folder without links in its path, and no subshell to ask for it
  TEST_HOME="$PWD"
  cd "$from" || return 1
  export TEST_HOME HOME="$TEST_HOME"
  # macOS: python3 keeps its compiled modules under $HOME/Library/Caches and would compile them again in every home.
  # test/run names one folder that stays (TEST_PYCACHE): a new one a run had every script, and uv's look at the
  # interpreter, compile the standard library again in each run (3 s of the first uvx alone).
  if on_mac; then export PYTHONPYCACHEPREFIX="${TEST_PYCACHE:-$BATS_RUN_TMPDIR/pycache}"; fi
}
on_windows() { case "${OSTYPE:-}" in msys* | mingw* | cygwin*) return 0 ;; *) return 1 ;; esac; }
on_mac() { case "${OSTYPE:-}" in darwin*) return 0 ;; *) return 1 ;; esac; }

# ---- processes and waiting -----------------------------------------------------------------------------------------
# without_bats_fds <command...>: for what may leave a process running (a tmux server, a fake claude). bats waits until
# its own pipes close, so an orphan that holds one stalls the suite. Redirect stdout and stderr to a file too, and
# kill what you started in teardown.
without_bats_fds() {
  # test/runner/harness.bash opens no pipe for a test: nothing to close, and no subshell to close it in
  if [ -n "${_d_folder:-}" ]; then
    "$@"
    return
  fi
  (
    for ((_fd = 3; _fd <= 24; _fd++)); do
      eval "exec $_fd>&-" # bash 3.2 takes no variable for the number
    done
    if declare -F "$1" > /dev/null; then "$@"; else exec "$@"; fi
  )
}
# wait_until <seconds> <command...>: until the command succeeds (0) or the time is over (1)
wait_until() {
  local end=$((SECONDS + $1)) n=0
  shift
  while ! "$@" > /dev/null 2>&1; do
    [ "$SECONDS" -lt "$end" ] || return 1
    n=$((n + 1))
    if [ "$n" -le 15 ]; then sleep 0.02; else sleep 0.1; fi
  done
}

# once <file> <command...>: the command runs in the first test that asks, and the others wait until it is over: tests of
# one file run side by side (test/runner/harness.bash). <file>.made is there when it has worked.
once() {
  local file="$1"
  shift
  if (set -C && : > "$file") 2> /dev/null; then
    "$@" && echo made > "$file.made"
  else
    python3 "$FIX/wait_for_line.py" 30 "$file.made" # one process, where wait_until starts a sleep a look
  fi
}

_repo_files() {
  git ls-files -z --cached --others --exclude-standard -- ':!archive' ':!wiki' |
    while IFS= read -r -d '' f; do
      [ -e "$f" ] && printf '%s\0' "$f"
    done
}
# copy_repo <folder>: this clone's files as they are now (tracked and untracked, not the ignored ones), without .git
copy_repo() {
  mkdir -p "$1" || return 1
  (cd "$REPO" && _repo_files | tar --null -T - -cf -) | tar -xf - -C "$1"
}
# git_identity: whose commits the test, and what it starts, makes
git_identity() {
  export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid
  export GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
}
git_as() { git -c user.name=test -c user.email=test@example.invalid -c commit.gpgsign=false "$@"; }
