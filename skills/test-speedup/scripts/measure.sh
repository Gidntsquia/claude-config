#!/usr/bin/env bash
# Detects the test runner and measures it: everything a speedup pass needs.
#
#   measure.sh detect                  the runner's name, or "unknown" (exit 3)
#   measure.sh baseline [N] [-- args]  one full run: WALL_SECONDS, EXIT, COUNT and the N (25) slowest tests
#   measure.sh run [-- args]           one full run: WALL_SECONDS and EXIT
#   measure.sh time -- <command...>    any command: WALL_SECONDS and EXIT. Use it on the fast-tier and changed-files
#                                      commands: they are what the agent runs all day
#   measure.sh count                   the number of tests, without running them
#   measure.sh unlock                  clears a stale lock
#
# Only one measurement runs at a time (exit 4: another one is in flight): a second test process would contend for CPU
# and the wall-clock number becomes fiction. Start one run in the background, do the edits that do not touch the
# runner's files meanwhile, then join it.
#
# RESULT_FILE=<file> also appends the result there, so a run in the background keeps its numbers. Give each run a file
# of its own; one with no DONE line is a run still in flight. CAP_SECONDS (900) ends a run that takes longer.
#
# Any other exit code is the runner's own.
set -uo pipefail

CAP_SECONDS="${CAP_SECONDS:-900}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
output="${TMPDIR:-/tmp}/measure-$$"
report="$output.json"
# In TMPDIR, never the worktree: the skill needs a clean `git status` and commits at every step.
lock="${TMPDIR:-/tmp}/test-speedup.lock"
holds_lock=no
runner=unknown
TAB=$'\t' # the sed of macOS reads \t as a plain t

say() { echo "measure.sh: $*" >&2; }

cleanup() {
  rm -f "$output" "$report"
  [ "$holds_lock" = no ] || rm -rf "$lock"
}

take_lock() {
  mkdir "$lock" 2> /dev/null || return
  echo $$ > "$lock/pid"
  holds_lock=yes
}

# mkdir is atomic, so two runs started at once cannot both get the lock.
acquire_lock() {
  local other
  take_lock && return
  other=$(cat "$lock/pid" 2> /dev/null)
  # without a pid the other run is between its mkdir and its pid
  if [ -z "$other" ] || kill -0 "$other" 2> /dev/null; then
    say "run already in flight (pid ${other:-not written yet}). Two test processes contend"
    echo "  for CPU and ruin the timing. Join that run first, or 'measure.sh unlock'." >&2
    exit 4
  fi
  say "clearing stale lock from pid $other"
  rm -rf "$lock"
  take_lock || exit 4
}

# macOS has neither timeout nor gtimeout: an uncapped run is better than none.
cap() {
  if command -v timeout > /dev/null; then
    timeout "$CAP_SECONDS" "$@"
  elif command -v gtimeout > /dev/null; then
    gtimeout "$CAP_SECONDS" "$@"
  else
    say "no timeout binary, running uncapped"
    "$@"
  fi
}

have_jq() {
  command -v jq > /dev/null && return
  say "jq not installed; falling back"
  return 1
}

# ---------------------------------------------------------------------------- the runner

any_file() {
  local file
  for file in "$@"; do
    [ ! -f "$file" ] || return 0
  done
  return 1
}

mentions() { [ -f "$1" ] && grep -qi "$2" "$1"; }

detect() {
  if [ -f go.mod ]; then
    echo go
  elif [ -f Cargo.toml ]; then
    echo rust
  elif mentions package.json '"vitest"'; then
    echo vitest
  elif mentions package.json '"jest"'; then
    echo jest
  elif mentions Gemfile rspec; then
    echo rspec
  elif any_file build.gradle build.gradle.kts; then
    echo gradle
  elif [ -f pom.xml ]; then
    echo maven
  elif any_file pyproject.toml pytest.ini setup.cfg tox.ini && command -v pytest > /dev/null; then
    echo pytest
  else
    echo unknown
  fi
}

unsupported() {
  echo "$1 unsupported for $runner" >&2
  exit 3
}

run_suite() {
  case "$runner" in
    pytest) cap pytest -q -p no:randomly "$@" ;;
    jest) cap npx jest --silent "$@" ;;
    vitest) cap npx vitest run "$@" ;;
    go) cap go test -count=1 ./... "$@" ;;
    rust) cap cargo nextest run "$@" ;;
    rspec) cap bundle exec rspec "$@" ;;
    gradle) cap ./gradlew test --rerun-tasks "$@" ;;
    maven) cap mvn test "$@" ;;
    *) unsupported run ;;
  esac
}

count_tests() {
  case "$runner" in
    pytest) pytest --collect-only -q | grep -c '::' ;;
    jest)
      npx jest --listTests | wc -l | tr -d ' '
      echo "(files, not tests — prefer 'baseline')" >&2
      ;;
    vitest) npx vitest list | grep -c '>' ;;
    go) go test -list '.*' ./... | grep -c '^Test' ;;
    rust) cargo nextest list | grep -cE '^\s+\w' ;;
    rspec) bundle exec rspec --dry-run -f progress | grep -oE '[0-9]+ examples?' | head -1 | grep -oE '[0-9]+' ;;
    *) unsupported count ;;
  esac
}

# ---------------------------------------------------------------------------- one run, every number

# timed_suite <N> [args]: the full run. Its options make the runner time each test on the way, so one run is enough.
timed_suite() {
  local slowest="$1" status
  shift
  case "$runner" in
    pytest) run_suite --durations="$slowest" "$@" > "$output" 2>&1 ;;
    jest) run_suite --json --outputFile="$report" "$@" > "$output" 2>&1 ;;
    vitest) run_suite --reporter=json --outputFile="$report" "$@" > "$output" 2>&1 ;;
    rspec) run_suite --profile "$slowest" "$@" > "$output" 2>&1 ;;
    go)
      cap go test -count=1 -json ./... "$@" > "$report" 2> "$output"
      status=$?
      have_jq && jq -rj 'select(.Action == "output") | .Output' "$report" >> "$output" # what `go test` would print
      return "$status"
      ;;
    gradle | maven)
      run_suite "$@" > "$output" 2>&1
      status=$?
      "$here/junit_times.py" > "$report"
      return "$status"
      ;;
    *) run_suite "$@" > "$output" 2>&1 ;;
  esac
}

go_tests() {
  jq -r 'select(.Test and (.Action == "pass" or .Action == "fail" or .Action == "skip"))
    | [.Elapsed, .Package + "." + .Test, .Action] | @tsv' "$report"
}

tests_run() {
  case "$runner" in
    pytest) grep -oE '[0-9]+ (passed|failed|skipped|xfailed|xpassed|error)' "$output" | awk '{ sum += $1 } END { print sum + 0 }' ;;
    jest | vitest) have_jq && jq -r '.numTotalTests // 0' "$report" ;;
    go) have_jq && go_tests | cut -f2 | sort -u | wc -l | tr -d ' ' ;;
    rust) sed -nE 's/.*Summary \[[^]]*\] +([0-9]+) tests? run.*/\1/p' "$output" ;;
    rspec) grep -oE '^[0-9]+ examples?' "$output" | tail -1 | cut -d' ' -f1 ;;
    gradle | maven) wc -l < "$report" | tr -d ' ' ;;
  esac
}

# Seconds and name of every test, for the runners whose own list of the slowest is not enough.
test_times() {
  case "$runner" in
    jest | vitest) have_jq && jq -r '.testResults[].assertionResults[] | [(.duration // 0) / 1000, .fullName] | @tsv' "$report" ;;
    go) have_jq && go_tests | awk -F'\t' '$3 != "skip" { print $1 "\t" $2 }' ;;
    rust) sed -nE 's/.*(PASS|FAIL) \[ *([0-9.]+)s\] +([^ ]+ +[^ ]+).*/\2'"$TAB"'\3/p' "$output" ;;
    gradle | maven) cat "$report" ;;
  esac
}

slowest_tests() {
  case "$runner" in
    pytest) grep -E '^[0-9.]+s' "$output" | head -"$1" ;;
    rspec) sed -n '/Top .* slowest/,/^$/p' "$output" ;;
    *) test_times | sort -rn | head -"$1" ;;
  esac
}

failures() { grep -iE '^(FAIL|not ok|--- FAIL|\s*[0-9]+\) )|^E  ' "$output" | head -40; }

# ---------------------------------------------------------------------------- the commands

save_result() {
  if [ -n "${RESULT_FILE:-}" ]; then tee -a "$RESULT_FILE"; else cat; fi
}

baseline() {
  local slowest=25 start status seconds count
  case "${1:-}" in
    '' | *[!0-9]*) ;;
    *)
      slowest="$1"
      shift
      ;;
  esac
  [ "${1:-}" != "--" ] || shift
  [ "$runner" != unknown ] || unsupported baseline
  start=$(date +%s)
  timed_suite "$slowest" "$@"
  status=$?
  seconds=$(($(date +%s) - start))
  count=$(tests_run)
  {
    echo "RUNNER=$runner"
    echo "WALL_SECONDS=$seconds"
    echo "EXIT=$status"
    echo "COUNT=${count:-unknown}"
    echo "SLOWEST"
    slowest_tests "$slowest"
    if [ "$status" != 0 ]; then
      echo "FAILURES"
      failures
    fi
    echo "DONE"
  } | save_result
  return "$status"
}

# timed <first line of the result, or ""> <command...>
timed() {
  local label="$1" start status
  shift
  start=$(date +%s)
  "$@"
  status=$?
  {
    [ -z "$label" ] || echo "$label"
    echo "WALL_SECONDS=$(($(date +%s) - start))"
    echo "EXIT=$status"
    echo "DONE"
  } | save_result
  return "$status"
}

main() {
  local command="${1:-detect}"
  [ $# -eq 0 ] || shift
  trap cleanup EXIT
  runner=$(detect)
  case "$command" in
    detect)
      echo "$runner"
      [ "$runner" != unknown ] || exit 3
      ;;
    unlock)
      rm -rf "$lock"
      echo "lock cleared"
      ;;
    baseline)
      acquire_lock
      baseline "$@"
      ;;
    count)
      acquire_lock
      count_tests
      ;;
    run)
      acquire_lock
      [ "${1:-}" != "--" ] || shift
      timed "" run_suite "$@"
      ;;
    time)
      acquire_lock
      [ "${1:-}" != "--" ] || shift
      [ $# -gt 0 ] || {
        echo "usage: measure.sh time -- <command...>" >&2
        exit 2
      }
      timed "CMD=$*" cap "$@"
      ;;
    *)
      echo "usage: measure.sh {detect|baseline [N]|run|time -- <cmd>|count|unlock}" >&2
      exit 2
      ;;
  esac
}

main "$@"
