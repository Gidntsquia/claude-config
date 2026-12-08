#!/usr/bin/env bats
# core
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The unattended workflow's script (skills/autopilot/scripts/autopilot.sh) driven the way the orchestrator drives
# it, with a stand-in claude and a stand-in phone-shot (test/fixtures/autopilot/), and its five agent files.
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

@test "init refuses a project with uncommitted changes" {
  echo more >> README
  run ap init
  assert_failure
  assert_output --partial "refused:"
  assert_output --partial "uncommitted"
  assert_equal "$(ls plans 2>/dev/null)" ""
}

@test "the run agents cannot ask, the director can, and no agent takes a planner, worker or evaluator name" {
  local a
  for a in $RUN_AGENTS; do
    run grep -c "AskUserQuestion" "$REPO/agents/$a.md"
    assert_output 0
    run grep -c "^permissionMode: auto$" "$REPO/agents/$a.md"
    assert_output 1
  done
  run grep "^tools:" "$REPO/agents/director.md"
  assert_output --partial "AskUserQuestion"
  for a in director $RUN_AGENTS; do
    run sed -n 2p "$REPO/agents/$a.md"
    assert_output "name: $a"
    test "$(wc -l < "$REPO/agents/$a.md")" -le 120
  done
  run grep "^tools:" "$REPO/agents/orchestrator.md"
  assert_output --partial "mcp__run-agent__"
  run grep -c "after window" "$REPO/agents/orchestrator.md"
  assert_output 1
}

@test "the five agent files say what they do in one clause, and their numbered steps are one sentence each" {
  run python3 - "$REPO/agents" <<'PY'
import re, sys
bad = []
for a in "director orchestrator builder checker judge".split():
    text = open(f"{sys.argv[1]}/{a}.md", encoding="utf-8").read()
    d = re.search(r"(?m)^description: (.*)$", text).group(1).strip()
    # one clause: one sentence of 20 words at most, with no second verb phrase joined by ; : or ", then"
    if len(d.split()) > 20 or re.search(r"[.;:!?] |, then ", d):
        bad.append(f"{a}: description is not one clause: {d}")
    body = text.split("\n---\n", 1)[1]
    for m in re.finditer(r"(?m)^\d+\. .*(?:\n {3,4}\S.*)*", body):
        step = " ".join(m.group(0).split())
        if re.search(r"[.!?] +[A-Z`]", step.split(". ", 1)[1]):
            bad.append(f"{a}: a step of more than one sentence: {step[:70]}")
print("\n".join(bad) or "ok")
PY
  assert_output ok
}

@test "the checker runs on another model than the builder and judge, and the finding format is in its file alone" {
  run grep '^model:' "$REPO/agents/checker.md"
  assert_output "model: fable"
  run grep '^effort:' "$REPO/agents/checker.md"
  assert_output "effort: medium"
  run grep -h '^model:' "$REPO/agents/builder.md" "$REPO/agents/judge.md"
  assert_output "model: opus
model: opus"
  # rule 8, one place per rule: what a finding line looks like is said once, where it is written
  run grep -c 'finding: <title> | <detail>' "$REPO/agents/checker.md"
  assert_output 1
  run grep -l 'finding: <\|note: <\|fixed: <\|left: <\|open: <' "$REPO/agents/director.md" "$REPO/agents/orchestrator.md" "$REPO/agents/builder.md" "$REPO/agents/judge.md" "$REPO/agents/evaluator.md"
  assert_failure
  # rule 17: the checker and the judge review against the directive and leave taste alone
  local a
  for a in checker judge; do
    run grep -c "directive" "$REPO/agents/$a.md"
    refute_output 0
    run grep -c "naming" "$REPO/agents/$a.md"
    refute_output 0
  done
}

# bats test_tags=feature:autopilot
@test "a run copied from a folder is asked only its phases, approaches, caps and start" {
  # the proof run's director added a question on where to build and one on where to publish
  run grep -c 'asks only the phases, the approaches, the caps and the start' "$REPO/agents/director.md"
  assert_output 1
  run grep -c 'doubt about a copied line' "$REPO/agents/director.md"
  assert_output 1
}
