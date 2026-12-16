#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# The page a person reads (judge-loop.py page) on a recorded loop, and the texts that switch the loop on:
# the hidden skill, the worker's passage and the planner's rule.
load ../helpers/common
load ../helpers/judge-loop

setup() { jl_setup; }

@test "page on a recorded two-round loop shows both rounds, the confirmed faults, kept and discarded, and the cost" {
  jl_recorded
  run "$JL" page
  assert_success
  assert_equal "${#lines[@]}" 1
  assert_output --partial "plans/loop/page.html, 2 round(s)"
  run cat plans/loop/page.html
  assert_output --partial "Round 1: candidate 2 kept, score 3"
  assert_output --partial "Round 2: candidate 1 kept, score 0"
  # the kept result of each round beside the reference
  assert_output --partial "heron with a grey back"
  assert_output --partial "heron, grey back, still water"
  assert_output --partial "the reference heron, grey, one leg lifted"
  # the judges' confirmed faults of the kept result
  assert_output --partial "Confirmed faults (3)"
  assert_output --partial "wanted wanted thing 1; shown instead shown thing 1"
  # every candidate with its verdict, what it worked on and its cost
  assert_output --partial "<td class='keep'>kept</td><td>the back is brown</td><td>recoloured the back grey</td><td>\$1.00</td>"
  assert_output --partial "<td class='discard'>discarded</td><td>the bank is bare</td>"
  assert_output --partial "3 candidates, \$"
  assert_output --regexp 'judged 20[0-9-]+ [0-9:]+ E[SD]T'
  # at the pass: the second judging and the anchors' verdicts
  assert_output --partial "the pass stands"
  assert_output --partial "<td>wrong-offsubject</td><td>known wrong: every judge must fail it</td><td>FAIL FAIL FAIL</td>"
  assert_output --partial "<td>ref-heron</td>"
}

@test "page with no references shows the result alone" {
  jl_recorded
  grep -v "^References:" plans/PLAN.md > plans/PLAN.new
  mv plans/PLAN.new plans/PLAN.md
  run "$JL" page
  assert_success
  run cat plans/loop/page.html
  assert_output --partial "Round 2: candidate 1 kept, score 0"
  assert_output --partial "heron, grey back, still water"
  refute_output --partial "<h3>References</h3>"
  refute_output --partial "the reference heron"
}

@test "page builds pictures in as data: URIs, so the page alone still shows them" {
  jl_recorded
  local png="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="
  rm plans/loop/round-2/cand-1/out/art.txt
  printf '%s' "$png" | base64 -d > plans/loop/round-2/cand-1/out/art.png
  printf '%s' "$png" | base64 -d > ref.png
  sed -i.bak 's/^References: .*/References: ref.png/' plans/PLAN.md
  run "$JL" page
  assert_success
  run cat plans/loop/page.html
  assert_output --partial "<img src=\"data:image/png;base64,$png\" alt=\"art.png\">"
  assert_output --partial "<img src=\"data:image/png;base64,$png\" alt=\"reference 1\">"
  refute_output --regexp '<img src="[^d]'
}

@test "the skill is hidden from the model and says the order: check, baseline, rounds" {
  local f="$REPO/skills/judge-loop/SKILL.md" c
  run sed -n '1,/^---$/p;2,/^---$/p' "$f"
  assert_output --partial "name: judge-loop"
  assert_output --partial "disable-model-invocation: true"
  for c in check baseline cand round history status page "Mode:" "Wanted:" "Capture:" "Guard:" "Time limit:" \
           "References:" "Metric:" "Direction:" "Target:" "plans/loop/anchors/" "wrong-" "ref-"; do
    grep -qF -- "$c" "$f" || fail "SKILL.md does not name $c"
  done
  [ -x "$REPO/skills/judge-loop/scripts/judge-loop.py" ]
}

@test "the worker runs the script when the plan has the section, and only a pass or the time limit ends the loop" {
  local f="$REPO/agents/worker.md"
  grep -qF '## Judged loop' "$f"
  grep -qF '/.claude/skills/judge-loop/scripts/judge-loop.py' "$f"
  grep -qF 'skills/judge-loop/SKILL.md' "$f"
  grep -qiE 'only a pass or the time limit ends' "$f"
}

@test "the setup skill has the rule for the section, the time-limit question with a cost per round, and the lines' names" {
  local f="$REPO/skills/judge-loop-setup/SKILL.md" c
  for c in '## Judged loop' 'Mode:' 'Wanted:' 'Capture:' 'Guard:' 'Time limit:' 'References:' 'Metric:' \
           'Direction:' 'Target:' 'judge' 'number' 'cost per round' 'AskUserQuestion' \
           '/.claude/skills/judge-loop-pilot/SKILL.md' '/.claude/skills/judge-loop/SKILL.md'; do
    grep -qF -- "$c" "$f" || fail "judge-loop-setup/SKILL.md does not name $c"
  done
  grep -qiE 'verbatim|own words' "$f"
}

@test "the two planner skills are hidden from the model and say that only the planner reads them" {
  local s f
  for s in judge-loop-setup judge-loop-pilot; do
    f="$REPO/skills/$s/SKILL.md"
    run sed -n '1,/^---$/p;2,/^---$/p' "$f"
    assert_output --partial "name: $s"
    assert_output --partial "disable-model-invocation: true"
    grep -E '^description: ' "$f" | grep -qF 'Only the planner reads' || fail "$s: the description does not say who reads it"
    # a path read gets no ${CLAUDE_SKILL_DIR}, so the files name each other by full path
    run grep -nE '(^|[^/~])skills/judge-loop' "$f"
    assert_failure
  done
}

@test "the planner keeps one judged-loop bullet that names the setup skill by path, and none of the moved rules" {
  local f="$REPO/agents/planner.md" part c
  part="$(awk '/^- `## Judged loop`/{on=1} /^- `## Constraints`/{on=0} on' "$f")"
  assert_equal "$(grep -c . <<<"$part")" 1
  assert_equal "$(grep -c 'Judged loop' "$f")" 1
  for c in '/.claude/skills/judge-loop-setup/SKILL.md' 'after a compaction' 'looking at it or reading it' \
           'a fixed number' 'Neither holds: no section'; do
    grep -qF -- "$c" <<<"$part" || fail "the Judged loop bullet does not hold $c"
  done
  run grep -nE 'pilot|cost per round|Capture:|Time limit:|This is it|Rejected:|Accepted:|judge-loop-pilot' "$f"
  assert_failure
  assert_equal "$(grep -c '^## ' "$f")" 6
}

@test "the loop's installed files name none of the projects it was first run on" {
  run grep -rIliE 'terminal-pet|capybara|slowpoke|capy' "$REPO/skills/judge-loop"
  assert_output ""
  run grep -rIliE 'terminal-pet|capybara|slowpoke|capy' "$REPO/skills/judge-loop-setup" "$REPO/skills/judge-loop-pilot"
  assert_output ""
  run grep -iE 'capybara|slowpoke|capy_' "$REPO/agents/worker.md" "$REPO/agents/planner.md"
  assert_output ""
}
