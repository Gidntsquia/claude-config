# story_autopilot (helpers/stories.bash): the unattended workflow's script driven the way its orchestrator drives it,
# with a stand-in claude and phone-shot (fixtures/autopilot/). Two runs, one after the other; test/autopilot.bats reads
# their steps: `phases` is a run through two phases to the merge, checked as it goes; the others are a capped run.
# shellcheck disable=SC2034  # status and output are read by the assertions
A="$REPO/skills/autopilot/scripts/autopilot.sh"

story_autopilot() {
  ! on_windows || return 0
  two_phases > "$BATS_FILE_TMPDIR/step.phases" 2>&1 # not through `step`, whose `||` would switch its set -e off
  echo $? > "$BATS_FILE_TMPDIR/step.phases.rc"
  (
    trap jobs_end EXIT
    capped_run
  )
}

# project <folder>: a home, a project with one commit and the stand-ins in it, and the project as working folder
project() {
  mkdir -p "$1"
  T="$(cd "$1" && pwd -P)"
  P="$T/proj"
  temp_home "$T/home"
  mkdir -p "$P" "$T/ctl"
  export AUTOPILOT_HOME="$T/ah" FAKE_CTL="$T/ctl" AUTOPILOT_POLL=0.1
  export AUTOPILOT_CLAUDE="$FIX/autopilot/claude" AUTOPILOT_PHONE_SHOT="$FIX/autopilot/phone-shot.sh"
  export AUTOPILOT_RUN_AGENT="$FIX/autopilot/run-agent.sh"
  git_identity
  unset AUTOPILOT_PHASE AUTOPILOT_RUN_DIR AUTOPILOT_JOB AUTOPILOT_ROUND
  unset AUTOPILOT_STALL_MIN AUTOPILOT_RESET_IN AUTOPILOT_CLAUDE_FLAGS
  cd "$P" || return 1
  git init -q -b main
  echo hi > README
  git add README
  git commit -qm init
}
jobs_end() {
  [ -n "${T:-}" ] || return 0
  cd /
  local f
  for f in "$T"/proj/plans/auto/*/jobs/*.pid; do
    [ -f "$f" ] || continue
    kill -9 -- "-$(cat "$f")" 2> /dev/null || kill -9 "$(cat "$f")" 2> /dev/null || true
  done
}

# ap <subcommand...>: one call, its output in $output; it must succeed. Its jobs outlive it, so they get no bats pipe.
ap() {
  echo "ap $*"
  run_ap "$@"
  assert_success
}
run_ap() {
  status=0
  without_bats_fds "$A" "$@" > "$T/out" 2>&1 || status=$?
  output="$(cat "$T/out")"
}
# until_status <regexp>: until the status line matches; `wait` is how the orchestrator waits, one call until a job ends
until_status() {
  local end=$((SECONDS + 30)) line=""
  while [ "$SECONDS" -lt "$end" ]; do
    line="$("$A" wait --minutes 0.5)"
    if grep -qE -- "$1" <<< "$line"; then return 0; fi
    sleep 0.05
  done
  fail "status never matched /$1/: $line"
}
prompt() { output="$(cat "$T/ctl/prompt.$1")"; }

# begun <phases> <start flags...>: directive, two criteria (the second in the last phase), one gallery item, started
begun() {
  local n="$1" # the number of phases
  shift
  ap init
  D="$P/plans/auto/$(ls "$P/plans/auto")"
  cat > "$D/DIRECTIVE.md" << 'M'
# Directive

## The user's words

- "Make answer.txt hold 42, and
  say who made it"

## What to build

Make answer.txt hold 42.

## Phase 1

The answer file (alpha-part).
M
  [ "$n" = 1 ] || printf '\n## Phase 2\n\nThe who file (beta-part).\n' >> "$D/DIRECTIVE.md"
  cat > "$D/criteria.json" << J
{"criteria": [
 {"id": "c1", "phase": 1, "text": "answer.txt holds 42", "short": "The answer file holds 42", "check": "test \"\$(cat answer.txt)\" = 42", "passes": false},
 {"id": "c2", "phase": $n, "text": "who.txt names the builder", "short": "The who file names its maker", "check": "grep -q built who.txt", "screen": "text who.txt", "passes": false}],
 "gallery": [{"title": "The answer", "input": "What is the answer?", "screen": "text answer.txt"}]}
J
  ap validate
  ap try
  ap start "$@"
  ap worktrees
}
directed() {
  until_status 'next: directions'
  ap directions
  until_status 'next: launch 1'
}
# checked <the status line when all builds are in>: every builder of the round built and checked
checked() {
  ap launch all
  until_status "$1"
  ap check all
  until_status 'next: (judge|phase|round)'
}

# two_phases: in a shell that ends at the first command that fails, and says which
two_phases() (
  set -eE
  trap 'echo "failed at line $LINENO: $BASH_COMMAND"' ERR
  trap jobs_end EXIT
  project "$BATS_FILE_TMPDIR/phases"
  first_round
  second_round
  second_phase
  merged_after_the_report
)

first_round() {
  touch "$T/ctl/d.equal1"                                  # phase 1's first two directions are the same
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note" "$T/ctl/k2.test" # b1 gets two findings, b2 one; b2's checker writes a test
  begun 2 --builders 2
  directed
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 2
  prompt d
  assert_output --partial 'same `Name:` line'
  checked "next: check 1; check 2"
  prompt b1
  assert_output --partial "alpha-part"
  refute_output --partial "beta-part"
  assert_output --partial "Direction: Build phase 1 the Plain way"
}

# second_round: it starts at the build with the fewest open findings, and every builder is told them
second_round() {
  local best
  best="$(cut -d' ' -f1 "$D/jobs/b2.r1.done")"
  ap round
  assert_output --partial "every branch starts at b2's commit ${best:0:10}"
  checked "next: check 1; check 2"
  prompt b1
  assert_output --partial "1. Paper not tried | the answer was not tried on paper"
  prompt k1
  assert_output --partial "carried: Paper not tried"
  grep -q '"p1/k2-answer.sh"' "$D/results/b1.r2.tests.json" # the checker's own test ran on the later build

  # two clean builds go to the judge
  "$A" status | grep -q "next: judge"
  echo b1 > "$T/ctl/keep"
  ap judge
  until_status 'kept: b1.*next: phase'
  grep -q "b1 vs b2" "$D/JUDGE.md"
}

# second_phase: new sessions on the kept build; directions that differ only in their names are sent back once
second_phase() {
  local best
  touch "$T/ctl/d.nameonly1" "$T/ctl/k1.note"
  best="$(cut -d' ' -f1 "$D/jobs/b1.r2.done")"
  ap phase
  assert_output --partial "every branch starts at b1's commit ${best:0:10}"
  assert_equal "$(git rev-parse "auto/$(basename "$D")/b2")" "$best"
  directed
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 4
  prompt d
  assert_output --partial "differ only in their names"
  checked "next: check 1; check 2"
  prompt b2
  assert_output --partial "beta-part"
  refute_output --partial "alpha-part"
  ap judge # one clean build is kept without a judge
  assert_output --partial "b2 is the only clean build of the round; kept without a judge"
  assert_equal "$(grep -c ' judge ' "$T/ctl/calls")" 1
}

# merged_after_the_report: the kept build is a branch; main has it only after `merge`, which waits for the report
merged_after_the_report() {
  ap phase
  assert_output --partial "b2 is kept as branch auto/$(basename "$D")/kept"
  run_ap merge
  assert_failure
  assert_output --partial "refused"
  ap gallery
  until_status 'next: report'
  ap report
  output="$(grep -F '**Answer:**' "$D/REPORT.md")"
  assert_output --partial "The app is built and waits for your yes to go on main; all 2 checks pass."
  assert_equal "$(
    git status --porcelain
    ls
  )" "$(printf 'README\nplans')"
  ap merge
  until_status "b2 merged into main"
  assert_equal "$(cat who.txt)" "built by b2"
}

# capped_run: one builder whose build fails its check, one round allowed
capped_run() {
  project "$BATS_FILE_TMPDIR/capped" || return 1
  touch "$T/ctl/b1.bad"
  begun 1 --builders 1 --rounds 1 --session-usd 4 && directed && checked "next: check 1" || return 1
  step round "$A" round
  step report "$A" report
  step merge "$A" merge
  step main ls
}
