#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# A phase starts with one session that writes each builder its own direction: the step before `launch`, the files,
# the check that no two are equal, what a builder's prompt carries, and the run that stops when the directions are
# twice the same. Stand-in claude, phone-shot and run-agent (test/fixtures/autopilot/).
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; export AP_DIRECTIONS=off; }
teardown() { ap_teardown; }

@test "directions: every phase starts with next: directions, one file per builder with its own Name, and each prompt carries its own" {
  PHASES=2 settled
  run ap worktrees
  assert_output --partial "next: directions"
  run ap status
  assert_output --partial "directions: none yet"
  assert_output --partial "next: directions"
  refute_output --partial "launch"
  # no builder starts before the directions are written
  run ap launch all
  assert_failure
  assert_output --partial "no directions yet"
  run ap directions
  assert_success
  assert_equal "$(grep -c . <<<"$output")" 1
  assert_output --partial "each of the 3 builders of phase 1"
  until_status 'next: launch 1; launch 2; launch 3'
  assert_equal "$(ls "$D/directions/p1" | tr '\n' ' ')" "b1.md b2.md b3.md "
  assert_equal "$(awk 'FNR == 1' "$D"/directions/p1/b?.md | sort -u | grep -c '^Name: ')" 3
  assert_equal "$(awk 'FNR == 2' "$D"/directions/p1/b?.md | sort -u | grep -c '^Direction: ')" 3
  # the session read the directive, the phase's criteria and a clean checkout of the version the phase starts from
  run cat "$T/ctl/prompt.d"
  assert_output --partial "alpha-part"
  refute_output --partial "beta-part"
  assert_output --partial "answer.txt holds 42"
  refute_output --partial "who.txt names the builder"
  run grep '^d direction-setter ' "$T/ctl/calls"
  assert_output --partial "/dir"
  ap launch all
  until_status "$NEXT_CHECK"
  local k
  for k in 1 2 3; do
    run cat "$T/ctl/prompt.b$k"
    assert_output --partial "## Your direction"
    assert_output --partial "$(sed -n 2p "$D/directions/p1/b$k.md")"
    refute_output --partial "$(sed -n 2p "$D/directions/p1/b$((k % 3 + 1)).md")"
    refute_output --partial "Your approach"
  done
  ap check all
  until_status 'next: judge'
  ap judge
  until_status 'next: phase'
  # the judge was given each clean version's direction
  grep -q "^Direction: Build phase 1 the Tabled way" "$D/judge/r1/b2.direction.md"
  grep -q 'b<k>.direction.md' "$T/ctl/prompt.j"
  run ap phase
  assert_output --partial "next: directions"
  run ap status
  assert_output --partial "phase 2 of 2 round 1"
  assert_output --partial "next: directions"
  refute_output --partial "launch"
  ap directions
  until_status 'next: launch 1; launch 2; launch 3'
  grep -q "^Direction: Build phase 2 the Plain way" "$D/directions/p2/b1.md"
  run cat "$T/ctl/prompt.d"
  assert_output --partial "beta-part"
  assert_output --partial "the version kept in phase 1"
  ap launch all
  until_status "$NEXT_CHECK"
  run cat "$T/ctl/prompt.b3"
  assert_output --partial "Direction: Build phase 2 the Tested way"
  # the direction sessions are in the run's cost: 2 of them, 6 builders, 3 checkers and the judge so far
  run python3 -c 'import json, sys; j = json.load(open(sys.argv[1]))["jobs"]; print(sorted(k for k in j if k[0] == "d"))' "$D/state.json"
  assert_output "['d.r1.a1', 'd.r2.a1']"
  run cat "$T/ctl/flags.d"
  assert_line "--max-budget-usd"
}

@test "directions: two equal directions start the session once more, which is told what was wrong" {
  touch "$T/ctl/d.equal1"
  settled --builders 2
  ap worktrees
  ap directions
  until_status 'next: launch 1; launch 2'
  # the second start was told what was wrong with the first
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 2
  run cat "$T/ctl/prompt.d"
  assert_output --partial "were not accepted"
  assert_output --partial 'same `Name:` line'
  assert_equal "$(awk 'FNR == 1' "$D"/directions/p1/b?.md | sort -u | grep -c .)" 2
}

@test "directions: a second set of equal directions ends the run stopped: directions, unmerged, and the report says so" {
  touch "$T/ctl/d.equal"
  settled --builders 2
  ap worktrees
  ap directions
  until_status 'stopped: directions, phase 1.*nothing is merged.*next: report'
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 2
  run ap launch all
  assert_failure
  assert_output --partial "stopped"
  run ap directions
  assert_failure
  run ap report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial "**Answer:** The run stopped in phase 1 because the directions written for its builders were twice not different, and it kept no version."
  plain_report "$D/REPORT.md"
  until_status 'next: cleanup'
  run ap merge
  assert_failure
}

@test "directions: two directions that differ only in their names start the session once more, which is told so" {
  touch "$T/ctl/d.nameonly1"
  settled --builders 2
  ap worktrees
  ap directions
  until_status 'next: launch 1; launch 2'
  assert_equal "$(grep -c '^d direction-setter ' "$T/ctl/calls")" 2
  run cat "$T/ctl/prompt.d"
  assert_output --partial "were not accepted"
  assert_output --partial "differ only in their names"
  # the accepted set says different things once the names are taken out
  [ "$(sed -n 2p "$D/directions/p1/b1.md" | sed 's/Plain//')" != "$(sed -n 2p "$D/directions/p1/b2.md" | sed 's/Tabled//')" ]
}

@test "directions: two directions that share most of their words, names aside, are not accepted" {
  settled --builders 2
  ap worktrees
  cat > "$T/setter" <<'SH'
#!/usr/bin/env bash
d="$AUTOPILOT_RUN_DIR/directions/p1"; mkdir -p "$d"
printf 'Name: Red\nDirection: Keep the scores in a JSON file and draw the chart as SVG.\n\nStart with the loader, then the chart, and keep the page itself to one table of totals with a heading.\n' > "$d/b1.md"
printf 'Name: Blue\nDirection: Keep the scores in a JSON file and draw the chart as canvas.\n\nStart with the loader, then the chart, and keep the page itself to one table of totals with a heading.\n' > "$d/b2.md"
printf '%s\n' '{"type": "result", "subtype": "success", "is_error": false, "result": "ok", "total_cost_usd": 0.25, "duration_ms": 1500, "num_turns": 3, "usage": {"input_tokens": 100}}'
SH
  chmod +x "$T/setter"
  AUTOPILOT_CLAUDE="$T/setter" ap directions
  until_status 'stopped: directions, phase 1'
  run cat "$D/jobs/d.r1.failed"
  assert_output --regexp "b1.md and b2.md share [0-9]+% of their words"
}

@test "directions: a missing file or a file without Name: and Direction: lines is not accepted" {
  settled --builders 2
  ap worktrees
  cat > "$T/setter" <<'SH'
#!/usr/bin/env bash
d="$AUTOPILOT_RUN_DIR/directions/p1"; mkdir -p "$d"
printf 'Name: One\nDirection: The first way.\n' > "$d/b1.md"
printf 'The second way, with no labels.\n' > "$d/b2.md"
printf '%s\n' '{"type": "result", "subtype": "success", "is_error": false, "result": "ok", "total_cost_usd": 0.25, "duration_ms": 1500, "num_turns": 3, "usage": {"input_tokens": 100}}'
SH
  chmod +x "$T/setter"
  AUTOPILOT_CLAUDE="$T/setter" ap directions
  until_status 'stopped: directions, phase 1'
  run cat "$D/jobs/d.r1.failed"
  assert_output --partial "b2.md is missing, or its first two lines are not"
}

@test "directions: after a restart inside a phase every prompt carries the seed version's direction and the problems to fix" {
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note"
  settled --builders 2
  ap worktrees
  ap directions
  until_status 'next: launch 1; launch 2'
  ap launch all
  until_status 'next: check 1; check 2'
  ap check all
  until_status 'next: round'
  run ap round
  assert_output --partial "starts at b2's commit"
  # no new directions inside a phase
  run ap status
  refute_output --partial "directions"
  ap launch all
  until_status 'next: check 1; check 2'
  local k
  for k in 1 2; do
    run cat "$T/ctl/prompt.b$k"
    assert_output --partial "## Your direction"
    assert_output --partial "Direction: Build phase 1 the Tabled way"
    refute_output --partial "the Plain way"
    assert_output --partial "Paper not tried"
  done
}

@test "directions: a run started with approaches, before directions, still launches with its approach lines" {
  settled --builders 1
  mkdir -p "$D/approaches"
  echo "Approach of the old kind" > "$D/approaches/b1.md"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("directions"); json.dump(s, open(p, "w"))' "$D/state.json"
  run ap worktrees
  assert_output --partial "next: launch all"
  ap launch all
  until_status 'next: check 1'
  run cat "$T/ctl/prompt.b1"
  assert_output --partial "## Your approach"
  assert_output --partial "Approach of the old kind"
  test ! -e "$D/directions"
}

@test "directions: a run started with approaches still reports, without a Directions tried screen and with builders named by number" {
  settled --builders 2
  mkdir -p "$D/approaches"
  echo "Approach of the old kind" > "$D/approaches/b1.md"
  echo "Another of the old kind" > "$D/approaches/b2.md"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("directions"); json.dump(s, open(p, "w"))' "$D/state.json"
  finished
  test ! -e "$D/directions"
  run ap report
  assert_success
  assert_output --partial "next: cleanup"
  run cat "$D/REPORT.md"
  refute_output --partial "Directions tried"
  assert_output --partial "**Answer:** All 2 checks passed."
  assert_output --partial "the first builder"
  plain_report "$D/REPORT.md"
}
