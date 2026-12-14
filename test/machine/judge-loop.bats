#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# The slower cases (over 1.5 s alone) of test/machine/judge-loop-pass.bats: whole rounds in judge mode.
# A score of 0 in judge mode is a pass only after a second judging of the same files and of the anchors
# (skills/judge-loop/scripts/judge-loop.py), and every scored row carries the frozen prompts' hashes.
load ../helpers/common
load ../helpers/judge-loop

setup() { jl_setup; }

# pass_start <art text> <wrong anchor text>: a checked judge-mode project.
pass_start() {
  jl_judge_plan
  echo "$1" > art.txt
  jl_commit start
  jl_anchor wrong-damaged "$2"
  "$JL" check >/dev/null
}

@test "a 0 is not a pass when a judge passes a wrong anchor at the second judging, until check is clean again" {
  # the wrong anchor fails with all three judges at the check, then one judge passes it
  pass_start "MAJORS=0" "SEQ=anchor:1,1,1,0,1,1"
  run "$JL" baseline
  assert_success
  refute_output --partial "PASS"
  assert_output --partial "pass not confirmed: wrong-damaged passed by judge"
  run "$JL" round
  assert_failure
  assert_output --partial "run check first"
  run "$JL" check
  assert_success
  # the second judging runs again from round, with no candidate built
  run "$JL" round
  assert_success
  assert_output --partial "PASS"
}

@test "a candidate that reaches 0 in a round is judged once more before the round reports PASS" {
  pass_start "MAJORS=2" "MAJORS=1"
  "$JL" baseline
  jl_cand 1 art.txt "MAJORS=3"
  jl_cand 2 art.txt "MAJORS=0"
  jl_cand 3 art.txt "MAJORS=1"
  rm "$FAKE_CTL/msgs.jsonl"
  run "$JL" round
  assert_success
  assert_equal "${#lines[@]}" 1
  assert_output --partial "kept candidate 2"
  assert_output --partial "PASS"
  assert_equal "$(jl_field verdict | tr '\n' ' ')" "keep discard keep discard "
  assert_equal "$(jl_field score | tr '\n' ' ')" "6 9 0 3 "
  assert_equal "$(git rev-parse main)" "$(git rev-parse loop/r1-c2)"
  # candidate 2's files were judged twice (3 judges each time) and the anchor once more
  assert_equal "$(grep -c 'MAJORS=0' "$FAKE_CTL/msgs.jsonl")" 6
  grep -q "wrong-damaged" plans/loop/state.json
}

@test "every row carries the hashes of the prompts the clean check froze" {
  pass_start "MAJORS=2" "MAJORS=1"
  "$JL" baseline
  jl_cand 1 art.txt "MAJORS=3"
  jl_cand 2 art.txt "MAJORS=1"
  jl_cand 3 art.txt "MAJORS=3"
  "$JL" round
  local want
  want="$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()[:16])' plans/loop/judge_prompt.txt)"
  assert_equal "$(jl_field prompt | sort -u)" "$want"
  assert_equal "$(jl_field prompt | wc -l | tr -d ' ')" 4
  assert_equal "$(jl_field filter | sort -u | grep -cE '^[0-9a-f]{16}$')" 1
  grep -q "$want" plans/loop/checked.json
}
