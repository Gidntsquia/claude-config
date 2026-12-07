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
  until_status 'next: gallery'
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
  touch "$T/ctl/k1.fail" "$T/ctl/k2.noline" "$T/ctl/k3.fail"
  settled
  ap worktrees
  ap launch all
  until_status "$NEXT_CHECK"
  ap check all
  until_status 'b1 fail, b2 exited.*b3 fail'
  run ap status
  assert_output --partial "next: check 2 --restart"
  ap check 2 --restart
  until_status 'b1 fail, b2 pass, b3 fail'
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
  assert_output --partial "Findings from round 1"
  assert_output --partial "c1: FAIL"
  ap check all
  until_status 'next: judge'
}

@test "no build passes: every branch starts the next round at the best build's commit, each builder with another finding first" {
  # b1 fails both criteria, b2 and b3 fail one: b2 is the best (most passed, lowest number)
  touch "$T/ctl/b1.worse" "$T/ctl/b2.bad" "$T/ctl/b3.bad"
  settled
  built
  best="$(cut -d' ' -f1 "$D/jobs/b2.r1.done")"
  run ap round
  assert_success
  assert_output --partial "every branch starts at b2's commit ${best:0:10}"
  local k
  for k in 1 2 3; do
    assert_equal "$(git rev-parse "auto/$(basename "$D")/b$k")" "$best"
    assert_equal "$(git -C "$AUTOPILOT_HOME/wt/proj-$(basename "$D")/b$k" rev-parse HEAD)" "$best"
    assert_equal "$(cat "$AUTOPILOT_HOME/wt/proj-$(basename "$D")/b$k/who.txt")" "built by b2"
  done
  run cat "$D/findings/b1.r1.md"
  assert_output --partial "1. c1 fails"
  assert_output --partial "Begin with finding 1,"
  # a builder that adds no commit to the seed has not finished
  cd "$AUTOPILOT_HOME/wt/proj-$(basename "$D")/b1"
  run env AUTOPILOT_JOB=b1 AUTOPILOT_ROUND=2 "$A" finish --run "$D" --what "nothing new" --start "true"
  assert_failure
  assert_output --partial "no commit of yours"
}

@test "a build failed by its checker: its finding lines are numbered and builder k begins with finding k, wrapping" {
  touch "$T/ctl/k1.fail" "$T/ctl/k2.fail" "$T/ctl/k3.fail"
  settled
  built
  ap round
  run cat "$D/findings/b1.r1.md"
  assert_output --partial "1. Check edited to pass | c1, the check was edited to pass"
  assert_output --partial "2. who.txt was written by hand"
  assert_output --partial "Begin with finding 1,"
  run grep -h "Begin with finding" "$D/findings/b2.r1.md" "$D/findings/b3.r1.md"
  assert_equal "$(printf '%s\n' "$output" | cut -d, -f1 | tr '\n' '|')" "Begin with finding 2|Begin with finding 1|"
}

@test "one build passed while the others are unfinished: status says stop-others, which ends them, and the merge is next" {
  touch "$T/ctl/b2.hang" "$T/ctl/b3.hang"
  settled
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  ap check 1
  until_status 'next: stop-others'
  run ap status
  assert_output --partial "b2 running"
  run ap stop-others
  assert_success
  assert_output --partial "ended b2, b3"
  assert_output --partial "next: merge"
  run ap status
  assert_output --partial "b2 stopped, b3 stopped"
  assert_output --partial "kept: b1"
  assert_output --partial "next: merge"
  run grep -c ' judge ' "$T/ctl/calls"
  assert_output 0
  local pid
  for pid in $(cat "$D/jobs/b2.r1.pid" "$D/jobs/b3.r1.pid"); do
    run kill -0 "$pid"
    assert_failure
  done
  ap merge
  until_status 'next: gallery'
  assert_equal "$(cat who.txt)" "built by b1"
}

@test "two builds that passed before the third finished go to the judge once the third is stopped" {
  touch "$T/ctl/b3.hang"
  settled
  ap worktrees
  ap launch all
  until_status 'next: check 1; check 2'
  ap check all
  until_status 'checks: b1 pass, b2 pass.*next: stop-others'
  run ap stop-others
  assert_output --partial "ended b3"
  assert_output --partial "next: judge"
  until_status 'next: judge'
}

@test "a check that asks a model passes when it fails once in three runs and fails when it fails twice" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo '- "x"' > "$D/DIRECTIVE.md"
  crit() {
    cat > "$D/criteria.json" <<J
{"criteria": [{"id": "c1", "text": "the model agrees", "short": "The model agrees", "model": true, "passes": false,
  "check": "echo run >> \"\$AUTOPILOT_RUN_DIR/runs.$1\"; test \"\$(grep -c . \"\$AUTOPILOT_RUN_DIR/runs.$1\")\" $2"}],
 "gallery": [{"title": "The answer", "input": "What is the answer?", "screen": "text answer.txt"}]}
J
  }
  crit once "-ne 1"      # fails the first run only
  run ap try
  assert_success
  assert_output --partial "1 already pass"
  assert_equal "$(grep -c . "$D/runs.once")" 3
  crit twice "-gt 2"     # fails the first two runs
  run ap try
  assert_output --partial "0 already pass"
  assert_equal "$(grep -c . "$D/runs.twice")" 2
  crit never "-gt 0"     # passes at once: two runs are enough
  run ap try
  assert_output --partial "1 already pass"
  assert_equal "$(grep -c . "$D/runs.never")" 2
  echo '{"criteria": [{"id": "c1", "text": "t", "short": "s", "model": "yes", "check": "true", "passes": false}], "gallery": [{"title": "a", "input": "b", "screen": "text x"}]}' > "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial "model is true or false"
}

@test "finish needs what was built in 25 words and the start command, and the checker is given both" {
  touch "$T/ctl/b1.bare"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  run cat "$D/logs/b1.r1.a1.log"
  assert_output --partial "not finished: add --what"
  run cat "$D/jobs/b1.r1.what.json"
  assert_output --partial '"start": "cat answer.txt"'
  cd "$AUTOPILOT_HOME/wt/proj-$(basename "$D")/b1"
  run env AUTOPILOT_JOB=b1 "$A" finish --run "$D" --start "true" --what "one two three four five six seven eight nine ten one two three four five six seven eight nine ten one two three four five six"
  assert_failure
  assert_output --partial "25 at most"
  cd "$P"
  ap check 1
  until_status 'next: judge'
  run cat "$T/ctl/prompt.k1"
  assert_output --partial "What: A file that holds the answer, made by b1"
  assert_output --partial 'Start command: `cat answer.txt`'
  run grep -c "untrue" "$REPO/agents/checker.md"
  refute_output 0
}

@test "validate refuses a criterion without a short line of 60 characters and a run without 1 to 4 gallery items" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo '- "x"' > "$D/DIRECTIVE.md"
  crit() { printf '{"criteria": [{"id": "c1", "text": "runs", %s "check": "true", "passes": false}]%s}\n' "$1" "$2" > "$D/criteria.json"; }
  item='{"title": "A lab", "input": "grade 7 lab on cells", "screen": "html out/lab.html"}'
  crit '' ", \"gallery\": [$item]"
  run ap validate
  assert_failure
  assert_output --partial "c1 has no short"
  crit '"short": "0123456789 0123456789 0123456789 0123456789 0123456789 0123456",' ", \"gallery\": [$item]"
  run ap validate
  assert_failure
  assert_output --partial "60 at most"
  crit '"short": "It runs",' ''
  run ap validate
  assert_failure
  assert_output --partial "no gallery"
  crit '"short": "It runs",' ", \"gallery\": [$item, $item, $item, $item, $item]"
  run ap validate
  assert_failure
  assert_output --partial "1 to 4 items"
  crit '"short": "It runs",' ', "gallery": [{"title": "A lab", "input": "grade 7 lab", "screen": "out/lab.html"}]'
  run ap validate
  assert_failure
  assert_output --partial "gallery item 1: screen"
  crit '"short": "It runs",' ", \"gallery\": [$item]"
  run ap validate
  assert_success
  assert_output --partial "gallery: 1 item"
}

@test "validate refuses a directive that quotes none of the user's words, which the report prints as Asked" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "true", "passes": false}], "gallery": [{"title": "a", "input": "b", "screen": "text x"}]}' > "$D/criteria.json"
  echo "Make it run." > "$D/DIRECTIVE.md"
  run ap validate
  assert_failure
  assert_output --partial "DIRECTIVE.md quotes none of the user's words"
  printf '## The user'"'"'s words\n\n- "Make it run"\n' > "$D/DIRECTIVE.md"
  run ap validate
  assert_success
}

@test "try prints the allow rule while the user's settings do not hold it, so a refused start has an answer" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo '- "x"' > "$D/DIRECTIVE.md"
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "true", "passes": false}], "gallery": [{"title": "a", "input": "b", "screen": "text x"}]}' > "$D/criteria.json"
  run ap try
  assert_success
  assert_output --partial "allow rule: Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)"
  mkdir -p "$TEST_HOME/.claude"
  echo '{"permissions": {"allow": ["Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)"]}}' > "$TEST_HOME/.claude/settings.json"
  run ap try
  assert_success
  refute_output --partial "allow rule"
  # the director: the Start option names the command, a refused start ends with the rule, the hand-over has no `at`
  run grep -c 'Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:\*)' "$REPO/agents/director.md"
  assert_output 1
  run grep -ci "refused" "$REPO/agents/director.md"
  refute_output 0
  run grep -c "after window" "$REPO/agents/director.md"
  assert_output 0
  run grep -c 'with no `at`' "$REPO/agents/director.md"
  refute_output 0
  run grep -c -- '--relaunch' "$REPO/agents/director.md"
  refute_output 0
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
  for c in init validate try start worktrees launch check drop status wait stop-others judge merge round gallery report cleanup evaluator assume self-check finish; do
    run "$A" "$c" --help
    assert_success
  done
  for c in $(grep -ohE '`S [a-z-]+' "$REPO/agents/director.md" "$REPO/agents/orchestrator.md" "$REPO/agents/builder.md" "$REPO/agents/evaluator.md" | sed 's/.*`S //' | sort -u); do
    run "$A" "$c" --help
    assert_success
  done
}

@test "a criterion without a check or a screen capture is refused, and start needs a clean try" {
  ap init
  D="$P/plans/auto/$(ls plans/auto)"
  echo '- "x"' > "$D/DIRECTIVE.md"
  G='"gallery": [{"title": "a", "input": "b", "screen": "text made"}]'
  echo '{"criteria": [{"id": "c1", "text": "looks good", "short": "Looks good", "passes": false}], '"$G"'}' > "$D/criteria.json"
  run ap validate
  assert_failure
  assert_output --partial "c1"
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "no-such-command-xyz", "passes": false}], '"$G"'}' > "$D/criteria.json"
  run ap validate
  assert_success
  run ap try
  assert_failure
  assert_output --partial "c1"
  run ap start
  assert_failure
  echo '{"criteria": [{"id": "c1", "text": "runs", "short": "It runs", "check": "test -e made", "passes": false}], '"$G"'}' > "$D/criteria.json"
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
