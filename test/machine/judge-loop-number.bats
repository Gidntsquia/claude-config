#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# The judge-loop script (skills/judge-loop/scripts/judge-loop.py) in number mode, where a command prints the
# score and no judge runs: the refusals, one line per subcommand, the results table, and what git holds after a
# round. Two loops are run once for the file (setup_file); each test reads what their steps printed.
load ../helpers/common
load ../helpers/judge-loop

# cands <prefix> <a> <b> <c>: a round's three candidates, n.txt holding those numbers; each step is kept as
# <prefix>-<k>.
cands() {
  local prefix="$1" k
  shift
  for k in 1 2 3; do
    echo "$1" > n.txt
    jl_step "$prefix-$k" "$JL" cand "$k" "the number is high" "set it to $1"
    shift
  done
}

setup_file() {
  jl_file_setup
  # "proj": lower is better, the target is 2, the first attempt prints 10
  jl_number_plan lower 2
  echo 10 > n.txt
  jl_commit start
  jl_step early-baseline "$JL" baseline
  jl_step check "$JL" check
  jl_step baseline "$JL" baseline
  # round 1: one candidate is not a round; then three that all score higher
  echo 12 > n.txt
  jl_step r1-1 "$JL" cand 1 "the number is high" "set it to 12"
  jl_step short-round "$JL" round
  echo 11 > n.txt
  jl_step r1-2 "$JL" cand 2 "the number is high" "set it to 11"
  echo 13 > n.txt
  jl_step r1-3 "$JL" cand 3 "the number is high" "set it to 13"
  jl_step round1 "$JL" round
  # round 2: the lowest candidate breaks the guard
  echo 12 > n.txt
  jl_step r2-1 "$JL" cand 1 "the number is high" "set it to 12"
  echo 6 > n.txt
  echo x > broken
  jl_step r2-2 "$JL" cand 2 "the number is high" "set it to 6 and broke the guard"
  echo 11 > n.txt
  jl_step r2-3 "$JL" cand 3 "the number is high" "set it to 11"
  jl_step round2 "$JL" round
  # round 3: the third candidate is the lowest and passes the guard
  cands r3 9 8 7
  jl_step round3 "$JL" round
  git status --porcelain > "$JL_OUT/tree-after-round3"
  jl_step history "$JL" history
  jl_step status "$JL" status
  jl_step page "$JL" page
  cp plans/loop/results.tsv "$JL_OUT/rows-before-limit"
  # the loop began 3 hours ago and its limit is 2 hours
  python3 - <<'PY'
import json
p = "plans/loop/state.json"
st = json.load(open(p))
st["start"] -= 3 * 3600
json.dump(st, open(p, "w"))
PY
  echo 1 > n.txt
  jl_step late-cand "$JL" cand 1 "the number is high" "set it to 1"
  jl_step late-round "$JL" round
  git checkout -q -- n.txt

  # "high": higher is better, the target is 9, the first attempt prints 5
  jl_project high
  jl_number_plan higher 9
  echo 5 > n.txt
  jl_commit start
  "$JL" check >/dev/null
  jl_step high-baseline "$JL" baseline
  cands high 4 9.5 7
  jl_step high-round "$JL" round
}

setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "the loop starts shell commands and headless sessions the Unix way" ;;
  esac
  cd "$T/proj" || return 1
}

@test "every subcommand refuses with exit 2 in a project whose plan has no Judged loop section" {
  local c
  jl_project "plain$BATS_TEST_NUMBER"
  printf '# Spec: plain\n## Requirements\n1. A thing.\n' > plans/PLAN.md
  for c in check baseline "cand 1 f c" round history status page; do
    echo "case: $c"
    # shellcheck disable=SC2086
    run "$JL" $c
    assert_failure 2
    assert_output 'refused: plans/PLAN.md has no "## Judged loop" section'
  done
  [ ! -e plans/loop ]
  rm plans/PLAN.md
  run "$JL" status
  assert_failure 2
  assert_output 'refused: plans/PLAN.md has no "## Judged loop" section'
}

@test "a section without one of its lines is refused by that line's name" {
  jl_project "plain$BATS_TEST_NUMBER"
  jl_number_plan lower 2
  grep -v '^Time limit:' plans/PLAN.md > plans/PLAN.new
  mv plans/PLAN.new plans/PLAN.md
  run "$JL" check
  assert_failure 2
  assert_output 'refused: the "## Judged loop" section has no "Time limit:" line'
}

@test "number mode: each subcommand prints one line" {
  local s
  for s in check baseline r3-1 r3-2 r3-3 round3 history status page; do
    echo "case: $s"
    jl_saw "$s"
    assert_success
    assert_equal "${#lines[@]}" 1
  done
  jl_saw r3-2
  assert_output --partial "round 3 candidate 2: "
  jl_saw status
  assert_output --partial "round 4"
  assert_output --partial "score 7"
  assert_file_exist plans/loop/history.md
  assert_file_exist plans/loop/page.html
}

@test "results.tsv gains a row per candidate with commit, score, verdict, cost and ET time" {
  assert_equal "$(jl_field cand | tr '\n' ' ')" "kept 1 2 3 1 2 3 1 2 3 "
  assert_equal "$(jl_field score | tr '\n' ' ')" "10 12 11 13 12 6 11 9 8 7 "
  assert_equal "$(jl_field verdict | tr '\n' ' ')" "keep discard discard discard discard discard discard discard discard keep "
  assert_equal "$(jl_field commit | grep -cE '^[0-9a-f]{7,}$')" 10
  assert_equal "$(jl_field cost | grep -cE '^[0-9]+\.[0-9]{2}$')" 10
  assert_equal "$(jl_field time | grep -cE '^20[0-9-]+ [0-9:]+ E[SD]T$')" 10
}

@test "a higher-is-better metric is negated and passes at its target, and number mode starts no claude" {
  cd "$T/high"
  assert_equal "$(jl_field score | tr '\n' ' ')" "-5 -4 -9.5 -7 "
  assert_equal "$(jl_field verdict | tr '\n' ' ')" "keep discard keep discard "
  jl_saw high-round
  assert_success
  assert_output --partial "kept candidate 2"
  assert_output --partial "PASS"
  # both loops of this file ran without one session
  assert_equal "$(jl_starts)" 0
}

@test "a lower score with a passing guard moves the kept commit to that candidate" {
  jl_saw round3
  assert_success
  assert_output --partial "kept candidate 3"
  assert_equal "$(jl_head round3)" "$(git rev-parse loop/r3-c3)"
  assert_equal "$(git rev-parse --abbrev-ref HEAD)" main
  assert_equal "$(cat "$JL_OUT/tree-after-round3")" ""
  assert_equal "$(git show main:n.txt)" 7
}

@test "a lower score with a failing guard leaves git at the kept best" {
  jl_saw round2
  assert_success
  assert_output --partial "guard failed"
  assert_equal "$(jl_head round2)" "$(jl_head baseline)"
  assert_equal "$(git show loop/r2-c2:n.txt)" 6
}

@test "three candidates that all score higher are discarded and git stays at the kept best" {
  jl_saw round1
  assert_success
  assert_output --partial "no candidate beat the kept best"
  assert_equal "$(jl_head round1)" "$(jl_head baseline)"
}

@test "with the time limit elapsed round prints the stopped line and scores nothing" {
  local sha
  sha="$(git rev-parse --short main)"
  jl_saw late-round
  assert_success
  assert_output "stopped: time limit, kept best $sha score 7"
  jl_saw late-cand
  assert_output "stopped: time limit, kept best $sha score 7"
  assert_equal "$(cat plans/loop/results.tsv)" "$(cat "$JL_OUT/rows-before-limit")"
  run git rev-parse -q --verify loop/r4-c1
  assert_failure
}

@test "round wants three candidates, and baseline wants a check first" {
  jl_saw early-baseline
  assert_failure
  assert_output --partial "run check first"
  jl_saw short-round
  assert_failure
  assert_output --partial "has 1 of 3 candidates"
}
