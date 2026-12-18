#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# linux only: its tests drive autopilot.py with stand-ins, and no line of it differs by system (autopilot-directions.bats and autopilot.bats still run on a Mac)
# bats file_tags=feature:autopilot
# The checkers and the rounds of a phase: notes are findings, findings go back to the builders and are marked by the
# next checker, the checker's own tests run on later builds, protected check files, the best build that seeds a
# round, and the judge. Stand-in claude (test/fixtures/autopilot/).
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

state_of() { python3 -c 'import json, sys
f = json.load(open(sys.argv[1]))
print(" ".join("%s=%s" % (x["title"], x.get("state", "new")) for x in f["carried"] + f["new"]))' "$D/findings/$1.json"; }

@test "findings send-back: a note keeps a build from being kept, goes to every builder, and the next checker marks it fixed" {
  touch "$T/ctl/k1.note" "$T/ctl/k2.note"
  settled --builders 2
  built
  run ap status
  assert_output --partial "checks: b1 open 1, b2 open 1"
  assert_output --partial "next: round"
  run ap judge
  assert_failure
  run ap round
  assert_success
  assert_output --partial "round 2"
  assert_output --partial "every branch starts at b1's commit"
  again
  local k
  for k in 1 2; do
    run cat "$T/ctl/prompt.b$k"
    assert_output --partial "1. Paper not tried | the answer was not tried on paper"
    run cat "$T/ctl/prompt.k$k"
    assert_output --partial "carried: Paper not tried | the answer was not tried on paper"
  done
  run ap status
  assert_output --partial "checks: b1 pass, b2 pass"
  assert_output --partial "next: judge"
  assert_equal "$(state_of b1.r2)" "Paper not tried=fixed"
  ap judge
  until_status 'next: phase'
  ap phase
  ap gallery
  until_status 'next: report'
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial "- On the versions kept, the checkers found 1 problem: 1 fixed, 0 left with the builder's reason, 0 still open."
  assert_output --partial "- Phase 1 took 2 rounds, and the Tabled builder's version came out best."
  assert_output --partial "- In phase 1 the other versions were set aside: the Plain builder's (2 of 2 checks)."
  assert_output --partial "- Round 2 of phase 1 went on from the Plain builder's version."
  assert_output --partial "**Answer:** No problems are open."
}

@test "findings send-back: an answered finding is left with its reason, and one the checker calls open keeps the build out" {
  touch "$T/ctl/k1.note"
  settled --builders 1
  built
  ap round
  touch "$T/ctl/b1.answer" "$T/ctl/k1.open"
  again
  run cat "$T/ctl/prompt.k1"
  assert_output --partial "answer: Paper not tried | out of scope for this app"
  run ap status
  assert_output --partial "checks: b1 open 1"
  assert_output --partial "next: round"
  assert_equal "$(state_of b1.r2)" "Paper not tried=open"
  ap round
  touch "$T/ctl/k1.left"
  again
  assert_equal "$(state_of b1.r3)" "Paper not tried=left"
  until_status 'next: judge'
  ap judge
  ap phase
  ap gallery
  until_status 'next: report'
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial "- On the versions kept, the checkers found 1 problem: 0 fixed, 1 left with the builder's reason, 0 still open."
  assert_output --partial '- The builder left "Paper not tried" as it is and gave its reason.'
  assert_output --partial "**Answer:** No problems are open."
  refute_output --partial "builder's reason holds"
  # the formats are stated once, in the checker's and the builder's own files
  run grep -c 'answer: <title> | <reason>' "$REPO/agents/builder.md"
  assert_output 1
  run grep -c 'left: <title> | <reason>' "$REPO/agents/checker.md"
  assert_output 1
}

@test "checker tests: they are in no builder prompt, run on every later build, and a failure is a finding naming the behaviour" {
  printf '# The who file names the judge\ngrep -q judge who.txt\n' > "$T/ctl/k1.test"
  touch "$T/ctl/k2.test" "$T/ctl/k1.note" "$T/ctl/k2.note"
  settled --builders 2
  built
  test -f "$D/checker-tests/p1/k1-extra.sh"
  test -f "$D/checker-tests/p1/k2-answer.sh"
  # round 1's builds were checked before the tests existed
  assert_file_not_exist "$D/results/b1.r1.tests.json"
  ap round
  again
  run python3 -c 'import json, sys; print(sorted((t["test"], t["pass"]) for t in json.load(open(sys.argv[1]))))' "$D/results/b2.r2.tests.json"
  assert_output "[('p1/k1-extra.sh', False), ('p1/k2-answer.sh', True)]"
  assert_equal "$(state_of b1.r2)" "Paper not tried=fixed The who file names the judge=new"
  run ap status
  assert_output --partial "checks: b1 open 1, b2 open 1"
  run cat "$D/checks/b1.r2.md"
  assert_output --partial "The who file names the judge"
  ap round
  run cat "$D/findings/b1.r2.md"
  assert_output --partial "1. The who file names the judge | "
  ap launch all
  until_status "$NEXT_CHECK"
  run grep -l "checker-tests\|k1-extra" "$T/ctl/prompt.b1" "$T/ctl/prompt.b2" "$D/findings/b1.r2.md" "$REPO/agents/builder.md"
  assert_failure
  run grep -c 'checker-tests/p<phase>/' "$REPO/agents/checker.md"
  refute_output 0
}

@test "protected check files are copied over the clean checkout before the checks, and an empty folder copies nothing" {
  settled --builders 1
  mkdir -p "$D/protected"
  built
  run cat "$D/logs/k1.r1.a1.log"
  refute_output --partial "protected file"
  run ap status
  assert_output --partial "checks: b1 pass"
  ap round 2>/dev/null || true
  # the director's file wins over what the build holds under the same path
  echo nobody > "$D/protected/who.txt"
  rm "$D/jobs/k1.r1.done" "$D/jobs/k1.r1.pid"
  ap check all
  until_status 'checks: b1 fail'
  run cat "$D/logs/k1.r1.a2.log"
  assert_output --partial "1 protected file"
  run cat "$D/checks/b1.r1.md"
  assert_output --partial "c2: FAIL"
}

@test "reseed choice: the round's best build has the most checks passed, then the fewest open findings, then the lowest number" {
  # all pass their checks; b1 has 2 open findings, b2 and b3 one each: b2 seeds round 2
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note" "$T/ctl/k3.note"
  settled
  built
  best="$(cut -d' ' -f1 "$D/jobs/b2.r1.done")"
  run ap round
  assert_success
  assert_output --partial "every branch starts at b2's commit ${best:0:10}"
  assert_output --partial "fewest open findings"
  local k
  for k in 1 2 3; do
    assert_equal "$(git rev-parse "auto/$(basename "$D")/b$k")" "$best"
  done
  # the builds set aside: their findings are named for the builders to avoid
  run cat "$D/findings/b3.r1.md"
  assert_output --partial "1. Paper not tried | the answer was not tried on paper"
  assert_output --partial "b1: Check edited to pass"
}

@test "judge: two clean builds go to a judge session, one clean build is kept without one, and a clean round ends the phase" {
  touch "$T/ctl/k3.note"
  settled
  built
  run ap status
  assert_output --partial "checks: b1 pass, b2 pass, b3 open 1"
  assert_output --partial "next: judge"
  run ap round
  assert_failure
  assert_output --partial "refused"
  echo b1 > "$T/ctl/keep"
  ap judge
  until_status 'kept: b1.*next: phase'
  assert_equal "$(grep -c ' judge ' "$T/ctl/calls")" 1
  # without the run's id: its four random hex digits can hold "b3" (run 1217-b3de, CI run 50113017459)
  run sed "s/$(basename "$D")//g" "$T/ctl/prompt.j"
  assert_output --partial "2 builds"
  assert_output --partial "b1, b2"
  refute_output --partial "b3"
  # the judge may keep only a clean build
  rm "$D/jobs/j.r1.done" "$D/jobs/j.r1.pid"
  echo b3 > "$T/ctl/keep"
  ap judge
  until_status 'judge: exited'
  run cat "$D/logs/j.r1.a2.log"
  assert_output --partial "named no build"
}
