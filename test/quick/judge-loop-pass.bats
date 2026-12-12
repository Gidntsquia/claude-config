#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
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

@test "a 0 that scores 0 again while every judge still fails the wrong anchor is reported as PASS" {
  pass_start "MAJORS=0" "MAJORS=1"
  run "$JL" baseline
  assert_success
  assert_equal "${#lines[@]}" 1
  assert_output --partial "PASS"
  run "$JL" status
  assert_output --partial "passed"
  # nothing is left to run: round and cand say so and start no judge
  local before
  before="$(jl_starts)"
  run "$JL" round
  assert_success
  assert_output --partial "passed: kept best"
  assert_equal "$(jl_starts)" "$before"
}

@test "a 0 whose second judging finds a major is not a pass, and that score becomes the kept best's" {
  # the judges' replies in order: 0 0 0 for the first judging, then 1 0 0
  pass_start "SEQ=art:0,0,0,1,0,0" "MAJORS=1"
  run "$JL" baseline
  assert_success
  assert_equal "${#lines[@]}" 1
  refute_output --partial "PASS"
  assert_output --partial "pass not confirmed"
  run "$JL" status
  assert_output --partial "score 1"
  assert_output --partial "running"
  run cat plans/loop/faults.md
  assert_output --partial "wanted thing 1"
}
