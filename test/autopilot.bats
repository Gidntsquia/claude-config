#!/usr/bin/env bats
# stays bats: CI only, and it drives a real tmux
# The unattended workflow's script, driven by story_autopilot (helpers/autopilot.bash): one run through two phases to
# the merge, and one that fails and stops at its round limit.
load helpers/common

# bats file_tags=slow
setup_file() { on_windows || slow_story autopilot; }
setup() { ! on_windows || skip "autopilot starts detached jobs and needs git worktrees and a Unix process table"; }

# why: branch skills/autopilot/scripts/autopilot.py:main
@test "smoke autopilot: two builders go through two phases, findings go back, a judge picks, and main changes only on merge" {
  saw phases
  assert_success
}

# why: branch skills/autopilot/scripts/autopilot_lib/runs.py:caps
@test "autopilot: a run whose build fails its check ends at its round limit, keeps nothing, and its report says which check failed" {
  local c="$STORY/capped"
  run grep -A1 -- '--max-budget-usd' "$c/ctl/flags.b1"
  a_line '^4$'
  saw round
  assert_success
  assert_output --partial "capped"
  saw report
  assert_success
  # shellcheck disable=SC2034  # the assertions read it
  output="$(cat "$c"/proj/plans/auto/*/REPORT.md)"
  assert_output --partial "**Answer:** The run stopped at its round limit in phase 1 and kept no version."
  assert_output --partial "1 of 2 checks failed: The answer file holds 42."
  saw merge
  assert_failure
  saw main
  assert_output "$(printf 'README\nplans')"
}
