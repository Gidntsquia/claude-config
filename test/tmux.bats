#!/usr/bin/env bats
# stays bats in CI: every test here needs a real tmux and types into its panes, and CI has run them with bats
# skills/run-agent in a pane: scheduling, the runner, --handoff; and bin/tmux-quad.
# One private tmux server with a session a scenario, a fake claude that records its start, and a fake usage API file.
# One call of tmux starts all of them; they run side by side and each test reads its own.
load helpers/common
load helpers/run-agent

setup() { W="$BATS_TEST_TMPDIR"; }
teardown() {
  [ -z "${TQ:-}" ] || {
    tmux -S "$TQ/s" kill-server 2> /dev/null
    rm -rf "$TQ"
  }
  [ -z "${AGAIN:-}" ] || ra_file_tree_end
}
teardown_file() { ra_file_tree_end; }

# the scenario story_panes (helpers/run-agent.bash); in a full run it started first, beside the static checks
setup_file() {
  on_windows && return 0
  story panes
  RA_TOP="$(< "$STORY/top")"
  export RA_TOP
}

# why: bug 1f (escape:1f) scheduling failed on macOS's BSD tools
@test "scheduling prints one line, writes the job and --jobs lists it" {
  ra_setup window
  local R id
  R="$(< "$T/R")"
  python3 "$FIX/wait_for_line.py" 20 "$T/jobs1.out" || fail "nothing scheduled: $(cat "$T/sched.out" "$T/tmux.err")"
  output="$(< "$T/sched.out")"
  id="${output#scheduled #}" # 1 or 2: another pane schedules at the same time
  id="${id%%:*}"
  a_line "^scheduled #[12]: ${SHOWN//[()]/.} at .* ET live \(after window, in [0-9]*m\)\$"
  output="$(< "$T/jobs1.out")"
  a_line "^#$id  ${SHOWN//[()]/.}  at .* ET live \(after window, in [0-9]*m\)  until .* ET  \[sleeping \(pid [0-9]*\)\]\$"
  run python3 -c '
import json, os, sys
path = next(path for path in sys.argv[1:] if os.path.exists(path))  # the run may have started since
job = json.load(open(path, encoding="utf-8"))
print(job["run_at"], job["at_text"], job["window"], job["source"], job["pane"][0], job["session"], job["cwd"])
print(*job["argv"][:3])' "$RUN_AGENT_HOME/jobs/$id.json" "$RUN_AGENT_HOME/done/$id.json"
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
  python3 "$FIX/wait_for_line.py" 60 "$STORY/step.handoff.rc" '^[0-9]' || fail "no handoff: $(cat "$STORY/hand_off.log")"
  cd "$T/handoff"
  saw handoff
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
  python3 "$FIX/wait_for_line.py" 60 "$T/moved-on" || fail "not both scheduled: $(cat "$T/sched.out" "$T/tmux.err")"
  if [ ! "$T/moved-on" -ot "$T/R" ]; then # the window was over before both slept (panes_window): once more, a longer one
    ra_file_tree
    AGAIN=1
    ra_setup window
    panes_window 8
  fi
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
