#!/usr/bin/env bats
# core
# The usage guard's launch rules, asked on every OS the way Claude Code asks them (one PreToolUse hook call each).
# Its own suite: test/machine/usage-guard-cases.bats (one python process) and test/machine/usage-guard.bats (whole).

load ../helpers/common
load ../helpers/proc

setup() {
  temp_home
  P="$BATS_TEST_TMPDIR/project"
  mkdir -p "$P/.git" "$TEST_HOME/bin"
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SUBAGENT_MODEL
}

teardown() {
  if [ -f "$BATS_TEST_TMPDIR/live.pids" ]; then kill $(cat "$BATS_TEST_TMPDIR/live.pids") 2>/dev/null || true; fi
}

# alone <command...>: on Linux the command runs in a process namespace of its own, so the guard counts no headless
# run that is live on this machine (two real ones made every launch here "3 parallel headless claude runs").
# Where a namespace cannot be made (macOS, a container without the right) it runs as it is.
alone() {
  if [ "${GUARD_SEES_MACHINE:-0}" != 1 ] && unshare -Upfr --mount-proc true 2>/dev/null; then
    unshare -Upfr --mount-proc "$@"
  else
    "$@"
  fi
}

both_live() { [ "$(wc -l < "$BATS_TEST_TMPDIR/live.pids")" -ge 2 ]; }

on_windows() { case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac; return 1; }

# ask <agent type or -> <shell command>: one PreToolUse Bash hook call
ask() {
  python3 -c '
import json, sys
agent, cwd, cmd = sys.argv[1:]
d = {"hook_event_name": "PreToolUse", "session_id": "s1", "cwd": cwd, "tool_name": "Bash",
     "tool_input": {"command": cmd}, "tool_use_id": "toolu_1"}
if agent != "-":
    d["agent_type"] = agent
print(json.dumps(d))' "$1" "$P" "$2" > "$BATS_TEST_TMPDIR/hook.json"
  run alone bash -c 'python3 "$1" < "$2"' _ "$REPO/hooks/usage-guard/usage_guard.py" "$BATS_TEST_TMPDIR/hook.json"
}

# bats test_tags=feature:usage-guard
@test "usage-guard: a worker's headless launch with no budget flags is blocked and says which to add" {
  on_windows && skip "the guard is not run on Windows Git Bash"
  ask worker "claude -p 'say hi'"
  assert_failure 2
  assert_output --partial "blocked by usage-guard: headless claude launch lacks"
  assert_output --partial "--max-turns"
}

# bats test_tags=feature:usage-guard
@test "usage-guard: a worker's launch with both flags is allowed and told the day's count" {
  on_windows && skip "the guard is not run on Windows Git Bash"
  ask worker "claude -p 'say hi' --max-budget-usd 0.50 --max-turns 5"
  assert_success
  assert_output --partial "1/30 used today, 29 left"
}

# bats test_tags=feature:usage-guard
@test "usage-guard: a command that only mentions claude -p is not a launch" {
  on_windows && skip "the guard is not run on Windows Git Bash"
  ask worker "grep -rn 'claude -p' ."
  assert_success
  assert_output ""
}

# bats test_tags=feature:usage-guard
@test "usage-guard: your own sessions and other agents are left alone" {
  on_windows && skip "the guard is not run on Windows Git Bash"
  for who in - planner evaluator; do
    ask "$who" "claude -p 'say hi'"
    assert_success
    assert_output ""
  done
}

# hooks: one line per hook in settings.json, `<event><TAB><command>`
hooks() {
  python3 -c '
import json, sys
for event, groups in json.load(open(sys.argv[1]))["hooks"].items():
    for g in groups:
        for h in g["hooks"]:
            print(event + "\t" + h["command"].replace("\n", " "))' "$REPO/settings.json"
}

# with_nothing_installed <event>: run that event's commands in a home that holds none of the scripts
with_nothing_installed() {
  local event cmd n=0
  while IFS="$(printf '\t')" read -r event cmd; do
    [ "$event" = "$1" ] || continue
    n=$((n + 1))
    printf '{"session_id":"gone-%s","tool_name":"Bash","tool_input":{"command":"ls"}}' "$n" |
      env HOME="$TEST_HOME" TMPDIR="$BATS_TEST_TMPDIR" /bin/sh -c "$cmd" >> "$BATS_TEST_TMPDIR/said" || return 1
  done <<EOF
$(hooks)
EOF
  [ "$n" -gt 0 ]
}

# bats test_tags=feature:usage-guard
@test "usage-guard: the launch tests do not count the headless runs live on this machine" {
  [ "$(uname -s)" = Linux ] || skip "the process namespace is a Linux tool"
  unshare -Upfr --mount-proc true 2>/dev/null || skip "no process namespace here"
  # two stand-in runs: bash under the name claude, each waiting 30 s on a pipe nobody writes to
  cp "$(command -v bash)" "$TEST_HOME/bin/claude"
  mkfifo "$BATS_TEST_TMPDIR/quiet"
  for k in 1 2; do
    without_bats_fds "$TEST_HOME/bin/claude" -p -c 'echo $$ >> "$0"; read -t 30 _ <> "$1"; :' \
      "$BATS_TEST_TMPDIR/live.pids" "$BATS_TEST_TMPDIR/quiet" \
      --max-budget-usd 1 --max-turns 1 >/dev/null 2>&1 &
  done
  wait_until 3 both_live
  # seen from the machine, the two live runs block a third
  GUARD_SEES_MACHINE=1 ask worker "claude -p 'say hi' --max-budget-usd 0.50 --max-turns 5"
  assert_failure 2
  assert_output --partial "parallel headless claude runs (max 2)"
  # the way the tests above ask, they are not there
  ask worker "claude -p 'say hi' --max-budget-usd 0.50 --max-turns 5"
  assert_success
  assert_output --partial "1/30 used today, 29 left"
}
