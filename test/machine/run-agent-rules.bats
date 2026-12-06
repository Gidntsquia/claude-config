# Moved here from test/quick/run-agent-rules.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# Permission rules for run-agent, cleaning the state folder, groups on paper, and the job-store safety rules.
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; ra_clock; export RUN_AGENT_NO_RETRY=1; }
teardown() { ra_teardown; }

rules() { python3 "$RA_FIX/rules.py" "$REPO" "$1"; }

# old: rules: settings.json holds the six rules
@test "settings.json holds the six run-agent rules and none that starts with a wildcard" { assert_equal "$(rules six)" ok; }

# old: jobs: 12 schedulers at once -> 12 ids, each job file holds its own caller's pane and command, no tmp file left
# bats test_tags=escape:4
@test "twelve runs scheduled at the same instant each get their own id and job" {
  local R="$T/race" i id at; mkdir -p "$R"; : > "$R.err"
  at=$(( $(date +%s) + 600 ))
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    RUN_AGENT_HOME="$R" python3 "$RA_SRC/jobs.py" write --run-at "$at" --pane "%$i" -- claude --name "lane $i" > "$R.$i" 2>> "$R.err" 3>&- &
  done
  wait
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    id="$(cut -f1 "$R.$i")"
    assert_equal "$(python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); print(j["id"], j["pane"], j["argv"][-1])' "$R/jobs/$id.json")" "$id %$i lane $i"
  done
  assert_equal "$(ls "$R/jobs" | grep -c '\.json$')" 12
  assert_equal "$(ls "$R/jobs" | grep -vc '\.json$')" 0
  [ ! -s "$R.err" ]
}

# store_refused <run-agent arguments...>: with no RUN_AGENT_HOME (and a fake HOME) the action is refused, no file made
store_refused() {
  local H="$T/fh3"; mkdir -p "$H"
  HOME="$H" RUN_AGENT_HOME= run ra_nofds env -u RUN_AGENT_HOME "$S" "$@"
  assert_failure 2
  assert_equal "$(printf '%s\n' "$output" | tail -n 1)" "test mode: refusing the real job store"
  assert_equal "$(ls -A "$H")" ""
}
