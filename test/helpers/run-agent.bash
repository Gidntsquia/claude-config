# Shared by test/run-agent.bats (the calls that need no tmux) and test/tmux.bats (those in a real pane).
#
# A file's tests work in one folder, "$T" (short, under /tmp: a tmux socket path has a length limit), made once in
# setup_file: a git repo, sibling folders, fake agents, the job stores and every tmux socket (TMUX_TMPDIR). Each test, and
# each pane that schedules, has a job store of its own in it. What they left running ends once, in teardown_file. The
# caller's claude, tmux and run-agent variables are removed, so a test run from inside an agent session behaves like one
# run from a plain shell, and no tmux command can reach the server of the person running the suite.
# shellcheck disable=SC2034  # SHOWN, S and others are read by the test files
RA_SRC="$REPO/skills/run-agent/scripts"
RA_FIX="$REPO/test/fixtures/run-agent"
SHOWN='claude --agent worker "." --model fable --name "worker: repo (fable)"'

# ra_file_tree (in setup_file): the folder of this file's tests
ra_file_tree() {
  on_windows && return 0
  RA_TOP="$(exec mktemp -d /tmp/ra.XXXXXX)" || return 1
  cd -P "$RA_TOP" || return 1
  export RA_TOP="$PWD"
  ra_tree "$RA_TOP"
}
# ra_file_tree_end (in teardown_file): what any test of the file left running ends, and the folder goes
ra_file_tree_end() {
  [ -n "${RA_TOP:-}" ] && [ -d "$RA_TOP" ] || return 0
  cd / || return 1
  python3 "$RA_FIX/end.py" "$RA_TOP"
}

# ra_setup <name>: the environment of a test (or of setup_file's scenario), with the job store $T/home-<name>
ra_setup() {
  if on_windows; then skip "run-agent needs tmux, which Windows Git Bash lacks"; fi
  # shellcheck disable=SC2086  # the names of the variables, apart
  unset ${!CLAUDE*} ${!TMUX*} ${!ANTHROPIC*} ${!RUN_AGENT_*}
  T="$RA_TOP"
  temp_home "$T/user" # its .claude.json is there (ra_tree)
  S="$RA_SRC/run-agent.sh"
  export RUN_AGENT_TEST=1 RUN_AGENT_TEST_DIR="$T" RUN_AGENT_HOME="$T/home-$1" TMUX_TMPDIR="$T" RUN_AGENT_TEST_PID=$$
  export RUN_AGENT_HUMAN=1 RUN_AGENT_NO_RETRY=1 SHELL=/bin/sh TERM=xterm-256color RUN_AGENT_TZ=America/New_York
  # the runner's waits for claude to show (1 s between looks, 2 s once seen), cut for the tests
  export RUN_AGENT_POLL_S=0.1 RUN_AGENT_CONFIRM_S=0.2
  # no __pycache__ in the scripts folder: compiled modules go to one cache of this run (temp_home does so on macOS)
  export PYTHONPYCACHEPREFIX="${PYTHONPYCACHEPREFIX:-$BATS_RUN_TMPDIR/pycache}"
  git_identity
  export RUN_AGENT_AGENTS_DIR="$T/agents" RUN_AGENT_USAGE_FILE="$T/usage-$1.json" RA_OUT="$T/claude-$1.out"
  LOG="$RUN_AGENT_HOME/jobs.log"
  if on_mac; then
    # What a stock Mac has (test/helpers/stock-mac.sh): /bin/bash 3.2 and the system tools, plus tmux (ra_tree).
    export PATH="$T/path:/usr/bin:/bin:/usr/sbin:/sbin" LANG=en_US.UTF-8
    unset LC_ALL
  else
    export PATH="$T/path:$PATH" LC_ALL=C.UTF-8
  fi
  cd "$T/repo" || return 1 # the git root: a call from a subfolder starts here anyway (startdir.py)
}

# ra_tree <folder>: the folders, agents, claude stub and git repo a test works in
ra_tree() {
  local T="$1" a v
  mkdir -p "$T/repo/sub" "$T/sibling" "$T/my project" "$T/bin" "$T/agents" "$T/path" "$T/user"
  if on_mac; then
    if v="$(command -v tmux)"; then ln -s "$v" "$T/path/tmux"; fi
    # /usr/bin/git and /usr/bin/python3 only look up these two and start them, 10 to 20 ms a start
    v="$(exec xcode-select -p 2> /dev/null)/usr/bin"
    [ ! -x "$v/git" ] || [ ! -x "$v/python3" ] || ln -s "$v/git" "$v/python3" "$T/path/"
  fi
  for a in worker:sonnet planner:fable evaluator:opus helper:opus; do
    printf -- '---\nmodel: %s\n---\n' "${a#*:}" > "$T/agents/${a%:*}.md"
  done
  # the config every start marks its folder trusted in (trust.py); without one each start says `trust not saved`
  printf '{}\n' > "$T/user/.claude.json"
  # No test reaches a real claude: the one on PATH fails loudly, and the one that records its start stands before it in
  # the panes. Links: a newly written executable starts slowly on macOS.
  ln -s "$FIX/stand-ins/stub-claude" "$T/path/claude"
  ln -s "$RA_FIX/sh-norc" "$T/bin/sh-norc"
  ln -s "$RA_FIX/claude-record" "$T/bin/claude"
  git -C "$T/repo" init -q
}

# Anything run-agent starts may leave a runner or a tmux server behind: no bats descriptor goes with it.
ra() { without_bats_fds "$S" "$@"; }

# usage_at <epoch> [<file>]: the fake usage API's answer: the window resets then
usage_at() {
  local at
  at="$(TZ=UTC date_at "$1" +%Y-%m-%dT%H:%M:%S)"
  printf '{"five_hour": {"utilization": 1.0, "resets_at": "%s+00:00"}}\n' "$at" > "${2:-$RUN_AGENT_USAGE_FILE}"
}
# date_at <epoch> <format>: date at that time in the zone of TZ; the last command of a subshell (GNU date or a Mac's)
date_at() {
  if on_mac; then exec /bin/date -r "$1" "$2"; else exec date -d "@$1" "$2"; fi
}
# logged <seconds> <extended regex>: wait for a jobs.log line
logged() {
  python3 "$FIX/wait_for_line.py" "$1" "$LOG" "$2" || fail "jobs.log has no: $2" "$(cat "$LOG" "$RUN_AGENT_HOME"/logs/*.log 2>&1)"
}

# story_panes, what test/tmux.bats reads, begun (its folder is in the file `top`): sessions t and u schedule a run each for the end of a window that ends in some seconds, u after t. Then the
# API moves on to the next window's reset (18000 s later): the runner must not ask, wait or skip. t's run may start until
# 60 s after its time, u's until 6 h after. Session late schedules a run two hours in the past.
# Session hand is the pane a run is handed off from: that goes on beside the story (hand_off), for test 3 to read.
story_panes() {
  on_windows && return 0
  local now R usage load="" seconds=8 pane=(bash --norc --noprofile)
  ra_file_tree || return 1
  echo "$RA_TOP" > "$BATS_FILE_TMPDIR/top"
  ra_setup window
  command -v tmux > /dev/null 2>&1 || return 0
  # both runs have to be scheduled before the window ends: 1.5 to 3 s of work on a Mac at a load of 25 to 127, and 4 to
  # 5.3 s at one of 141 to 207 (2026-12-29)
  if on_mac && [ "${CI:-}" != true ]; then load=$(exec sysctl -n vm.loadavg); fi
  case "$load" in "{ "[0-9].* | "{ "[1-9][0-9].* | "{ "1[0-2][0-9].*) seconds=6 ;; esac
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
    send-keys -t =t: "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 60)) -- --model fable > '$T/sched.out' 2>&1; tmux send-keys -t =u: '. $T/second' Enter; '$S' --jobs > '$T/jobs1.out'" Enter \; \
    send-keys -t =late: "'$S' worker '.' --at $((now - 7200)) --at-text 'in 10m'" Enter \
    > "$T/hand" 2> "$T/tmux.err" || return 1
  printf '%s\n' "'$S' worker '.' --at $R --at-text 'after window' --window --until $((R + 21600)) -- --model fable" \
    "read -r moved < '$T/moved.json'; printf '%s\n' \"\$moved\" > '$usage'; echo moved > '$T/moved-on'" > "$T/second"
  hand_off > "$BATS_FILE_TMPDIR/hand_off.log" 2>&1 &
}

# hand_off: --handoff from the pane of session hand, in a project whose git does not ignore plans/ (`saw handoff`)
hand_off() {
  ra_setup hand
  mkdir "$T/handoff" && cd "$T/handoff" || return 1
  git init -q
  echo a > a.txt
  git add a.txt
  git commit -q -m source
  echo more >> a.txt
  read -r TMUX TMUX_PANE < "$T/hand"
  export TMUX TMUX_PANE
  printf 'Done: x\nIn progress: y\nNext: z\n' > "$T/stdin"
  from_stdin() { ra --handoff worker "." -- --model haiku < "$T/stdin"; }
  step handoff from_stdin
}
