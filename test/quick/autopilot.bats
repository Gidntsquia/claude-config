#!/usr/bin/env bats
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

@test "the criteria are frozen once the run has started" {
  settled
  sed 's/holds 42/holds 7/' "$D/criteria.json" > "$T/c" && cp "$T/c" "$D/criteria.json"
  run ap worktrees
  assert_failure
  assert_output --partial "criteria"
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
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  assert_equal "$(cat answer.txt)" 42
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
  until_status 'next: merge'
  run ap judge
  assert_output --partial "already"
  ap merge
  until_status 'next: report'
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
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial "Usage-limit waits: 1"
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

@test "a refused action and an assumption reach ASSUMED.md and the report" {
  echo '[{"tool_name": "Bash", "tool_input": {"command": "rm -rf build-cache"}}]' > "$T/ctl/b1.denials"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  run ap assume "took the first reading of the directive"
  assert_success
  run cat "$D/ASSUMED.md"
  assert_output --partial "rm -rf build-cache"
  assert_output --partial "took the first reading"
}

@test "the report is numbered 780x1688 screens, bannered, verdict first, with every part the plan names" {
  settled
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  run ap report
  assert_success
  assert_output --partial "780x1688"
  n="$(grep -c . "$D/report/screens.txt")"
  assert_equal "$n" 7
  run grep -c "^## RUN [0-9a-f-]* - [1-7] of 7: " "$D/REPORT.md"
  assert_output 7
  run sed -n 1p "$D/REPORT.md"
  assert_output --partial "1 of 7: MERGED"
  run grep "^## RUN" "$D/REPORT.md"
  assert_equal "$(printf '%s\n' "$output" | sed 's/.* of 7: //; s/Why b[1-3] was kept/Why kept/' | tr '\n' '|')" \
    "MERGED|c1: pass|c2: pass|Why kept|Assumed|Not done|Rounds and time|"
  run grep -A2 ": Assumed" "$D/REPORT.md"
  assert_output --partial "none"
  # each screen: 5 to 8 lines under its banner (a title and 4 to 7 short lines)
  run awk '/^## RUN/ { if (c && (c < 4 || c > 7)) bad++; c = 0; next } /^- / { c++; if (length($0) > 60) bad++ } END { if (c < 4 || c > 7) bad++; print bad + 0 }' "$D/REPORT.md"
  assert_output 0
  for f in "$D"/report/0[1-7].html; do
    grep -q "RUN .* - [1-7] of 7" "$f" || fail "no banner in $f"
  done
  ap cleanup
  until_status 'next: done'
  assert_equal "$(git worktree list | grep -c .)" 1
  assert_equal "$(git branch | grep -c 'auto/')" 3
}

@test "the report gives the run's real length from start to merge: minutes under an hour, hours and minutes above" {
  settled
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  ap report
  # a run of a few seconds is 1 min, never 0.0 hours
  run cat "$D/REPORT.md"
  refute_output --partial "0.0"
  refute_output --partial "hours"
  assert_output --partial "3 builders, 1 round, 1 min."
  assert_output --partial "- Run time: 1 min"
  span() {
    python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s["started"] = s["finished"] - float(sys.argv[2]); json.dump(s, open(p, "w"))' "$D/state.json" "$1"
    ap report
    cat "$D/REPORT.md"
  }
  run span 840
  assert_output --partial "3 builders, 1 round, 14 min."
  assert_output --partial "- Run time: 14 min"
  run span 3590
  assert_output --partial "- Run time: 1 h 0 min"
  run span 7500
  assert_output --partial "3 builders, 1 round, 2 h 5 min."
  assert_output --partial "- Run time: 2 h 5 min"
  refute_output --partial "hours"
}

@test "a run that did not merge says NOT MERGED first and lists what is not done" {
  touch "$T/ctl/b1.bad"
  settled --builders 1
  built
  ap assume "stopped here for the test" --not-done
  run ap report
  assert_success
  run sed -n 1p "$D/REPORT.md"
  assert_output --partial "NOT MERGED"
  run grep -A4 ": Not done" "$D/REPORT.md"
  assert_output --partial "c1"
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
