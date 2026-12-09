# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# The run-agent MCP server's tools, imported with the stand-in `mcp` package (test/fixtures/mcp-stub): `run` starts
# now exactly as run-agent.sh <agent> "<prompt>" does, or schedules with `at`; `next` only prints the two lines.
load ../helpers/common
load ../helpers/run-agent

setup() { ra_setup; }
teardown() { ra_teardown; }
setup_file() { ra_file_server; }
teardown_file() { ra_file_server_stop; }

# tool <python expression using the server module as s>: its value, printed
tool() {
  env PYTHONPATH="$REPO/test/fixtures/mcp-stub" python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("run_agent_server", sys.argv[1])
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
print(eval(sys.argv[2]))' "$REPO/skills/run-agent/mcp/server.py" "$1"
}
# in_pane: this shell's run-agent calls target pane t, and claude is the recording fake
in_pane() {
  export TMUX="$(TM display -p '#{socket_path}'),0,0" TMUX_PANE="$(TM display -p -t t '#{pane_id}')" PATH="$T/bin:$PATH"
}
# shell_back: the fake claude has exited and pane t holds a shell again
shell_back() { wait_until 15 ra_prompt t; }

# R6, R8
@test "the server offers run and no schedule, and next takes only an agent and a prompt" {
  run tool '" ".join(sorted(s.mcp.tools))'
  assert_success
  assert_output "cancel handoff jobs next run"
  run tool 'list(__import__("inspect").signature(s.next).parameters)'
  assert_output "['agent', 'prompt']"
  # the detached relaunch next had (run=True) is gone: nothing in the server starts a process of its own
  run tool '[w for w in ("Popen", "start_new_session", "--relaunch") if w in __import__("inspect").getsource(s.next)] + [w for w in ("Popen", "start_new_session") if w in open(s.__file__).read()]'
  assert_output "[]"
}

# R8, R10
@test "the next tool returns the two lines of run-agent.sh --next and starts nothing" {
  run tool 's.next("evaluator", ".")'
  assert_success
  assert_equal "$output" "$(ra --next evaluator .)"
  assert_equal "${#lines[@]}" 2
  assert_equal "${lines[1]}" '/run-agent evaluator "."'
  assert_equal "$(ra --jobs)" "no scheduled runs"
}

# R7
@test "run outside tmux starts nothing and says so" {
  run tool 's.run("planner", "x")'
  assert_success
  assert_output "not started: not in tmux"
  assert_equal "$(ra --jobs)" "no scheduled runs"
}

# R7
@test "run without at does exactly what run-agent.sh <agent> \"<prompt>\" does and returns its running line" {
  ra_tmux_setup; : > "$RA_OUT"
  in_pane
  run tool 's.run("planner", "fetch it")'
  assert_success
  has "$output" '^running: claude --agent planner "fetch it"'
  local by_tool="$output"
  claude_ran '^subenv='
  cp "$RA_OUT" "$T/tool.rec"
  shell_back
  : > "$RA_OUT"
  run "$S" planner "fetch it"
  assert_success
  assert_equal "$by_tool" "$output"
  claude_ran '^subenv='
  assert_equal "$(cat "$T/tool.rec")" "$(cat "$RA_OUT")"
  fhas "$RA_OUT" "^pwd=$T/repo/sub\$"
  fhas "$RA_OUT" '^arg=planner$'
  fhas "$RA_OUT" '^arg=fetch it$'
}

# R6: with at it schedules, as the schedule tool did
@test "run with at schedules the run in the calling pane" {
  ra_tmux_setup; : > "$RA_OUT"
  in_pane
  run tool 's.run("worker", ".", at="in 10 min")'
  assert_success
  has "$output" '^scheduled #1: claude --agent worker "\."'
  has "$(ra --jobs)" '^#1  claude --agent worker "\."'
  assert_equal "$(cat "$RA_OUT")" ""
}
