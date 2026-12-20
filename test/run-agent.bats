# skills/run-agent: run-agent.sh, its job store, its runner, --handoff, --step and its MCP server.
# A private tmux server, a fake claude that records its start, and a fake usage API file.
load helpers/common
load helpers/run-agent

setup() {
  ra_setup
  export RUN_AGENT_NO_RETRY=1
}
teardown() { ra_teardown; }
setup_file() {
  on_windows && return 0
  (window_runs) > "$BATS_FILE_TMPDIR/window.log" 2>&1 & # waits most of its time, so it waits beside the other tests
  ra_file_server
}
teardown_file() {
  ra_file_server_stop
  T="$(cat "$BATS_FILE_TMPDIR/window.T" 2> /dev/null)"
  unset RA_FILE_SOCK
  ra_teardown
}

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
@test "a run aimed at a folder that does not exist asks before creating it" {
  ra_clock
  run ra --step "worker $T/new-folder"
  assert_success
  assert_output --partial 'header "Run?"'
  assert_output --partial 'will be created'
  assert_file_not_exist "$T/new-folder"
  # why: bug 78cfd5a, c304c97, 5a56f7a, 2260ecd: lines the parser misread, and a clock outside US Eastern
  export TZ=UTC
  run ra --parse "worker at 12"
  assert_output --partial '"at_shown": "12:00 AM ET (at 12, in 6h 0m)"'
  run ra --step "worker this week"
  assert_success
  assert_output --partial 'week'
  run ra --parse "worker --at"
  assert_output --partial '"--at"'
}

# why: bug 4 (escape:4) two jobs scheduled in the same second got one id
@test "twelve runs scheduled at the same instant each get their own id and job" {
  local R="$T/race" i id at
  mkdir -p "$R"
  : > "$R.err"
  at=$(($(date +%s) + 600))
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    RUN_AGENT_HOME="$R" python3 "$RA_SRC/jobs.py" write --run-at "$at" --pane "%$i" -- claude --name "lane $i" > "$R.$i" 2>> "$R.err" 3>&- &
  done
  wait
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do echo "$(cut -f1 "$R.$i") %$i lane $i"; done | sort > "$R.want"
  python3 -c 'import glob, json, sys
for f in glob.glob(sys.argv[1] + "/jobs/*"):
    j = json.load(open(f)); print(j["id"], j["pane"], j["argv"][-1])' "$R" | sort > "$R.got"
  assert_equal "$(cat "$R.got")" "$(cat "$R.want")"
  assert_equal "$(cut -d' ' -f1 "$R.got" | sort -u | wc -l)" 12
  assert_equal "$(cat "$R.err")" ""
}

# ---- in a tmux pane ----
scheduling() {
  ra_tmux_setup
  : > "$RA_OUT"
}

# why: bug 1f (escape:1f) scheduling failed on macOS's BSD tools
@test "scheduling prints one line, writes the job and --jobs lists it" {
  scheduling
  local R
  R=$(($(date +%s) + 600))
  usage_at "$R"
  keys "'$S' worker '.' --at $R --at-text 'after window' --window -- --model fable > '$T/sched.out' 2>&1; '$S' --jobs > '$T/jobs1.out'"
  wait_until 20 test -s "$T/jobs1.out"
  fhas "$T/sched.out" "^scheduled #1: $SHOWN at .* ET live (after window, in [0-9]*m)\$"
  run python3 -c '
import json, sys
job = json.load(open(sys.argv[1], encoding="utf-8"))
print(job["run_at"], job["at_text"], job["window"], job["source"], job["pane"][0], job["session"], job["cwd"])
print(*job["argv"][:3])' "$RUN_AGENT_HOME/jobs/1.json"
  assert_output "$R after window 1 live % t $T/repo
claude --agent worker"
  fhas "$T/jobs1.out" "^#1  $SHOWN  at .* ET live (after window, in [0-9]*m)  \[sleeping (pid [0-9]*)\]\$"
}

# When a window ends the API already reports the next window's reset (run_at + 18000): the runner must not ask,
# wait or skip. One run may start until 60 s after its time, the other until 6 h after.
# window_runs (from setup_file): both runs scheduled for the window's end, on a tmux server of their own, and then the
# API moved on. The last test of this file reads what came of them.
window_runs() {
  unset RA_FILE_SOCK
  # shellcheck disable=SC2034  # ra_setup and temp_home read them
  BATS_TEST_NUMBER=window BATS_TEST_TMPDIR="$BATS_FILE_TMPDIR/window"
  ra_setup || return 1
  echo "$T" > "$BATS_FILE_TMPDIR/window.T"
  scheduling || return 1
  local R
  TM new-session -d -s u -c "$T/repo" "$PANE_ENV bash --norc --noprofile"
  ra_ready u || return 1
  R=$(($(date +%s) + 6))
  usage_at "$R"
  echo "$R" > "$T/R"
  keys "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 60)) -- --model fable"
  TARGET=u keys "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 21600)) -- --model fable"
  ra_asleep 1 && ra_asleep 2 || return 1
  [ "$(jget 1 pane)" != "$(jget 2 pane)" ] || {
    echo "both runs sit in one pane: the second would kill the first"
    return 1
  }
  echo "$(jget 1 run_at) $(jget 2 run_at)" > "$T/run_at"
  usage_at $((R + 18000))
  : > "$T/moved-on"
}

# why: branch skills/run-agent/scripts/runner.sh:late
@test "a run that wakes more than an hour late is skipped and does not start claude" {
  scheduling
  keys "'$S' worker '.' --at $(($(date +%s) - 7200)) --at-text 'in 10m'"
  logged 30 "  #1  skipped  .*(woke 1[0-9][0-9] min late"
  assert_equal "$(cat "$RA_OUT")" ""
}

# ---- --handoff ----
# handing_off: a repo $H with a tracked edit, and this shell in pane t
handing_off() {
  scheduling
  H="$T/handoff"
  mkdir -p "$H"
  git -C "$H" init -q
  echo a > "$H/a.txt"
  git -C "$H" add a.txt
  git -C "$H" commit -q -m source
  echo more >> "$H/a.txt"
  TMUX="$(TM display -p '#{socket_path}'),0,0"
  TMUX_PANE="$(TM display -p -t =t: '#{pane_id}')"
  export TMUX TMUX_PANE
  usage_at $(($(date +%s) + 600))
}

# why: branch skills/run-agent/scripts/run-agent.sh:handoff
@test "a handoff keeps plans/ out of the commit even when git does not ignore it" {
  handing_off
  cd "$H"
  printf 'Done: x\nIn progress: y\nNext: z\n' > "$T/stdin"
  run ra --handoff worker "." -- --model haiku < "$T/stdin"
  assert_success
  a_line '^Commit: [0-9a-f]+ WIP: stopped at usage limit — y$'
  a_line '^Relaunch: .* ET \(job #1\)$'
  assert_equal "$(git ls-files)" "a.txt"
  assert_file_exist plans/WORKER_NOTES.md
}

# why: bug 4 (escape:4) two jobs scheduled in the same second got one id
@test "three handoffs at the same instant get three job ids, each for its own folder" {
  handing_off
  local frozen i id
  frozen=$(date +%s)
  mkdir -p "$T/sync/seen"
  mkfifo "$T/sync/go"
  for i in 1 2 3; do
    mkdir -p "$T/lane$i"
    git -C "$T/lane$i" init -q
    git -C "$T/lane$i" commit -q --allow-empty -m init
  done
  for i in 1 2 3; do
    (
      cd "$T/lane$i" || exit 1
      export PYTHONPATH="$RA_FIX/sync" RA_SYNC_DIR="$T/sync/seen" RA_SYNC_GO="$T/sync/go" RUN_AGENT_NOW="$frozen"
      printf 'Next: lane %s\n' "$i" | ra --handoff worker "lane $i" > "$T/lane$i.out" 2>&1
    ) 3>&- &
  done
  wait
  for i in 1 2 3; do
    id="$(sed -n 's/^Relaunch: .* ET (job #\([0-9]*\))$/\1/p' "$T/lane$i.out")"
    [ -n "$id" ] || fail "$(cat "$T/lane$i.out")"
    assert_equal "$(jget "$id" cwd)" "$T/lane$i"
    echo "$id" >> "$T/ids"
  done
  assert_equal "$(sort -u "$T/ids" | wc -l)" 3
}

# why: bug 3 (escape:3) a job scheduled after a usage window ran late or was skipped
@test "a window run fires at its stored time although the API moved on" {
  local R due u W
  W="$(cat "$BATS_FILE_TMPDIR/window.T")"
  wait_until 30 test -e "$W/moved-on" || fail "$(cat "$BATS_FILE_TMPDIR/window.log")"
  export RUN_AGENT_HOME="$W/home" RA_OUT="$W/claude.out"
  LOG="$RUN_AGENT_HOME/jobs.log"
  export RUN_AGENT_TZ=America/New_York
  R="$(cat "$W/R")"
  assert_equal "$(cat "$W/run_at")" "$R $R"
  due="$(TZ=America/New_York python3 -c 'import sys, time
print(time.strftime("%I:%M:%S %p ET", time.localtime(int(sys.argv[1]))).lstrip("0"))' "$R")"
  for u in 1 2; do
    logged 60 "  #$u  "
    fhas "$LOG" "  #$u  fired  $SHOWN  (due $due live, woke 1\{0,1\}[0-9] s after)\$"
  done
  wait_until 15 grep -q -- 'arg=worker: repo (fable)' "$RA_OUT" || fail "fake claude record: $(cat "$RA_OUT")"
}
