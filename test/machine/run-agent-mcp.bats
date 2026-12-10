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

# opus-max R6, R7: with at, model and effort reach the job as real flags after -- (as without at), the runner replays
# them, and next still names no model or effort
@test "run with at stores model and effort as real --model/--effort flags, and the fired run gets them" {
  ra_tmux_setup; : > "$RA_OUT"
  in_pane
  run tool 's.run("worker", "Say hello", model="claude-opus-5-5", effort="max", at="in 10 min")'
  assert_success
  has "$output" '^scheduled #1: claude --agent worker "Say hello" --model claude-opus-5-5 --effort max --name "worker: repo (claude-opus-5-5)" at '
  no grep -q 'default)' <<<"$output"
  has "$(python3 "$RA_SRC/jobs.py" argv 1 | tr '\0' ' ')" '^claude --agent worker Say hello --model claude-opus-5-5 --effort max --name '
  fire_now 1
  claude_ran '^arg=claude-opus-5-5$'
  fhas "$RA_OUT" '^arg=--model$'
  fhas "$RA_OUT" '^arg=--effort$'
  fhas "$RA_OUT" '^arg=max$'
  run tool 's.next("worker", ".")'
  assert_success
  no grep -q -- '--model\|--effort\|opus\|max' <<<"$output"
}

# opus-max R8, R10: now and with at, a full id and xhigh pass unchanged; an effort outside the list is dropped and the
# returned line says the run starts on the agent's default
@test "run passes a full id and xhigh unchanged; an unknown effort is dropped with an ignored: line, now and with at" {
  ra_tmux_setup; : > "$RA_OUT"
  in_pane
  printf -- '---\nmodel: sonnet\neffort: medium\n---\n' > "$T/agents/worker.md"
  run tool 's.run("worker", ".", model="claude-opus-5-5", effort="xhigh", dry=True)'
  assert_success
  has "$output" '^command: claude --agent worker "\." --model claude-opus-5-5 --effort xhigh --name "worker: repo (claude-opus-5-5)"$'
  run tool 's.run("worker", ".", model="opus", effort="extreme", dry=True)'
  has "$output" '^command: claude --agent worker "\." --model opus --name "worker: repo (opus)" ignored: effort "extreme" (started on medium)$'
  run tool 's.run("worker", ".", effort="extreme", at="in 10 min")'
  has "$output" '^scheduled #1: claude --agent worker "\." --name "worker: repo (sonnet)" (sonnet, default) at .* ignored: effort "extreme" (started on medium)$'
  no grep -q -- '--effort' <<<"$(python3 "$RA_SRC/jobs.py" argv 1 | tr '\0' ' ')"
  # started now: the running line says it too, and claude gets no --effort
  run tool 's.run("worker", ".", effort="extreme")'
  assert_success
  has "$output" '^running: claude --agent worker "\." --name "worker: repo (sonnet)".* ignored: effort "extreme" (started on medium)$'
  echo "# effort extreme, running line: $(grep '^running:' <<<"$output")" >&3
  claude_ran '^arg=worker$'
  no grep -q -- '--effort\|extreme' "$RA_OUT"
}

# opus-max R4 (real clock here, so the spans are loose): an agent re-booking "it" on opus max passes the booked clock as `at` ("10:08pm", or the "10:08 PM ET"
# a scheduled line prints); that is read as at that clock and returns the scheduled line, instead of an unsure word
# that opens the confirm step in the caller's pane (which replaced the worker before it could cancel the old job)
@test "run with at reads a bare clock as that clock and schedules it with the flags, without a confirm step" {
  ra_tmux_setup; : > "$RA_OUT"
  in_pane
  run tool 's.run("worker", ".", model="opus", effort="max", at="10:08pm")'
  assert_success
  has "$output" '^scheduled #1: claude --agent worker "\." --model opus --effort max --name "worker: repo (opus)" at 10:08 PM ET[A-Za-z ]* (at 10:08pm, in [0-9hm ]*)$'
  no grep -q 'confirm\|default)' <<<"$output"
  has "$(python3 "$RA_SRC/jobs.py" argv 1 | tr '\0' ' ')" '^claude --agent worker \. --model opus --effort max --name '
  run tool 's.run("worker", ".", at="10:08 PM ET")'
  assert_success
  has "$output" '^scheduled #2: claude --agent worker "\." --name "worker: repo (sonnet)" (sonnet, default) at 10:08 PM ET[A-Za-z ]* (at 10:08 PM, in [0-9hm ]*)$'
  run tool 's.run("worker", ".", effort="max", at="1am tomorrow")'
  has "$output" '^scheduled #3: claude --agent worker "\." --effort max --name "worker: repo (sonnet)" (sonnet, default) at 1:00 AM ET[A-Za-z ]* (at 1am tomorrow, in [0-9hm ]*)$'
  no grep -q 'confirm' <<<"$output"
}
