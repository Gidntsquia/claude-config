#!/usr/bin/env bats
# core
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The unattended workflow's script (skills/autopilot/scripts/autopilot.sh) driven the way the orchestrator drives
# it, with a stand-in claude and a stand-in phone-shot (test/fixtures/autopilot/), and its five agent files.
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

@test "init refuses a project with uncommitted changes" {
  echo more >> README
  run ap init
  assert_failure
  assert_output --partial "refused:"
  assert_output --partial "uncommitted"
  assert_equal "$(ls plans 2>/dev/null)" ""
}

@test "the run agents cannot ask, the director can, and no agent takes a planner, worker or evaluator name" {
  local a
  for a in $RUN_AGENTS; do
    run grep -c "AskUserQuestion" "$REPO/agents/$a.md"
    assert_output 0
    run grep -c "^permissionMode: auto$" "$REPO/agents/$a.md"
    assert_output 1
  done
  run grep "^tools:" "$REPO/agents/director.md"
  assert_output --partial "AskUserQuestion"
  for a in director $RUN_AGENTS; do
    run sed -n 2p "$REPO/agents/$a.md"
    assert_output "name: $a"
    test "$(wc -l < "$REPO/agents/$a.md")" -le 120
  done
  run grep "^tools:" "$REPO/agents/orchestrator.md"
  assert_output --partial "mcp__run-agent__"
  run grep -c "after window" "$REPO/agents/orchestrator.md"
  assert_output 1
}
