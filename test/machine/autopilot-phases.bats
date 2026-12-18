#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# linux only: its tests drive autopilot.py with stand-ins, and no line of it differs by system (autopilot-directions.bats and autopilot.bats still run on a Mac)
# bats file_tags=feature:autopilot
# A run in phases: one builder session per phase, every builder of the next phase a new session on the kept build,
# nobody stopped because another build passed, the caps, and the merge that waits for the user's yes. Stand-in
# claude, phone-shot and run-agent (test/fixtures/autopilot/).
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

wtree() { echo "$AUTOPILOT_HOME/wt/proj-$(basename "$D")/b$1"; }

@test "phase seed: a builder session builds one phase, and the next phase starts every builder as a new session on the kept build" {
  PHASES=2 settled
  run ap status
  assert_output --partial "phase 1 of 2 round 1"
  built
  # phase 1: the prompt holds that phase's section, the checks of phase 1 and the builder's direction
  run cat "$T/ctl/prompt.b1"
  assert_output --partial "phase 1 of 2"
  assert_output --partial "alpha-part"
  refute_output --partial "beta-part"
  assert_output --partial "answer.txt holds 42"
  refute_output --partial "who.txt names the builder"
  assert_output --partial "Direction: Build phase 1 the Plain way"
  run cat "$T/ctl/prompt.b3"
  assert_output --partial "Direction: Build phase 1 the Tested way"
  assert_equal "$(python3 -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$D/results/b1.r1.json")" 1
  ap judge
  until_status 'next: phase'
  kept="$(cut -d' ' -f1 "$D/jobs/b2.r1.done")"
  run ap phase
  assert_success
  assert_output --partial "phase 2 of 2"
  assert_output --partial "every branch starts at b2's commit ${kept:0:10}"
  local k
  for k in 1 2 3; do
    assert_equal "$(git rev-parse "auto/$(basename "$D")/b$k")" "$kept"
    assert_equal "$(git -C "$(wtree "$k")" rev-parse HEAD)" "$kept"
  done
  until_status 'phase 2 of 2 round 1 .*next: launch 1; launch 2; launch 3'
  again
  # three new sessions, each with phase 2's section, the checks of phases 1 and 2 and its own direction for phase 2
  assert_equal "$(grep -c ' builder ' "$T/ctl/calls")" 6
  run cat "$T/ctl/prompt.b1"
  assert_output --partial "phase 2 of 2"
  assert_output --partial "beta-part"
  refute_output --partial "alpha-part"
  assert_output --partial "answer.txt holds 42"
  assert_output --partial "who.txt names the builder"
  assert_output --partial "Direction: Build phase 2 the Plain way"
  assert_equal "$(python3 -c 'import json, sys; print(len(json.load(open(sys.argv[1]))))' "$D/results/b1.r2.json")" 2
  assert_equal "$(grep -c . "$(wtree 1)/rounds.txt")" 2
}

@test "stop-others is gone: a build that finished waits for the others, and no session is killed" {
  run "$A" stop-others
  assert_failure
  assert_output --partial "unknown subcommand: stop-others"
  touch "$T/ctl/b3.hang"
  settled
  ap worktrees
  ap launch all
  until_status 'b1 done, b2 done, b3 running'
  run ap status
  refute_output --partial "check 1"
  refute_output --partial "stop"
  assert_output --partial "next: wait"
  run kill -0 "$(cat "$D/jobs/b3.r1.pid")"
  assert_success
  run grep -rn "stop-others\|stop_others" "$REPO/skills/autopilot" "$REPO/agents/orchestrator.md"
  assert_failure
}

@test "merge wait: after the last phase the kept build is a branch, the gallery comes from it, and main gets it only when merge runs after the report" {
  settled
  built
  echo b3 > "$T/ctl/keep"
  ap judge
  until_status 'next: phase'
  rid="$(basename "$D")"
  kept="$(cut -d' ' -f1 "$D/jobs/b3.r1.done")"
  run ap phase
  assert_success
  assert_output --partial "branch auto/$rid/kept"
  assert_output --partial "nothing is merged"
  assert_output --partial "next: gallery"
  assert_equal "$(git rev-parse "auto/$rid/kept")" "$kept"
  run ap merge
  assert_failure
  assert_output --partial "refused"
  ap gallery
  until_status 'next: report'
  assert_equal "$(cat "$D/jobs/g.r1.done")" "1 of 1 captured"
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial "**Answer:** The app is built and waits for your yes to go on main; all 2 checks pass."
  assert_output --partial "- The merge waits for your yes."
  ap cleanup
  ap evaluator
  until_status 'merge: waiting for the yes.*next: done'
  # before the yes main lacks the kept commit
  run git merge-base --is-ancestor "$kept" main
  assert_failure
  test ! -e answer.txt
  assert_equal "$(grep -c '"passes": true' "$D/criteria.json")" 2
  # the yes: merge runs, the checks pass on main, and main has the kept commit
  run ap merge
  assert_success
  until_status "b3 merged into main"
  git merge-base --is-ancestor "$kept" main
  assert_equal "$(cat who.txt)" "built by b3"
  run git log --oneline -1
  assert_output --partial "merge b3"
  assert_equal "$(git status --porcelain)" ""
  run ap merge
  assert_output --partial "already done"
  run grep -c 'S merge' "$REPO/agents/evaluator.md"
  refute_output 0
  run grep -c 'S merge' "$REPO/agents/orchestrator.md"
  assert_output 0
}

@test "caps: every headless session carries the cost cap, and a phase at its round cap ends the run capped, unmerged" {
  touch "$T/ctl/b1.bad" "$T/ctl/k2.note"
  settled --builders 2 --session-usd 4 --rounds 2
  built
  local j
  for j in b1 b2 k2; do
    run cat "$T/ctl/flags.$j"
    assert_line "--max-budget-usd"
    assert_line "4"
  done
  run ap round
  assert_output --partial "round 2"
  touch "$T/ctl/b1.bad" "$T/ctl/b2.bad"
  again
  run ap status
  assert_output --partial "next: round"
  run ap round
  assert_success
  assert_output --partial "capped"
  assert_output --partial "next: report"
  run ap status
  assert_output --partial "capped: round cap, phase 1"
  assert_output --partial "next: report"
  run ap report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial "**Answer:** The run stopped at its round limit in phase 1 and kept no version."
  assert_output --partial "**Answer:** No version was kept: the run stopped at its round limit in phase 1."
  assert_output --partial "**Answer:** No version was kept in phase 1, because the run stopped at its round limit."
  assert_output --partial "- Nothing was merged."
  assert_output --partial "- Phase 1 took 2 rounds, and the Plain builder's version came out best."
  assert_output --partial "- In phase 1 the other versions were set aside: the Tabled builder's (1 of 2 checks)."
  assert_output --partial "- Round 2 of phase 1 went on from the Tabled builder's version."
  run ap merge
  assert_failure
  test ! -e answer.txt
  until_status 'next: cleanup'
}

@test "caps: the defaults are 6 dollars a session and 3 rounds a phase, and a session that ends at its cost cap is out of the round" {
  touch "$T/ctl/b2.budget"
  settled --builders 2
  run python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["caps"])' "$D/state.json"
  assert_output "{'session': 6.0, 'rounds': 3}"
  ap worktrees
  ap launch all
  until_status 'b1 done, b2 dropped.*next: check 1$'
  run cat "$T/ctl/flags.b1"
  assert_line "--max-budget-usd"
  assert_line "6"
  assert_equal "$(grep -c '^b2 builder' "$T/ctl/calls")" 1
  # a cap given in AUTOPILOT_CLAUDE_FLAGS is not doubled
  run grep -c -- "--max-budget-usd" "$T/ctl/flags.b1"
  assert_output 1
}

@test "start needs no approach file, and validate a phase on every criterion and a section per phase" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  G='"gallery": [{"title": "a", "input": "b", "screen": "text made"}]'
  printf -- '- "x"\n\n## Phase 1\n\nall of it\n' > "$D/DIRECTIVE.md"
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "test -e made", "passes": false}], '"$G"'}' > "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial "c1 has no phase"
  echo '{"criteria": [{"id": "c1", "phase": 1, "text": "runs", "short": "It runs", "check": "test -e made", "passes": false}, {"id": "c2", "phase": 3, "text": "runs", "short": "It runs", "check": "test -e made", "passes": false}], '"$G"'}' > "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial "numbered 1 to"
  sed 's/"phase": 3/"phase": 2/' "$D/criteria.json" > "$T/c" && cp "$T/c" "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial '`## Phase 2`'
  printf '\n## Phase 2\n\nthe rest\n' >> "$D/DIRECTIVE.md"
  run env PYTHONWARNINGS=error "$A" validate
  assert_success
  assert_output --partial "2 phases"
  ap try
  test ! -e "$D/approaches"
  run ap start --builders 2
  assert_success
  assert_output --partial "2 phases"
  assert_output --partial '$6 a session'
  assert_output --partial "3 rounds a phase"
}

@test "init --from takes the directive, criteria and gallery of an earlier run, passes false again, and the report compares with it" {
  mkdir -p "$T/old/logs"
  echo '{"run": "0000-old", "project": "/nowhere/old"}' > "$T/old/state.json"
  printf -- '## The user'"'"'s words\n\n- "the old idea"\n' > "$T/old/DIRECTIVE.md"
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "true", "passes": true}], "gallery": [{"title": "a", "input": "b", "screen": "text x"}]}' > "$T/old/criteria.json"
  run ap init --from "$T/old"
  assert_success
  assert_output --partial "1 criteria and 1 gallery item"
  D="$P/plans/auto/$(ls plans/auto)"
  grep -q "the old idea" "$D/DIRECTIVE.md"
  assert_equal "$(grep -c '"passes": false' "$D/criteria.json")" 1
  run python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["against"])' "$D/state.json"
  assert_output "$T/old"
  run ap init --from "$T/none"
  assert_failure
  assert_output --partial "refused"
}
