#!/usr/bin/env bats
# Moved here from test/quick/autopilot.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The unattended workflow's script (skills/autopilot/scripts/autopilot.sh) driven the way the orchestrator drives
# it, with a stand-in claude and a stand-in phone-shot (test/fixtures/autopilot/), and its five agent files.
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

@test "a whole run: builders, checkers from clean checkouts, a judge, the merge on main" {
  settled
  built
  run ap status
  assert_output --partial "checks: b1 pass, b2 pass, b3 pass"
  assert_output --partial "next: judge"
  assert_equal "$(grep -c ' builder ' "$T/ctl/calls")" 3
  assert_equal "$(grep -c ' checker .*/c[123]$' "$T/ctl/calls")" 3
  echo b3 > "$T/ctl/keep"
  ap judge
  until_status 'next: merge'
  test -f "$D/JUDGE.md"
  run cat "$D/JUDGE.md"
  assert_output --partial "kept: b3"
  assert_output --partial "b1 vs b2"
  ap merge
  until_status 'next: report'
  assert_equal "$(git rev-parse --abbrev-ref HEAD)" main
  assert_equal "$(cat answer.txt)" 42
  assert_equal "$(cat who.txt)" "built by b3"
  run git log --oneline -1
  assert_output --partial "merge b3"
  assert_equal "$(grep -c '"passes": true' "$D/criteria.json")" 2
  assert_equal "$(git status --porcelain)" ""
}

@test "one passing build is kept without a judge" {
  touch "$T/ctl/b1.bad" "$T/ctl/b3.bad"
  settled
  built
  run ap status
  assert_output --partial "b1 fail"
  assert_output --partial "b2 pass"
  ap judge
  until_status 'next: merge'
  run grep -c ' judge ' "$T/ctl/calls"
  assert_output 0
  run cat "$D/JUDGE.md"
  assert_output --partial "kept: b2"
}

@test "a checker's fail verdict takes a build out, and a checker with no verdict line is not a pass" {
  touch "$T/ctl/k1.fail" "$T/ctl/k2.noline"
  settled
  ap worktrees
  ap launch all
  until_status "$NEXT_CHECK"
  ap check all
  until_status 'b1 fail, b2 exited.*b3 pass'
  run ap status
  assert_output --partial "next: check 2 --restart"
  ap check 2 --restart
  until_status 'b1 fail, b2 pass, b3 pass'
  run cat "$D/checks/b1.r1.md"
  assert_output --partial "verdict: fail"
}

@test "no build passes: each builder gets its findings and a second round passes" {
  touch "$T/ctl/b1.bad" "$T/ctl/b2.bad" "$T/ctl/b3.bad"
  settled
  built
  run ap status
  assert_output --partial "next: round"
  run ap round
  assert_success
  assert_output --partial "round 2"
  test -f "$D/findings/b1.r1.md"
  run cat "$D/findings/b1.r1.md"
  assert_output --partial "c1"
  until_status 'round 2 .*next: launch'
  ap launch all
  until_status 'next: check 1; check 2; check 3'
  run cat "$T/ctl/prompt.b1"
  assert_output --partial "Findings on your build from round 1"
  assert_output --partial "c1: FAIL"
  ap check all
  until_status 'next: judge'
}

@test "checks that fail on main undo the merge and the run goes another round" {
  settled --builders 1
  built
  ap judge
  until_status 'next: merge'
  touch block
  git add block
  git commit -qm "main moved on"
  before="$(git rev-parse HEAD)"
  ap merge
  until_status 'next: round'
  assert_equal "$(git rev-parse HEAD)" "$before"
  test ! -e answer.txt
  run ap status
  assert_output --partial "undone"
  run ap round
  assert_output --partial "round 2"
}

@test "the script has no time, round or cost cap, and every subcommand an agent file names exists" {
  run grep -nE "max[-_](rounds|turns|budget|hours|cost)" "$REPO/skills/autopilot/scripts/autopilot.py" "$REPO/skills/autopilot/scripts/autopilot.sh"
  assert_failure
  run "$A" start --max-rounds 3
  assert_failure
  local c
  for c in init validate try start worktrees launch check drop status wait judge merge round report cleanup assume self-check finish; do
    run "$A" "$c" --help
    assert_success
  done
  for c in $(grep -oE '`S [a-z-]+' "$REPO/agents/director.md" "$REPO/agents/orchestrator.md" | sed 's/.*`S //' | sort -u); do
    run "$A" "$c" --help
    assert_success
  done
}

@test "a criterion without a check or a screen capture is refused, and start needs a clean try" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo x > "$D/DIRECTIVE.md"
  echo '{"criteria": [{"id": "c1", "text": "looks good", "passes": false}]}' > "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial "c1"
  echo '{"criteria": [{"id": "c1", "text": "runs", "check": "no-such-command-xyz", "passes": false}]}' > "$D/criteria.json"
  run ap validate
  assert_success
  run ap try
  assert_failure
  assert_output --partial "c1"
  run ap start
  assert_failure
  echo '{"criteria": [{"id": "c1", "text": "runs", "check": "test -e made", "passes": false}]}' > "$D/criteria.json"
  run ap try
  assert_success
  assert_output --partial "ran without an error"
  run ap start --builders 6
  assert_failure
  run ap start --builders 2
  assert_success
  assert_output --partial "2 builders from"
}

@test "three builders get a worktree and a branch each, outside the project" {
  settled
  run ap status
  assert_output --partial "next: worktrees"
  run ap worktrees
  assert_success
  assert_equal "$(git worktree list | grep -c "auto/.*/b[123]\]")" 3
  assert_equal "$(git worktree list | grep -c "^$P/")" 0
  assert_equal "$(git status --porcelain)" ""
  run ap worktrees
  assert_output --partial "0 made now"
}

@test "headless sessions run in auto mode with no permission prompt, and never with bypassPermissions" {
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  run cat "$T/ctl/flags.b1"
  assert_line "--permission-mode"
  assert_line "auto"
  assert_line "--permission-prompts"
  assert_line "none"
  run grep -rn "bypassPermissions" "$REPO/skills/autopilot" "$REPO/agents/director.md" "$REPO/agents/orchestrator.md" "$REPO/agents/builder.md" "$REPO/agents/checker.md" "$REPO/agents/judge.md"
  assert_failure
}

@test "the criteria are frozen once the run has started" {
  settled
  sed 's/holds 42/holds 7/' "$D/criteria.json" > "$T/c" && cp "$T/c" "$D/criteria.json"
  run ap worktrees
  assert_failure
  assert_output --partial "criteria"
}
