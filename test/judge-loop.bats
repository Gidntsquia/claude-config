#!/usr/bin/env bats
# The judge-loop script in number mode (a command prints the score, no session is started): two rounds run once for the
# file, read by each test.
load helpers/common

JL="$REPO/skills/judge-loop/scripts/judge-loop.py"

project() { # project <folder>: a git project with a plans/ folder; the shell moves into it
  mkdir -p "$1/plans"
  cd "$1" || return 1
  git init -q -b main
  echo 'plans/' > .gitignore
  git config user.name test
  git config user.email test@example.invalid
}
plan() { # plan <mode> <capture file> <the mode's own lines>
  printf '# Spec: a scratch thing\n\n## Judged loop\nMode: %s\nWanted: a calm picture of a heron in shallow water\nCapture: `cp %s "$LOOP_OUT/%s"`\n%s\nGuard: `test ! -e broken`\nTime limit: 2h\n' \
    "$1" "$2" "$2" "$3" > plans/PLAN.md
}
cand() {
  echo "$2" > "$FILE"
  "$JL" cand "$1" "fault $1" "change $1"
}

setup_file() {
  ! on_windows || return 0
  temp_home "$BATS_FILE_TMPDIR/home"
  project "$BATS_FILE_TMPDIR/number"
  FILE=n.txt
  plan number n.txt 'Metric: `cat n.txt`
Direction: lower
Target: 2'
  echo 10 > n.txt
  git add .
  git commit -qm start
  step early "$JL" baseline
  step check "$JL" check
  step baseline "$JL" baseline
  # round 1: the lowest candidate breaks the guard, so the next lowest is kept
  step c1 cand 1 8
  touch broken
  step c2 cand 2 1
  rm -f broken
  step c3 cand 3 9
  step round1 "$JL" round
  git show main:n.txt > "$BATS_FILE_TMPDIR/kept"
  # round 2: one candidate reaches the target
  step c1 cand 1 7
  step c2 cand 2 2
  step c3 cand 3 12
  step round2 "$JL" round
  step status "$JL" status
  step page "$JL" page
}
setup() { ! on_windows || skip "the loop starts shell commands and headless sessions the Unix way"; }

# why: branch skills/judge-loop/scripts/judged_loop/rounds.py:run_round
@test "smoke judge-loop: number mode keeps the best candidate that passes the guard and ends when one reaches the target" {
  saw early
  assert_failure
  assert_output --partial "run check first"
  saw check
  assert_success
  assert_output --partial "number mode, the metric prints 10 and Guard exits 0"
  saw baseline
  assert_output --partial "score 10"
  # the lowest score broke the guard, so the round keeps nothing and git stays where it was
  saw round1
  assert_success
  assert_output --partial "candidate 2 scored 1, below the kept best's 10, but the guard failed (exit 1); all discarded"
  assert_equal "$(cat "$BATS_FILE_TMPDIR/kept")" 10
  saw round2
  assert_output --partial "kept candidate 2"
  assert_output --partial "score 2 (was 10); PASS: the target 2 is met"
  saw status
  assert_output --partial "passed; kept best"
  saw page
  assert_output --partial "page: plans/loop/page.html, 2 round(s)"
  # shellcheck disable=SC2034  # the assertions read it
  output="$(cut -f1,2,4,5 "$BATS_FILE_TMPDIR/number/plans/loop/results.tsv")"
  a_line "^1	2	1	discard$"
  a_line "^2	2	2	keep$"
}
