# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# bats file_tags=feature:run-agent
# The start folder on every path (scripts/startdir.py): the nearest folder at or above the caller's that holds
# plans/ (from inside plans/, its parent), never ~/files or above; else the git root, never ~/files or ~; else the
# caller's folder. A folder named in the call is used as named. Each case is called from <project>/plans, where
# ~/files is a temp folder: $TEST_HOME/files under the test's own HOME, a stray repo with no commit (issue #87). Each
# case prints a `# start-folder:` line (path, caller, folder chosen, name) before it asserts, so the same file run on
# an older commit shows what that commit chose.
load ../helpers/common
load ../helpers/run-agent

setup() {
  ra_setup; ra_tmux_setup; : > "$RA_OUT"
  P="$TEST_HOME/files"; git init -q "$P"            # the stray parent repo of #87: 0 commits, never a start folder
  PROJ="$P/proj"; C="$PROJ/plans"; mkdir -p "$C"
  echo work > "$PROJ/app.txt"
  NOTE="started in proj (you were in proj/plans)"
  cd "$C" || return 1
}
teardown() { ra_teardown; }
setup_file() { ra_file_server; }
teardown_file() { ra_file_server_stop; }

# in_pane: this shell's run-agent calls target pane t, and claude is the recording fake
in_pane() {
  export TMUX="$(TM display -p '#{socket_path}'),0,0" TMUX_PANE="$(TM display -p -t t '#{pane_id}')" PATH="$T/bin:$PATH"
}
# tool <python expression using the server module as s>: its value, printed (the server's own folder is $C, as
# Claude Code sets CLAUDE_PROJECT_DIR for a session started in <project>/plans)
tool() {
  CLAUDE_PROJECT_DIR="$C" env PYTHONPATH="$REPO/test/fixtures/mcp-stub" python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("run_agent_server", sys.argv[1])
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
print(eval(sys.argv[2]))' "$REPO/skills/run-agent/mcp/server.py" "$1"
}
# rel <path>: relative to the temp ~/files
rel() { local p="${1#"$P"/}"; [ "$1" = "$P" ] && p="files (~/files itself)"; echo "$p"; }
# report <path> <caller> <chosen> [<more>]: the line the picture report is built from
report() { echo "# start-folder: path=$1 | caller=$(rel "$2") | chosen=$(rel "$3")${4:+ | $4}" >&3; }
# ran_in: the folder the fake claude started in, once it has
ran_in() { claude_ran '^pwd=' >/dev/null && sed -n 's/^pwd=//p' "$RA_OUT"; }
ran_name() { grep -m1 '^arg=.*: ' "$RA_OUT" | sed 's/^arg=//'; }
# window <name> <dir>: a new window running a plain shell in <dir>
window() { TM new-window -t t: -n "$1" -c "$2" "$PANE_ENV bash --norc --noprofile"; ra_ready "t:$1"; }

# R8: the chain logged in #87, one call after another from the same <project>/plans session
@test "start folder: the logged chain (typed /run-agent, then Bash run-agent.sh, then the MCP run tool) starts each in <project>" {
  in_pane
  local how got
  for how in typed bash mcp; do
    : > "$RA_OUT"
    case "$how" in
      typed) run ra --relaunch 'worker' ;;
      bash) run "$S" worker ;;
      mcp) run tool 's.run("worker", ".")' ;;
    esac
    got="$(ran_in)"
    report "chain: $how" "$C" "$got" "name=$(ran_name) | line=$(grep -m1 'started in' <<<"$output")"
    assert_equal "$got" "$PROJ"
    assert_equal "$(ran_name)" "worker: proj (sonnet)"
    has "$output" "$NOTE\$"
    wait_until 15 ra_prompt t
  done
}

@test "start folder: the MCP run tool, now, from <project>/plans starts in <project> and says so" {
  in_pane
  run tool 's.run("worker", ".")'
  local line="$output" got; got="$(ran_in)"
  report "MCP run (now)" "$C" "$got" "name=$(ran_name) | line=$line"
  assert_equal "$got" "$PROJ"
  assert_equal "$(ran_name)" "worker: proj (sonnet)"
  has "$line" "^running: claude --agent worker \"\\.\" --name \"worker: proj (sonnet)\" $NOTE\$"
}

@test "start folder: the MCP run tool with at stores <project> in the job and says so" {
  in_pane
  run tool 's.run("worker", ".", at="in 10 min")'
  local line="$output" got; got="$(jget 1 cwd)"
  report "MCP run (with at)" "$C" "$got" "job folder=$(jget 1 folder) | line=$line"
  assert_equal "$got" "$PROJ"
  assert_equal "$(jget 1 folder)" "proj"
  has "$line" "^scheduled #1: claude --agent worker \"\\.\" --name \"worker: proj (sonnet)\" (sonnet, default) at .* $NOTE\$"
  assert_equal "$(cat "$RA_OUT")" ""
}

@test "start folder: run-agent.sh from Bash starts in <project>; a folder named in the call is used as named" {
  in_pane
  run "$S" worker
  local line="$output" got; got="$(ran_in)"
  report "run-agent.sh (Bash)" "$C" "$got" "name=$(ran_name) | line=$line"
  assert_equal "$got" "$PROJ"
  assert_equal "$line" "running: claude --agent worker \".\" --name \"worker: proj (sonnet)\" $NOTE"
  # --cwd names the folder: as named, no note
  run ra --dry-run worker --cwd "$C"
  has "$output" "^dir: $C\$"
  has "$output" "^command: cd '$C' && claude --agent worker \".\" --name \"worker: plans (sonnet)\""
}

@test "start folder: a typed /run-agent starts in <project>, and its scheduled line says so" {
  in_pane
  run ra --relaunch 'worker'
  local line="$output" got; got="$(ran_in)"
  report "/run-agent (typed)" "$C" "$got" "name=$(ran_name) | line=$line"
  assert_equal "$got" "$PROJ"
  has "$line" "^running: claude --agent worker \"\\.\" --name \"worker: proj (sonnet)\" $NOTE\$"
  run ra --relaunch 'worker in 10 min'
  has "$output" "^scheduled #1: .* $NOTE\$"
  assert_equal "$(jget 1 cwd)" "$PROJ"
}

@test "start folder: the --step confirm asks with the note, then starts in <project>" {
  in_pane
  run ra --step 'worker confirm'
  local q="$output"
  run ra --step 'worker confirm | Yes'
  local line="$output" got; got="$(ran_in)"
  report "--step (confirm)" "$C" "$got" "name=$(ran_name) | asked=$(grep -m1 "started in" <<<"$q") | line=$(grep -m1 "^running:" <<<"$line")"
  has "$q" "(in [~]/files/proj) .*? $NOTE\$"
  assert_equal "$got" "$PROJ"
  has "$line" "^running: .* $NOTE\$"
}

@test "start folder: #87 handoff names the next agent after <project>, inits it and commits there, never in the files folder above it" {
  in_pane
  printf 'Done: a\nIn progress: the parser\nNext: z\n' > "$T/stdin"
  run ra --handoff worker "." -- --model opus < "$T/stdin"
  local out="$output" id; id="$(sed -n 's/^Relaunch: .*(job #\([0-9]*\))$/\1/p' <<<"$out")"
  report "handoff (#87)" "$C" "$(jget "$id" cwd)" "name=$(sed -n 's/.*--name "\([^"]*\)".*/\1/p' <<<"$(jget "$id" shown)") | note=$(ls "$PROJ/plans/WORKER_NOTES.md" "$P/plans/WORKER_NOTES.md" 2>/dev/null | tr '\n' ' ')| commit in=$(git -C "$PROJ" rev-parse --show-toplevel 2>/dev/null | sed "s|^$P/||; s|^$P\$|files|")"
  assert_success
  assert_equal "$(line 1 "$out")" "Note: plans/WORKER_NOTES.md"
  has "$(line 2 "$out")" "^Commit: [0-9a-f]* WIP: stopped at usage limit — the parser (new repo: git init in proj)\$"
  has "$(line 3 "$out")" '^Relaunch: .* ET (job #[0-9]*)$'
  # the next agent's name and folder
  assert_equal "$(jget "$id" cwd)" "$PROJ"
  assert_equal "$(jget "$id" folder)" "proj"
  has "$(jget "$id" shown)" '--name "worker: proj (opus)"$'
  # the project holds .git, the note and the commit; plans/ stays out of it
  assert_equal "$(git -C "$PROJ" rev-parse --show-toplevel)" "$PROJ"
  fhas "$PROJ/plans/WORKER_NOTES.md" '^Next: z$'
  assert_equal "$(git -C "$PROJ" log --format=%s)" "WIP: stopped at usage limit — the parser"
  assert_equal "$(git -C "$PROJ" show --name-only --format= HEAD)" "app.txt"
  # the temp ~/files has no commit and no plans/
  run git -C "$P" rev-parse -q --verify HEAD
  assert_failure
  assert_file_not_exist "$P/plans"
}

@test "start folder: a job relaunched from waiting with its folder gone starts in the caller's <project>" {
  local AG="env -u RUN_AGENT_HUMAN RUN_AGENT_FROM=worker"
  window agentwin "$C"
  TARGET=t:agentwin keys "$AG '$S' worker '.' --at $(( $(date +%s) + 600 )) --at-text 'in 10m' > '$T/ag.out' 2>&1"
  ra_id "$T/ag.out"
  ra_asleep "$ID"
  local booked; booked="$(jget "$ID" cwd)"
  TM kill-window -t t:agentwin
  fire_now "$ID"
  logged 60 "  #$ID  waiting: no pane  "
  # the stored folder is gone by the time a person calls run-agent from <project>/plans: run-agent.sh:265-267
  python3 -c 'import json, sys; j = json.load(open(sys.argv[1])); j["cwd"] = sys.argv[2]; json.dump(j, open(sys.argv[1], "w"))' \
    "$RUN_AGENT_HOME/jobs/$ID.json" "$T/gone"
  window human "$C"
  TARGET=t:human keys "'$S' --jobs > '$T/human.out' 2>&1"
  logged 20 "  #$ID  fired in new window  "
  local got; got="$(ran_in)"
  report "relaunch (waiting job)" "$C" "$got" "booked=$(rel "$booked")"
  assert_equal "$booked" "$PROJ"
  assert_equal "$got" "$PROJ"
}

@test "start folder: a new window from <project>/plans opens in <project>, named after it" {
  in_pane
  run "$S" worker --target window
  local line="$output" got; got="$(ran_in)"
  report "new window" "$C" "$got" "name=$(ran_name) | line=$line"
  assert_equal "$got" "$PROJ"
  has "$line" "^opened t:[0-9]*\\.[0-9]* (%[0-9]*): claude --agent worker \"\\.\" --name \"worker: proj (sonnet)\" $NOTE\$"
  TM list-windows -t t -F '#{window_name}' | grep -qx 'worker: proj'
}

@test "start folder: a fresh folder with no plans/ and no repo starts in itself, with no note" {
  local F="$T/fresh"; mkdir -p "$F"; cd "$F"
  in_pane
  run "$S" worker
  local line="$output" got; got="$(ran_in)"
  report "fresh folder" "$F" "$got" "name=$(ran_name) | line=$line"
  assert_equal "$got" "$F"
  assert_equal "$line" 'running: claude --agent worker "." --name "worker: fresh (sonnet)"'
}

@test "start folder: the files folder and the home folder are never a start folder, session name or trust key, even as a git root" {
  # a folder in the stray ~/files repo, with no plans/: itself, not ~/files
  mkdir -p "$P/other"; cd "$P/other"
  run ra --dry-run worker
  report "git root is files" "$P/other" "$(sed -n 's/^dir: //p' <<<"$output")" "name=$(sed -n 's/^command: .*--name "\([^"]*\)".*/\1/p' <<<"$output")"
  has "$output" "^dir: $P/other\$"
  has "$output" '^command: claude --agent worker "." --name "worker: other (sonnet)"'
  run python3 "$RA_SRC/startdir.py" "$P/other"
  assert_output "$P/other	"
  echo '{"projects": {}}' > "$TEST_HOME/.claude.json"
  run python3 "$RA_SRC/trust.py" "$P/other"
  assert_success
  assert_equal "$(python3 -c 'import json, sys; print(" ".join(sorted(json.load(open(sys.argv[1]))["projects"])))' "$TEST_HOME/.claude.json")" \
    "$(cd "$P/other" && pwd -P)"
  # a plans/ in ~/files itself or in ~ is never taken
  mkdir -p "$P/plans" "$TEST_HOME/plans"; git init -q "$TEST_HOME"
  run python3 "$RA_SRC/startdir.py" "$P/other"
  assert_output "$P/other	"
  mkdir -p "$TEST_HOME/elsewhere"
  run python3 "$RA_SRC/startdir.py" "$TEST_HOME/elsewhere"
  assert_output "$TEST_HOME/elsewhere	"
  # a handoff there makes no repo and no commit in ~/files
  rm -rf "$P/plans" "$TEST_HOME/plans"
  printf 'Next: z\n' > "$T/stdin"
  cd "$P"
  run ra --handoff worker < "$T/stdin"
  assert_equal "$(line 2 "$output")" "Commit: no git (files is never a commit target)"
  run git -C "$P" rev-parse -q --verify HEAD
  assert_failure
}
