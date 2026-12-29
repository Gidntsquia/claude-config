# Shared by the run-agent tests.
#
# Each test gets a folder of its own, "$T" (short, under /tmp: a tmux socket path has a length limit), holding
# the job store, a git repo, sibling folders, fake agents and every tmux socket (TMUX_TMPDIR). A file whose setup_file
# calls ra_file_tree makes the folder's tree once and each test copies it; what the tests left behind is looked for
# once, in ra_file_tree_end. The caller's
# claude, tmux and run-agent variables are removed, so a test run from inside an agent session behaves like one
# run from a plain shell, and no tmux command can reach the server of the person running the suite.
# shellcheck disable=SC2034  # SHOWN, S and others are read by the test files
RA_SRC="$REPO/skills/run-agent/scripts"
RA_FIX="$REPO/test/fixtures/run-agent"

# ra_file_tree (in setup_file): the top folder of this file's tests, and in it the tree each test copies
ra_file_tree() {
  on_windows && return 0
  RA_TOP="$(mktemp -d /tmp/ra.XXXXXX)" || return 1
  RA_TOP="$(cd "$RA_TOP" && pwd -P)" || return 1
  export RA_TOP
  ra_tree "$RA_TOP/tree"
}
# ra_file_tree_end (in teardown_file): what any test of the file left running ends, and the top folder goes
ra_file_tree_end() {
  [ -n "${RA_TOP:-}" ] && [ -d "$RA_TOP" ] || return 0
  T="$RA_TOP"
  unset RA_TOP
  ra_teardown
}

ra_setup() {
  local v top="${RA_TOP:-}"
  if on_windows; then skip "run-agent needs tmux, which Windows Git Bash lacks"; fi
  # shellcheck disable=SC2086  # the names of the variables, apart
  unset ${!CLAUDE*} ${!TMUX*} ${!ANTHROPIC*} ${!RUN_AGENT_*}
  temp_home
  # the config every start marks its folder trusted in (trust.py); without one each start says `trust not saved`
  printf '{}\n' > "$TEST_HOME/.claude.json"
  if [ -n "$top" ]; then
    T="$top/$BATS_TEST_NUMBER"
    cp -R "$top/tree" "$T" || return 1
  else
    T="$(mktemp -d /tmp/ra.XXXXXX)" || return 1
    T="$(cd "$T" && pwd -P)" || return 1
    ra_tree "$T" || return 1
  fi
  S="$RA_SRC/run-agent.sh"
  SOCK="run-agent-test-$$-$BATS_TEST_NUMBER"
  export RUN_AGENT_TEST=1 RUN_AGENT_TEST_DIR="$T" RUN_AGENT_HOME="$T/home" TMUX_TMPDIR="$T"
  export RUN_AGENT_HUMAN=1 SHELL=/bin/sh TERM=xterm-256color
  # the runner's waits for claude to show (1 s between looks, 2 s once seen), cut for the tests
  export RUN_AGENT_POLL_S=0.1 RUN_AGENT_CONFIRM_S=0.2
  # no __pycache__ in the scripts folder: compiled modules go to one cache of this run (temp_home does so on macOS)
  export PYTHONPYCACHEPREFIX="${PYTHONPYCACHEPREFIX:-$BATS_RUN_TMPDIR/pycache}"
  git_identity
  export RUN_AGENT_AGENTS_DIR="$T/agents"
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
  mkdir -p "$T/repo/sub" "$T/sibling" "$T/my project" "$T/bin" "$T/agents" "$T/path"
  if on_mac && v="$(command -v tmux)"; then ln -s "$v" "$T/path/tmux"; fi
  for a in worker:sonnet planner:fable evaluator:opus helper:opus; do
    printf -- '---\nmodel: %s\n---\n' "${a#*:}" > "$T/agents/${a%:*}.md"
  done
  # No test reaches a real claude: this one fails loudly. A test that needs a fake puts its own in "$T/bin".
  ln -s "$FIX/stand-ins/stub-claude" "$T/path/claude" # a link: a newly written executable starts slowly on macOS
  git -C "$T/repo" init -q
}

# ra_teardown: what this test started ends, and its folder goes. Under a file's top folder (ra_file_tree) only its
# runners and tmux sessions end here: the look through every process for the rest, and the removal, come once for the
# file (ra_file_tree_end).
ra_teardown() {
  [ -n "${T:-}" ] && [ -d "$T" ] || return 0
  cd / || return 1
  ra_kill_runners
  ra_end_tmux
  [ -z "${RA_TOP:-}" ] || return 0
  ra_kill_the_rest
  rm -rf "$T" 2> /dev/null || rm -rf "$T" # a killed process may have written into it once more
  return 0
}

# every runner any job store under "$T" names: each leads its own process group, with its sleep in it
ra_kill_runners() {
  local pid
  for pid in $(ra_runner_pids); do
    case "$(ps -p "$pid" -o command= 2> /dev/null)" in
      *runner.sh*) kill -9 -- "-$pid" 2> /dev/null || kill -9 "$pid" 2> /dev/null ;;
    esac
  done
}

ra_runner_pids() {
  cat "$T/runners" "$T"/*/runners 2> /dev/null
  find "$T" \( -path '*/jobs/*.json' -o -path '*/done/*.json' \) -type f -exec sed -nE 's/^ "pid": ([0-9]+).*/\1/p' {} + 2> /dev/null
}

# the sessions on the file's shared server but its keeper, and every server whose socket is under "$T"
ra_end_tmux() {
  local id name socket
  command -v tmux > /dev/null 2>&1 || return 0
  if [ -n "${RA_FILE_SOCK:-}" ]; then
    while read -r id name; do
      [ "$name" = keeper ] || tmux -S "$RA_FILE_SOCK" kill-session -t "$id" > /dev/null 2>&1
    done < <(tmux -S "$RA_FILE_SOCK" list-sessions -F '#{session_id} #{session_name}' 2> /dev/null)
  fi
  while IFS= read -r socket; do
    tmux -S "$socket" kill-server > /dev/null 2>&1
  done < <(find "$T" -type s 2> /dev/null)
}

# Processes with "$T" in their command, and those working in it: a runner killed on its own (the revive and pane-gone
# cases do that) leaves a sleep that names no folder.
ra_kill_the_rest() {
  local pid command
  while read -r pid command; do
    case "$command" in *"$T/"*) [ "$pid" = "$$" ] || kill -9 "$pid" 2> /dev/null ;; esac
  done < <(ps -A -o pid=,command= 2> /dev/null)
  for pid in $(ra_inside "$T"); do
    kill -9 "$pid" 2> /dev/null
  done
}

# ra_inside <folder>: pids of processes whose working directory is inside the folder, this shell's own excluded.
ra_inside() {
  local dir p
  dir="$(cd "$1" && pwd -P)" || return 0
  if [ -d /proc/self ]; then
    # one find for the whole table: a readlink per process is slow
    find /proc -maxdepth 2 -name cwd \( -lname "$dir" -o -lname "$dir/*" \) 2> /dev/null | while IFS=/ read -r _ _ p _; do
      [ "$p" = "$$" ] || echo "$p"
    done
  else
    lsof -a -c '/^sleep$/' -d cwd -Fpn 2> /dev/null | D="$dir/" awk '/^p/ { p = substr($0, 2) } /^n/ && index(substr($0, 2) "/", ENVIRON["D"]) == 1 { print p }'
  fi
}

# Anything run-agent starts may leave a runner or a tmux server behind: no bats descriptor goes with it.
ra() { without_bats_fds "$S" "$@"; }

# ---- clock, usage API, parse ----------------------------------------------------------------------------------
# BSD wc pads its count with spaces, GNU does not
wc() { command wc "$@" | tr -d ' '; }

# Frozen clock 2026-10-22 18:00 ET; a fake usage API with the window resetting at 8:20 PM ET.
ra_clock() {
  export RUN_AGENT_TZ=America/New_York RUN_AGENT_TEST_PID=$$
  RUN_AGENT_NOW=1792706400 # ep '2026-10-22 18:00'
  export RUN_AGENT_NOW RUN_AGENT_USAGE_FILE="$T/usage.json"
  printf '{"five_hour":{"utilization":29.0,"resets_at":"2026-10-23T00:20:00.251269+00:00"}}' > "$T/usage.json"
}

# ---- tmux ------------------------------------------------------------------------------------------------------
need_tmux() { command -v tmux > /dev/null 2>&1 || fail "tmux is missing"; }

# TM: tmux on the test's server: the file's shared one (ra_file_server), else one of the test's own.
TM() {
  if [ -n "${RA_FILE_SOCK:-}" ]; then
    without_bats_fds tmux -S "$RA_FILE_SOCK" "$@"
  else
    without_bats_fds tmux -L "$SOCK" "$@"
  fi
}

# ---- one tmux server per test file ------------------------------------------------------------------------------
# ra_file_server (in setup_file): one server for the whole file, held open by a session `keeper`. Each test still
# gets its own session `t`, its own folders and its own environment (ra_server), and ra_teardown ends every session
# but the keeper.
# The socket is named run-agent-test-*, the name run-agent's test mode lets a test change panes on.
ra_file_server() {
  on_windows && return 0
  command -v tmux > /dev/null 2>&1 || return 0
  RA_FILE_DIR="$(mktemp -d /tmp/raf.XXXXXX)" || return 1
  RA_FILE_DIR="$(cd "$RA_FILE_DIR" && pwd -P)" || return 1
  RA_FILE_SOCK="$RA_FILE_DIR/run-agent-test-file"
  export RA_FILE_DIR RA_FILE_SOCK
  without_bats_fds env -i PATH="$PATH" HOME="$RA_FILE_DIR" TERM=xterm-256color "$(command -v tmux)" -S "$RA_FILE_SOCK" -f /dev/null \
    new-session -d -s keeper -c "$RA_FILE_DIR" 'exec tail -f /dev/null' > /dev/null 2>&1 || return 1
}
ra_file_server_stop() {
  [ -n "${RA_FILE_SOCK:-}" ] || return 0
  without_bats_fds tmux -S "$RA_FILE_SOCK" kill-server > /dev/null 2>&1
  rm -rf "$RA_FILE_DIR"
  return 0
}
# ra_env_sync: the shared server's environment becomes this test's (what a server started by the test would hold),
# and its default shell the test's.
ra_env_sync() { without_bats_fds python3 "$RA_FIX/envsync.py" "$RA_FILE_SOCK" "$T"; }

# ---- scheduling in a private tmux server ------------------------------------------------------------------------
SHOWN='claude --agent worker "." --model fable --name "worker: repo (fable)"'
# Real clock, a fake claude that records its start, and one tmux session "t" running a plain shell in repo/sub.
ra_tmux_setup() {
  need_tmux
  cp "$RA_FIX/claude-record" "$T/bin/claude"
  cp "$RA_FIX/sh-norc" "$T/bin/sh-norc"
  export RA_OUT="$T/claude.out" RUN_AGENT_TZ=America/New_York RUN_AGENT_USAGE_FILE="$T/usage.json" RUN_AGENT_TEST_PID=$$
  export RUN_AGENT_NO_RETRY=1
  LOG="$RUN_AGENT_HOME/jobs.log"
  mkdir -p "$RUN_AGENT_HOME"
  usage_at $(($(date +%s) + 7200))
  # The server carries the fake PATH and RA_OUT, so panes respawned by the detached runner see them too.
  PANE_ENV="env PATH='$T/bin:$PATH' SHELL='$T/bin/sh-norc' RA_OUT='$RA_OUT' RUN_AGENT_HOME='$RUN_AGENT_HOME'"
  PANE_ENV="$PANE_ENV RUN_AGENT_USAGE_FILE='$RUN_AGENT_USAGE_FILE' RUN_AGENT_TZ=America/New_York"
  ra_server
}
ra_server() {
  if [ -n "${RA_FILE_SOCK:-}" ]; then ra_env_sync || return 1; fi
  PATH="$T/bin:$PATH" SHELL="$T/bin/sh-norc" TMUX="" TM -f /dev/null new-session -d -s t -c "$T/repo" \
    "$PANE_ENV bash --norc --noprofile" > /dev/null 2>&1 || return 1
  ra_ready t
}
# A session is named "=<name>:", in full: a bare "t" is also the start of "tmux", the name a window has for its first
# half second, and that window wins over the session t.
ra_prompt() { TM capture-pane -p -t "=$1:" | grep -q '\$ *$'; }
ra_ready() { wait_until 15 ra_prompt "$1" || fail "no shell prompt in pane $1"; }
# keys <command line>: type it into session $TARGET (default: t) and press Enter
keys() { TM send-keys -t "=${TARGET:-t}:" "$1" Enter; }
# usage_at <epoch>: the fake usage API now reports that reset time
usage_at() {
  local at
  at="$(date -u -d "@$1" +%Y-%m-%dT%H:%M:%S 2> /dev/null || date -u -r "$1" +%Y-%m-%dT%H:%M:%S)"
  printf '{"five_hour": {"utilization": 1.0, "resets_at": "%s+00:00"}}\n' "$at" > "$RUN_AGENT_USAGE_FILE"
}
jget() { python3 "$RA_SRC/jobs.py" get "$1" "$2"; }
ra_asleep_now() { grep -qE '^ "pid": [1-9]' "$RUN_AGENT_HOME/jobs/$1.json"; }
# ra_asleep <id>: wait until the job's runner pid is recorded
ra_asleep() { wait_until 15 ra_asleep_now "$1" || fail "job $1 has no runner"; }
# logged <seconds> <regex>: wait for a jobs.log line
logged() {
  wait_until "$1" grep -q -- "$2" "$LOG" || fail "jobs.log has no: $2" "$(cat "$LOG" "$RUN_AGENT_HOME"/logs/*.log 2>&1)"
}
