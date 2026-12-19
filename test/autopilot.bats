#!/usr/bin/env bats
# The unattended workflow's script driven the way its orchestrator drives it, with a stand-in claude and phone-shot
# (fixtures/autopilot/): one run through two phases to the merge, and one that fails and stops at its round limit.
load helpers/common

A="$REPO/skills/autopilot/scripts/autopilot.sh"

setup() {
  ! on_windows || skip "autopilot starts detached jobs and needs git worktrees and a Unix process table"
  temp_home
  T="$(cd "$BATS_TEST_TMPDIR" && pwd -P)"; P="$T/proj"
  mkdir -p "$P" "$T/ctl"
  export AUTOPILOT_HOME="$T/ah" FAKE_CTL="$T/ctl" AUTOPILOT_POLL=0.1
  export AUTOPILOT_CLAUDE="$FIX/autopilot/claude" AUTOPILOT_PHONE_SHOT="$FIX/autopilot/phone-shot.sh"
  export AUTOPILOT_RUN_AGENT="$FIX/autopilot/run-agent.sh"
  export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
  unset AUTOPILOT_PHASE AUTOPILOT_RUN_DIR AUTOPILOT_JOB AUTOPILOT_ROUND AUTOPILOT_STALL_MIN AUTOPILOT_RESET_IN AUTOPILOT_CLAUDE_FLAGS
  cd "$P" || return 1
  git init -q -b main; echo hi >README; git add README; git commit -qm init
}
teardown() {
  [ -n "${T:-}" ] || return 0
  cd /
  local f
  for f in "$T"/proj/plans/auto/*/jobs/*.pid; do
    [ -f "$f" ] || continue
    kill -9 -- "-$(cat "$f")" 2>/dev/null || kill -9 "$(cat "$f")" 2>/dev/null || true
  done
}

# ap <subcommand...>: one call, its output in $output; it must succeed. Its jobs outlive it, so they get no bats pipe.
ap() { echo "ap $*"; run_ap "$@"; assert_success; }
run_ap() { status=0; without_bats_fds "$A" "$@" >"$T/out" 2>&1 || status=$?; output="$(cat "$T/out")"; }
status_has() { "$A" status | grep -qE -- "$1"; }
until_status() { wait_until 30 status_has "$1" || fail "status never matched /$1/: $("$A" status)"; }
prompt() { output="$(cat "$T/ctl/prompt.$1")"; }

# begun <phases> <start flags...>: directive, two criteria (the second in the last phase), one gallery item, started
begun() {
  local n="$1"; shift
  ap init
  D="$P/plans/auto/$(ls "$P/plans/auto")"
  printf '# Directive\n\n## The user'"'"'s words\n\n- "Make answer.txt hold 42, and\n  say who made it"\n\n## What to build\n\nMake answer.txt hold 42.\n\n## Phase 1\n\nThe answer file (alpha-part).\n' >"$D/DIRECTIVE.md"
  [ "$n" = 1 ] || printf '\n## Phase 2\n\nThe who file (beta-part).\n' >>"$D/DIRECTIVE.md"
  cat >"$D/criteria.json" <<J
{"criteria": [
 {"id": "c1", "phase": 1, "text": "answer.txt holds 42", "short": "The answer file holds 42", "check": "test \"\$(cat answer.txt)\" = 42", "passes": false},
 {"id": "c2", "phase": $n, "text": "who.txt names the builder", "short": "The who file names its maker", "check": "grep -q built who.txt", "screen": "text who.txt", "passes": false}],
 "gallery": [{"title": "The answer", "input": "What is the answer?", "screen": "text answer.txt"}]}
J
  ap validate; ap try; ap start "$@"; ap worktrees
}
directed() { until_status 'next: directions'; ap directions; until_status 'next: launch 1'; }
# checked <the status line when all builds are in>: every builder of the round built and checked
checked() { ap launch all; until_status "$1"; ap check all; until_status 'next: (judge|phase|round)'; }

# why: branch skills/autopilot/scripts/autopilot.py:main
@test "smoke autopilot: two builders go through two phases, findings go back, a judge picks, and main changes only on merge" {
  touch "$T/ctl/d.equal1"                      # phase 1's first two directions are the same
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note" "$T/ctl/k2.test"   # b1 gets two findings, b2 one; b2's checker writes a test
  begun 2 --builders 2
  directed
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 2
  prompt d; assert_output --partial 'same `Name:` line'
  checked "next: check 1; check 2"
  local best; best="$(cut -d' ' -f1 "$D/jobs/b2.r1.done")"
  prompt b1; assert_output --partial "alpha-part"; refute_output --partial "beta-part"
  assert_output --partial "Direction: Build phase 1 the Plain way"

  # round 2 starts at the build with the fewest open findings, and every builder is told them
  ap round
  assert_output --partial "every branch starts at b2's commit ${best:0:10}"
  checked "next: check 1; check 2"
  prompt b1; assert_output --partial "1. Paper not tried | the answer was not tried on paper"
  prompt k1; assert_output --partial "carried: Paper not tried"
  grep -q '"p1/k2-answer.sh"' "$D/results/b1.r2.tests.json"   # the checker's own test ran on the later build

  # two clean builds go to the judge
  "$A" status | grep -q "next: judge"
  echo b1 >"$T/ctl/keep"
  ap judge; until_status 'kept: b1.*next: phase'
  grep -q "b1 vs b2" "$D/JUDGE.md"

  # phase 2: new sessions on the kept build; directions that differ only in their names are sent back once
  touch "$T/ctl/d.nameonly1" "$T/ctl/k1.note"
  best="$(cut -d' ' -f1 "$D/jobs/b1.r2.done")"
  ap phase
  assert_output --partial "every branch starts at b1's commit ${best:0:10}"
  assert_equal "$(git rev-parse "auto/$(basename "$D")/b2")" "$best"
  directed
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 4
  prompt d; assert_output --partial "differ only in their names"
  checked "next: check 1; check 2"
  prompt b2; assert_output --partial "beta-part"; refute_output --partial "alpha-part"

  # one clean build is kept without a judge, as a branch; main has it only after `merge`, which waits for the report
  ap judge; assert_output --partial "b2 is the only clean build of the round; kept without a judge"
  assert_equal "$(grep -c ' judge ' "$T/ctl/calls")" 1
  ap phase
  assert_output --partial "b2 is kept as branch auto/$(basename "$D")/kept"
  run_ap merge; assert_failure; assert_output --partial "refused"
  ap gallery; until_status 'next: report'
  ap report
  run grep -F '**Answer:**' "$D/REPORT.md"
  assert_output --partial "The app is built and waits for your yes to go on main; all 2 checks pass."
  assert_equal "$(git status --porcelain; ls)" "$(printf 'README\nplans')"
  ap merge; until_status "b2 merged into main"
  assert_equal "$(cat who.txt)" "built by b2"
}

# why: branch skills/autopilot/scripts/autopilot.py:caps
@test "autopilot: a run whose build fails its check ends at its round limit, keeps nothing, and its report says which check failed" {
  touch "$T/ctl/b1.bad"
  begun 1 --builders 1 --rounds 1 --session-usd 4
  directed
  checked "next: check 1"
  run grep -A1 -- '--max-budget-usd' "$T/ctl/flags.b1"
  a_line '^4$'
  ap round
  assert_output --partial "capped"
  ap report
  output="$(cat "$D/REPORT.md")"
  assert_output --partial "**Answer:** The run stopped at its round limit in phase 1 and kept no version."
  assert_output --partial "1 of 2 checks failed: The answer file holds 42."
  run_ap merge; assert_failure
  assert_equal "$(ls)" "$(printf 'README\nplans')"
}
