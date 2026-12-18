#!/usr/bin/env bats
# Moved here from test/quick/autopilot.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# linux only: its tests drive autopilot.py with stand-ins, and no line of it differs by system (autopilot-directions.bats and autopilot.bats still run on a Mac)
# bats file_tags=feature:autopilot
# The unattended workflow's script (skills/autopilot/scripts/autopilot.sh) driven the way the orchestrator drives
# it, with a stand-in claude and a stand-in phone-shot (test/fixtures/autopilot/), and its five agent files.
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

@test "a builder that goes silent is reported stalled and restarts in its worktree" {
  export AUTOPILOT_STALL_MIN=0.02
  touch "$T/ctl/b2.hang"
  settled
  ap worktrees
  ap launch all
  until_status 'b2 stalled'
  run ap status
  assert_output --partial "launch 2 --restart"
  run ap launch 2 --restart
  assert_success
  assert_output --partial "attempt 2"
  until_status 'next: check 1; check 2; check 3'
  assert_equal "$(grep -c '^b2 builder' "$T/ctl/calls")" 2
  assert_equal "$(grep -c '^b1 builder' "$T/ctl/calls")" 1
}

@test "a killed builder is reported exited without its done marker, restarts, and the run finishes" {
  touch "$T/ctl/b1.hang"
  settled
  ap worktrees
  ap launch all
  until_status 'b1 running.*b2 done, b3 done'
  kill -9 -- "-$(cat "$D/jobs/b1.r1.pid")"
  until_status 'b1 exited'
  run ap status
  assert_output --partial "launch 1 --restart"
  ap launch 1 --restart
  until_status 'next: check 1; check 2; check 3'
  ap check all
  until_status 'next: judge'
  ap judge
  until_status 'next: phase'
  ap phase
  until_status 'next: gallery'
  assert_equal "$(git show "auto/$(basename "$D")/kept:answer.txt")" 42
}

@test "a new orchestrator continues from the run's files and repeats no finished step" {
  settled
  built
  # the orchestrator died here: nothing but the files is left, and a new one starts from status
  unset AUTOPILOT_RUN_DIR
  run ap status
  assert_output --partial "next: judge"
  run ap worktrees
  assert_output --partial "0 made now"
  run ap launch all
  assert_output --partial "already"
  run ap check all
  assert_output --partial "already done"
  assert_equal "$(grep -c ' builder ' "$T/ctl/calls")" 3
  assert_equal "$(grep -c ' checker ' "$T/ctl/calls")" 3
  ap judge
  until_status 'next: phase'
  run ap judge
  assert_output --partial "already"
  ap phase
  until_status 'next: gallery'
  run ap phase
  assert_output --partial "already done"
  ap gallery
  until_status 'next: report'
  ap report
  # the user's yes
  ap merge
  until_status 'merged into main'
  run ap merge
  assert_output --partial "already done"
  assert_equal "$(git log --oneline | grep -c 'merge b')" 1
}

@test "at the usage limit a job waits for the reset and starts again by itself" {
  export AUTOPILOT_RESET_IN=2
  touch "$T/ctl/b1.limit"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'usage limit until'
  until_status 'next: check 1'
  assert_equal "$(grep -c '^b1 builder' "$T/ctl/calls")" 2
  ap check all
  until_status 'next: judge'
  ap judge
  until_status 'next: phase'
  ap phase
  until_status 'next: gallery'
  ap gallery
  until_status 'next: report'
  ap report
  # the 2 s wait for the reset is waiting, not working, and the limit is in the run's files
  assert_equal "$(grep -c . "$D/jobs/limit.log")" 1
  run python3 -c 'import json, sys; f = json.load(open(sys.argv[1]))["figures"]; print(f["waiting_s"] >= 2, f["working_s"] < f["wall_s"])' "$D/state.json"
  assert_output "True True"
}
