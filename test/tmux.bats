#!/usr/bin/env bats
# stays bats: every test here needs a real tmux, and types into its panes
# skills/run-agent in a pane: scheduling, the runner, --handoff; and bin/tmux-quad.
# One private tmux server with a session a scenario, a fake claude that records its start, and a fake usage API file.
# setup_file starts all of them in one call of tmux; they run side by side and each test reads its own.
load helpers/common
load helpers/run-agent

setup() { W="$BATS_TEST_TMPDIR"; }
teardown() {
  [ -z "${TQ:-}" ] || {
    tmux -S "$TQ/s" kill-server 2> /dev/null
    rm -rf "$TQ"
  }
}
teardown_file() { ra_file_tree_end; }

# setup_file: sessions t and u schedule a run each for the end of a window that ends in some seconds, u after t. Then the
# API moves on to the next window's reset (18000 s later): the runner must not ask, wait or skip. t's run may start until
# 60 s after its time, u's until 6 h after. Session late schedules a run two hours in the past.
# Session hand is the pane test 3 hands off from.
setup_file() {
  on_windows && return 0
  local now R usage load="" seconds=9 pane=(bash --norc --noprofile)
  ra_file_tree
  ra_setup window
  command -v tmux > /dev/null 2>&1 || return 0
  # both runs have to be scheduled before the window ends, 2 to 3 s of work on a quiet Mac: more time anywhere else
  if on_mac && [ "${CI:-}" != true ]; then load=$(exec sysctl -n vm.loadavg); fi
  case "$load" in "{ "[0-3].*) seconds=6 ;; esac
  now=$(exec date +%s)
  R=$((now + seconds))
  echo "$R" > "$T/R"
  usage="$RUN_AGENT_USAGE_FILE"
  usage_at "$R"
  usage_at $((R + 18000)) "$T/moved.json"
  usage_at $((now + 600)) "$T/usage-hand.json"
  : > "$T/claude-late.out"
  # The socket is named run-agent-test-*, the name run-agent's test mode lets a test change panes on. The server gets this
  # environment, with the fake claude first on PATH, and so do the panes the detached runner starts in it.
  # Keys typed before a shell has started wait in its terminal.
  without_bats_fds env PATH="$T/bin:$PATH" SHELL="$T/bin/sh-norc" tmux -S "$T/run-agent-test-file" -f /dev/null \
    new-session -d -s t -c "$T/repo" "${pane[*]}" \; \
    new-session -d -s u -c "$T/repo" "${pane[*]}" \; \
    new-session -d -s late -e RUN_AGENT_HOME="$T/home-late" -e RA_OUT="$T/claude-late.out" -c "$T/repo" "${pane[*]}" \; \
    new-session -d -s hand -P -F '#{socket_path},0,0 #{pane_id}' -c "$T/repo" 'exec tail -f /dev/null' \; \
    send-keys -t =t: "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 60)) -- --model fable > '$T/sched.out' 2>&1; '$S' --jobs > '$T/jobs1.out'" Enter \; \
    send-keys -t =t: "tmux send-keys -t =u: '. $T/second' Enter" Enter \; \
    send-keys -t =late: "'$S' worker '.' --at $((now - 7200)) --at-text 'in 10m'" Enter \
    > "$T/hand" 2> "$T/tmux.err" || return 1
  printf '%s\n' "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 21600)) -- --model fable" \
    "read -r moved < '$T/moved.json'; printf '%s\n' \"\$moved\" > '$usage'; echo moved > '$T/moved-on'" > "$T/second"
}

# why: bug 1f (escape:1f) scheduling failed on macOS's BSD tools
@test "scheduling prints one line, writes the job and --jobs lists it" {
  ra_setup window
  local R
  R="$(< "$T/R")"
  python3 "$FIX/wait_for_line.py" 20 "$T/jobs1.out" || fail "nothing scheduled: $(cat "$T/sched.out" "$T/tmux.err")"
  output="$(< "$T/sched.out")"
  a_line "^scheduled #1: ${SHOWN//[()]/.} at .* ET live \(after window, in [0-9]*m\)\$"
  output="$(< "$T/jobs1.out")"
  a_line "^#1  ${SHOWN//[()]/.}  at .* ET live \(after window, in [0-9]*m\)  until .* ET  \[sleeping \(pid [0-9]*\)\]\$"
  run python3 -c '
import json, os, sys
path = next(path for path in sys.argv[1:] if os.path.exists(path))  # the run may have started since
job = json.load(open(path, encoding="utf-8"))
print(job["run_at"], job["at_text"], job["window"], job["source"], job["pane"][0], job["session"], job["cwd"])
print(*job["argv"][:3])' "$RUN_AGENT_HOME/jobs/1.json" "$RUN_AGENT_HOME/done/1.json"
  assert_output "$R after window 1 live % t $T/repo
claude --agent worker"
}

# why: branch skills/run-agent/scripts/runner.sh:late
@test "a run that wakes more than an hour late is skipped and does not start claude" {
  ra_setup late
  logged 30 '  #1  skipped  .*\(woke 1[0-9][0-9] min late'
  [ ! -s "$RA_OUT" ]
}

# ---- --handoff ----
# why: branch skills/run-agent/scripts/run-agent.sh:handoff
@test "a handoff keeps plans/ out of the commit even when git does not ignore it" {
  ra_setup hand
  mkdir "$T/handoff"
  cd "$T/handoff"
  git init -q
  echo a > a.txt
  git add a.txt
  git commit -q -m source
  echo more >> a.txt
  read -r TMUX TMUX_PANE < "$T/hand"
  export TMUX TMUX_PANE
  printf 'Done: x\nIn progress: y\nNext: z\n' > "$T/stdin"
  run ra --handoff worker "." -- --model haiku < "$T/stdin"
  assert_success
  a_line '^Commit: [0-9a-f]+ WIP: stopped at usage limit — y$'
  a_line '^Relaunch: .* ET \(job #1\)$'
  assert_equal "$(exec git ls-files)" "a.txt"
  assert_file_exist plans/WORKER_NOTES.md
}

# why: branch bin/tmux-quad:new-session
@test "smoke terminal-setup: opening the Claude terminal shows four panes" {
  ! on_windows || skip "Windows Git Bash has no tmux"
  temp_home
  unset CLAUDE_CONFIG_DIR TMUX TMUX_PANE
  local real
  real="$(command -v tmux)"
  TQ="$(exec mktemp -d "${TMPDIR:-/tmp}/tq.XXXXXX")" # short: a socket path has a length limit
  # the real tmux on a server of this test's own (test/fixtures/stand-ins/own-server), detached
  export TQ REAL_TMUX="$real"
  PATH="$FIX/stand-ins/own-server:$PATH" SHELL="$RA_FIX/sh-norc" without_bats_fds bash "$REPO/bin/tmux-quad" > "$W/quad.log" 2>&1 < /dev/null
  run "$real" -S "$TQ/s" list-panes -a -F pane
  assert_output "$(printf 'pane\npane\npane\npane')"
}

# why: bug 3 (escape:3) a job scheduled after a usage window ran late or was skipped
@test "a window run fires at its stored time although the API moved on" {
  ra_setup window
  local R due n
  R="$(< "$T/R")"
  due="$(TZ=America/New_York date_at "$R" '+%I:%M:%S %p')"
  python3 "$FIX/wait_for_line.py" 60 "$LOG" '(?s)  #1  fired  .*  #2  |  #2  fired  .*  #1  ' || fail "not both fired: $(cat "$LOG" "$RUN_AGENT_HOME"/logs/*.log 2>&1)"
  # shellcheck disable=SC2034  # a_line reads it
  output="$(< "$LOG")"
  for n in 1 2; do
    a_line "  #$n  fired  ${SHOWN//[()]/.}  \(due ${due#0} ET live, woke 1?[0-9] s after\)\$"
  done
  # both were asleep behind panes of their own before the API moved on
  run python3 -c '
import json, os, sys
top, home, R = sys.argv[1], sys.argv[2], int(sys.argv[3])
one, two = (json.load(open(f"{home}/done/{n}.json", encoding="utf-8")) for n in (1, 2))
print(one["run_at"], two["run_at"], one["pane"] != two["pane"], os.path.getmtime(f"{top}/moved-on") < R)' "$T" "$RUN_AGENT_HOME" "$R"
  assert_output "$R $R True True"
  python3 "$FIX/wait_for_line.py" 15 "$RA_OUT" '^arg=worker: repo \(fable\)$' || fail "fake claude record: $(cat "$RA_OUT")"
}
