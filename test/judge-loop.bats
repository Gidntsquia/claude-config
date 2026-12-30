#!/usr/bin/env bats
# The judge-loop script in number mode (a command prints the score, no session is started): two rounds, run by the one
# test that reads them.
# runs beside the others: it starts some fifty small programs, each after the one before it
load helpers/common

JL="$REPO/skills/judge-loop/scripts/judge-loop.py"

project() { # project <folder>: a git project with a plans/ folder; the shell moves into it
  mkdir -p "$1/plans"
  cd "$1" || return 1
  git init -q -b main
  echo 'plans/' > .gitignore
  git_identity
}
plan() { # plan <mode> <capture file> <the mode's own lines>
  printf '# Spec: a scratch thing\n\n## Judged loop\nMode: %s\nWanted: a calm picture of a heron in shallow water\nCapture: `cp %s "$LOOP_OUT/%s"`\n%s\nGuard: `test ! -e broken`\nTime limit: 2h\n' \
    "$1" "$2" "$2" "$3" > plans/PLAN.md
}

setup() { ! on_windows || skip "the loop starts shell commands and headless sessions the Unix way"; }

# why: branch skills/judge-loop/scripts/judged_loop/rounds.py:run_round
@test "smoke judge-loop: number mode keeps the best candidate that passes the guard and ends when one reaches the target" {
  local t
  t="$(printf '\t')"
  temp_home
  project "$BATS_TEST_TMPDIR/number"
  plan number n.txt 'Metric: `cat n.txt`
Direction: lower
Target: 2'
  echo 10 > n.txt
  git add .
  git commit -qm start
  # the script's 13 calls in one python (test/fixtures/calls.py). A candidate is n.txt holding its score, then `cand`.
  # Round 1: the lowest candidate breaks the guard, so the round keeps nothing. Round 2: one reaches the target.
  python3 "$FIX/calls.py" "$JL" "$BATS_FILE_TMPDIR" << STEPS
early${t}baseline
check${t}check
baseline${t}baseline
>${t}n.txt${t}8
c1${t}cand${t}1${t}fault 1${t}change 1
>${t}n.txt${t}1
>${t}broken
c2${t}cand${t}2${t}fault 2${t}change 2
\$${t}rm -f broken; echo 9 > n.txt
c3${t}cand${t}3${t}fault 3${t}change 3
round1${t}round
\$${t}git show main:n.txt > "$BATS_FILE_TMPDIR/kept"
>${t}n.txt${t}7
c1${t}cand${t}1${t}fault 1${t}change 1
>${t}n.txt${t}2
c2${t}cand${t}2${t}fault 2${t}change 2
>${t}n.txt${t}12
c3${t}cand${t}3${t}fault 3${t}change 3
round2${t}round
status${t}status
page${t}page
STEPS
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
  assert_equal "$(< "$BATS_FILE_TMPDIR/kept")" 10
  saw round2
  assert_output --partial "kept candidate 2"
  assert_output --partial "score 2 (was 10); PASS: the target 2 is met"
  saw status
  assert_output --partial "passed; kept best"
  saw page
  assert_output --partial "page: plans/loop/page.html, 2 round(s)"
  # shellcheck disable=SC2034  # the assertions read it
  output="$(cut -f1,2,4,5 "$BATS_TEST_TMPDIR/number/plans/loop/results.tsv")"
  a_line "^1	2	1	discard$"
  a_line "^2	2	2	keep$"
}
