# shellcheck shell=bash
# What run-agent.sh and runner.sh share. The file that sources it has set HERE, the folder of these scripts.
# shellcheck disable=SC2034 # what is set here is read by the files that source this one

# a stripped environment (cron, launchd, env -i) has no Homebrew on PATH, and that is where tmux lives on a Mac
command -v tmux > /dev/null 2>&1 || export PATH="${PATH:-/usr/bin:/bin}:/opt/homebrew/bin:/usr/local/bin"

STATE="${RUN_AGENT_HOME:-$HOME/.claude/run-agent}"
# US Eastern with its clock changes, spelled so that a system without zone names reads it too
EASTERN="EST5EDT,M3.2.0,M11.1.0"

# A worker's subagents are capped whatever the worker asks for (rule R15 in hooks/usage-guard/README.md): Sonnet, three
# at a time, none of their own. It holds for that claude process, not for the shell its pane keeps afterwards.
# CLAUDE_CODE_SUBAGENT_MODEL_FORCE is left out on purpose: under it a model set on the Agent call is ignored, and the
# guard hook sets one on every worker subagent call (sonnet; opus for report-writer).
WORKER_ENV="CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1"
# for the `bash -c` wrapper around claude, whose $3 is the agent: the words to put before the command
# shellcheck disable=SC2016
WORKER_ENV_SH='w=(); [ "$3" = worker ] && w=(env '"$WORKER_ENV"');'

# real <path>: sets REAL, its nearest folder that exists, links resolved, and the rest of the path behind it (BSD realpath has no -m)
real() {
  local dir="$1" rest=""
  until [ -d "$dir" ]; do
    case "$dir" in
      */*)
        rest="/${dir##*/}$rest"
        dir="${dir%/*}"
        dir="${dir:-/}"
        ;;
      *)
        rest="/$dir$rest"
        dir=.
        ;;
    esac
  done
  # cd and back, no subshell; a folder that cannot be entered stays as it was given
  local from="$PWD"
  if cd -P "$dir" 2> /dev/null; then
    dir="$PWD"
    cd "$from" || return 1
  fi
  REAL="${dir%/}$rest"
}

# fmt's date: the system's own on a Mac, where one from Homebrew may stand before it
case "${OSTYPE:-}" in darwin*) MAC_DATE=/bin/date ;; *) MAC_DATE="" ;; esac

# inside <path> <dir>: <path> is <dir> or under it, whether or not it exists
inside() {
  local path dir
  real "$1"
  path="$REAL"
  real "$2"
  dir="$REAL"
  case "$path/" in
    "${dir%/}"/*) return 0 ;;
    *) return 1 ;;
  esac
}

# fmt <epoch> [format]: 8:20 PM ET. Only as $(fmt ...): it becomes the date program, one process a time shown.
fmt() {
  local format="+${2:-%-I:%M %p} ET"
  export TZ="${RUN_AGENT_TZ:-$EASTERN}" LC_ALL=C
  [ -z "$MAC_DATE" ] || exec "$MAC_DATE" -r "$1" "$format"
  exec date -d "@$1" "$format"
}

# Test mode (RUN_AGENT_TEST=1). tm_guard <tmux command> <socket>: a command that changes panes runs only on the test's
# own servers (a socket named run-agent-test-*, or under $RUN_AGENT_TEST_DIR); on any other this exits 2.
tm_guard() {
  [ "${RUN_AGENT_TEST:-}" = 1 ] || return 0
  local socket="$2" dir="${RUN_AGENT_TEST_DIR:-}"
  if [ -n "$socket" ]; then
    case "${socket##*/}" in
      run-agent-test | run-agent-test-*) return 0 ;;
    esac
    [ -n "$dir" ] && inside "$socket" "$dir" && return 0
  fi
  echo "test mode: refusing tmux $1 on ${socket:-default server}" >&2
  exit 2
}

# store_guard: in test mode the job store must be a scratch one, RUN_AGENT_HOME set and outside ~/.claude
store_guard() {
  [ "${RUN_AGENT_TEST:-}" = 1 ] || return 0
  [ "${guarded:-}" != "${RUN_AGENT_HOME:-} $HOME" ] || return 0 # looked at already in this shell
  [ -n "${RUN_AGENT_HOME:-}" ] && ! inside "$RUN_AGENT_HOME" "$HOME/.claude" && guarded="$RUN_AGENT_HOME $HOME" && return 0
  echo "test mode: refusing the real job store" >&2
  exit 2
}

job() { python3 "$HERE/jobs.py" "$@"; }

# read_job [--pid <pid>] <id> <key>...: sets one variable for each key (`env.PATH` sets env_PATH) and cmd, the claude
# command; --pid records the runner's pid first. One python start; no mapfile, as macOS ships bash 3.2.
read_job() {
  local pid=() id key word
  if [ "$1" = --pid ]; then
    pid=(--pid "$2")
    shift 2
  fi
  id="$1"
  shift
  cmd=()
  {
    for key in "$@"; do IFS= read -r -d '' "${key//./_}"; done
    while IFS= read -r -d '' word; do cmd+=("$word"); done
  } < <(exec python3 "$HERE/jobs.py" fields ${pid[@]+"${pid[@]}"} "$id" "$@" argv)
}

# tmux_on <socket>: sets TM, the tmux command for the server on that socket ("" = the default one)
tmux_on() {
  TM=(tmux)
  [ -z "$1" ] || TM=(tmux -S "$1")
}

# trust_dir <dir>: mark it trusted, so the new session never waits at the trust dialog. trust.py says when it cannot,
# and the start goes on.
trust_dir() { python3 "$HERE/trust.py" "$1" >&2 || true; }
