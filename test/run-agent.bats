#!/usr/bin/env bats
# skills/run-agent: the calls that need no tmux: --next and the MCP server, --step and --parse, the job store.
# The ones in a real pane (scheduling, the runner, --handoff) are in test/tmux.bats.
load helpers/common
load helpers/run-agent

setup() { ra_setup "$BATS_TEST_NUMBER"; }
setup_file() { ra_file_tree; }
teardown_file() { ra_file_tree_end; }

# tool <python expression using the MCP server module as s>: its value, printed (stand-in `mcp` package)
tool() {
  PYTHONPATH="$FIX/mcp-stub" python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("run_agent_server", sys.argv[1])
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
print(eval(sys.argv[2]))' "$REPO/skills/run-agent/mcp/server.py" "$1"
}

# why: branch skills/run-agent/mcp/server.py:next
@test "smoke run-agent: --next prints two lines, the MCP tool returns the same ones, and nothing is scheduled" {
  run tool '" ".join(sorted(s.mcp.tools)) + "\n" + s.next("evaluator", ".")'
  assert_success
  assert_output "cancel handoff jobs next run
$(ra --next evaluator .)"
  a_line '^/run-agent evaluator "\."$'
  assert_equal "$(ra --jobs)" "no scheduled runs"
}

# why: branch skills/run-agent/scripts/confirm.py:step
@test "a run for a folder that does not exist asks before creating it" {
  # a frozen clock, 2026-10-22 18:00 ET, and a usage API whose window resets at 8:20 PM ET
  export RUN_AGENT_NOW=1792706400
  printf '{"five_hour":{"utilization":29.0,"resets_at":"2026-10-23T00:20:00.251269+00:00"}}' > "$RUN_AGENT_USAGE_FILE"
  # four calls that only answer, side by side
  step folder ra --step "worker $T/new-folder" &
  # why: bug 78cfd5a, c304c97, 5a56f7a, 2260ecd: lines the parser misread, and a clock outside US Eastern
  TZ=UTC step twelve ra --parse "worker at 12" &
  TZ=UTC step week ra --step "worker this week" &
  TZ=UTC step no_time ra --parse "worker --at" &
  wait
  saw folder
  assert_success
  assert_output --partial 'header "Run?"'
  assert_output --partial 'will be created'
  assert_file_not_exist "$T/new-folder"
  saw twelve
  assert_output --partial '"at_shown": "12:00 AM ET (at 12, in 6h 0m)"'
  saw week
  assert_success
  assert_output --partial 'week'
  saw no_time
  assert_output --partial '"--at"'
}

# why: bug 4 (escape:4) two jobs scheduled in the same second got one id
@test "twelve runs scheduled at the same instant each get their own id and job" {
  local R="$T/race" i at id want=""
  mkdir "$R"
  : > "$R.err"
  at=$(($(exec date +%s) + 600))
  # twelve processes, all started and loaded before the first one writes: closer together than twelve starts of python
  RUN_AGENT_HOME="$R" python3 -c '
import os, sys
sys.path.insert(0, sys.argv[1])
import jobs
gate, go = os.pipe()
for i in range(1, 13):
    if os.fork() == 0:
        os.close(go)
        os.read(gate, 1)  # until the parent closes its end
        sys.stdout = open(f"{sys.argv[2]}.{i}", "w", encoding="utf-8")
        sys.exit(jobs.main(["write", "--run-at", sys.argv[3], "--pane", f"%{i}", "--", "claude", "--name", f"lane {i}"]))
os.close(go)
for i in range(12):
    os.wait()' "$RA_SRC" "$R" "$at" 2> "$R.err"
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    read -r id _ < "$R.$i"
    want+="$id %$i lane $i"$'\n'
  done
  # the jobs on disk are what the twelve calls printed, each with an id of its own
  run python3 -c 'import glob, json, sys
want = sorted(sys.argv[2].splitlines())
got = [json.load(open(f, encoding="utf-8")) for f in glob.glob(sys.argv[1] + "/jobs/*")]
print(want == sorted("%s %s %s" % (j["id"], j["pane"], j["argv"][-1]) for j in got), len({j["id"] for j in got}))' "$R" "$want"
  assert_output "True 12"
  [ ! -s "$R.err" ] || fail "$(< "$R.err")"
}
