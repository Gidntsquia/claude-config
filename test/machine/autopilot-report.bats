#!/usr/bin/env bats
# Moved here from test/quick/autopilot.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The unattended workflow's script (skills/autopilot/scripts/autopilot.sh) driven the way the orchestrator drives
# it, with a stand-in claude and a stand-in phone-shot (test/fixtures/autopilot/), and its five agent files.
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

@test "the report is numbered 780x1688 screens, bannered, verdict first, with every part the plan names" {
  settled
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  run ap report
  assert_success
  assert_output --partial "780x1688"
  n="$(grep -c . "$D/report/screens.txt")"
  assert_equal "$n" 7
  run grep -c "^## RUN [0-9a-f-]* - [1-7] of 7: " "$D/REPORT.md"
  assert_output 7
  run sed -n 1p "$D/REPORT.md"
  assert_output --partial "1 of 7: MERGED"
  run grep "^## RUN" "$D/REPORT.md"
  assert_equal "$(printf '%s\n' "$output" | sed 's/.* of 7: //; s/Why b[1-3] was kept/Why kept/' | tr '\n' '|')" \
    "MERGED|c1: pass|c2: pass|Why kept|Assumed|Not done|Rounds and time|"
  run grep -A2 ": Assumed" "$D/REPORT.md"
  assert_output --partial "none"
  # each screen: 5 to 8 lines under its banner (a title and 4 to 7 short lines)
  run awk '/^## RUN/ { if (c && (c < 4 || c > 7)) bad++; c = 0; next } /^- / { c++; if (length($0) > 60) bad++ } END { if (c < 4 || c > 7) bad++; print bad + 0 }' "$D/REPORT.md"
  assert_output 0
  for f in "$D"/report/0[1-7].html; do
    grep -q "RUN .* - [1-7] of 7" "$f" || fail "no banner in $f"
  done
  ap cleanup
  until_status 'next: done'
  assert_equal "$(git worktree list | grep -c .)" 1
  assert_equal "$(git branch | grep -c 'auto/')" 3
}

@test "the report gives the run's real length from start to merge: minutes under an hour, hours and minutes above" {
  settled
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  ap report
  # a run of a few seconds is 1 min, never 0.0 hours
  run cat "$D/REPORT.md"
  refute_output --partial "0.0"
  refute_output --partial "hours"
  assert_output --partial "3 builders, 1 round, 1 min."
  assert_output --partial "- Run time: 1 min"
  span() {
    python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s["started"] = s["finished"] - float(sys.argv[2]); json.dump(s, open(p, "w"))' "$D/state.json" "$1"
    ap report
    cat "$D/REPORT.md"
  }
  run span 840
  assert_output --partial "3 builders, 1 round, 14 min."
  assert_output --partial "- Run time: 14 min"
  run span 3590
  assert_output --partial "- Run time: 1 h 0 min"
  run span 7500
  assert_output --partial "3 builders, 1 round, 2 h 5 min."
  assert_output --partial "- Run time: 2 h 5 min"
  refute_output --partial "hours"
}

@test "a run that did not merge says NOT MERGED first and lists what is not done" {
  touch "$T/ctl/b1.bad"
  settled --builders 1
  built
  ap assume "stopped here for the test" --not-done
  run ap report
  assert_success
  run sed -n 1p "$D/REPORT.md"
  assert_output --partial "NOT MERGED"
  run grep -A4 ": Not done" "$D/REPORT.md"
  assert_output --partial "c1"
}

@test "a refused action and an assumption reach ASSUMED.md and the report" {
  echo '[{"tool_name": "Bash", "tool_input": {"command": "rm -rf build-cache"}}]' > "$T/ctl/b1.denials"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  run ap assume "took the first reading of the directive"
  assert_success
  run cat "$D/ASSUMED.md"
  assert_output --partial "rm -rf build-cache"
  assert_output --partial "took the first reading"
}
