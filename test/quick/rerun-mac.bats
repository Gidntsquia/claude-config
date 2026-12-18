#!/usr/bin/env bats
# .github/scripts/rerun-mac.sh, the script of the rerun-mac workflow: which `install` runs get a rerun.
# gh is a stand-in that answers from files and records a rerun.
# bats file_tags=feature:test-runner

load ../helpers/common

setup() {
  temp_home
  mkdir -p "$TEST_HOME/bin"
  cat >"$TEST_HOME/bin/gh" <<'SH'
#!/bin/bash
case "$1 $2" in
  "api repos/o/r/actions/runs/7") cat "$GH_DIR/attempt" ;;
  "api repos/o/r/actions/runs/7/jobs?per_page=100") cat "$GH_DIR/jobs" ;;
  "run rerun") echo "$*" >>"$GH_DIR/calls" ;;
  *) echo "gh stand-in: unexpected $*" >&2; exit 1 ;;
esac
SH
  chmod +x "$TEST_HOME/bin/gh"
  export GH_DIR="$TEST_HOME" GH_REPO=o/r PATH="$TEST_HOME/bin:$PATH"
  echo 1 >"$GH_DIR/attempt"
}

# jobs <name> <conclusion> <steps> ...: the jobs the stand-in reports
jobs() {
  : >"$GH_DIR/jobs"
  while [ $# -gt 0 ]; do printf '%s\t%s\t%s\n' "$1" "$2" "$3" >>"$GH_DIR/jobs"; shift 3; done
}

@test "rerun-mac: a macOS job cancelled with no step run is rerun, and the line names the next attempt" {
  jobs "test (ubuntu-latest)" success 14 "test (macos-15)" cancelled 0 repeat skipped 0
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_success
  assert_output "rerun: run 7 attempt 2, 1 macOS job(s) had no runner"
  assert_equal "$(cat "$GH_DIR/calls")" "run rerun 7 --failed --repo o/r"
}

@test "rerun-mac: a job that ran a step is never rerun, on macOS or beside an unstarted macOS job" {
  jobs "test (macos-15)" cancelled 9
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_success
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  jobs "test (macos-15)" failure 14
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  jobs "test (macos-15)" cancelled 0 wsl failure 9
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 also has job 'wsl', which ran and did not pass"
  jobs docker cancelled 0
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  [ ! -e "$GH_DIR/calls" ]
}

@test "rerun-mac: a run at attempt 4 is left red" {
  jobs "test (macos-15)" cancelled 0
  echo 4 >"$GH_DIR/attempt"
  run "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_success
  assert_output "not rerun: run 7 is at attempt 4 of 4"
  [ ! -e "$GH_DIR/calls" ]
}

@test "rerun-mac: the workflow runs the script for a failed or cancelled install run with leave to rerun" {
  f="$REPO/.github/workflows/rerun-mac.yml"
  grep -q 'workflows: \[install\]' "$f"
  grep -q 'actions: write' "$f"
  grep -q "conclusion == 'failure' || github.event.workflow_run.conclusion == 'cancelled'" "$f"
  grep -q '.github/scripts/rerun-mac.sh "\${{ github.event.workflow_run.id }}"' "$f"
}
