#!/usr/bin/env bash
# runner.sh <job id>: fires a scheduled /run-agent run. It is exec'd at fire time by the sleeping loop that
# run-agent.sh starts (start_runner: a fixed 5-line `bash -c` that sleeps to run_at, then `exec`s this file), so
# editing or committing this file never changes a pending job until it fires, and a job picks up fixes at fire
# time. Everything below is one function called inside braces, so bash reads the whole file before running it.
# Fires at the job's stored run_at and nothing else: the time was fixed when the job was scheduled, so the usage
# API is not asked again here, the run never waits past run_at and is never skipped because the window moved.
# Respawns the recorded pane into the recorded claude command. Woke late: < 1 h late fires at once (jobs.log `fired late`),
# later is skipped. Target split/window (human-made jobs): a brand-new tmux window; pane gone -> a new window in
# the recorded session; server gone -> a new detached session. A job made from an agent session (from_agent)
# only ever respawns its own pane: pane gone -> jobs.log `waiting: no pane`, the job stays pending and fires
# when a human run-agent call next sees that tmux server. Outcome -> ~/.claude/run-agent/jobs.log.
# The claude command runs as the job recorded it: the absolute binary (claude_bin) with the PATH, HOME and SHELL of
# the session that scheduled it (env), so a runner living in a stripped environment still starts claude; a job
# without these fields (older versions) runs `claude` from the runner's PATH as before. After tmux accepts the
# launch the runner waits up to 30 s for a `claude` process under the pane; none (the wrapper's exit marker shows
# claude ended non-zero, or the binary is missing) -> jobs.log `failed: claude did not start (<first error line>)`,
# the error stays on screen in the pane.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
# a stripped environment (cron, launchd, env -i) has no Homebrew on PATH, and that is where tmux lives on a Mac
command -v tmux >/dev/null 2>&1 || export PATH="${PATH:-/usr/bin:/bin}:/opt/homebrew/bin:/usr/local/bin"
J="$HERE/jobs.py"

# inside <path> <dir>: links resolved, <path> is <dir> or under it, whether or not it exists (BSD realpath has no -m)
real() {  # the nearest folder that exists, as it really is, and the rest of the path behind it
  local d="$1" rest=""
  until [ -d "$d" ]; do
    case "$d" in */*) rest="/${d##*/}$rest"; d="${d%/*}"; d="${d:-/}" ;; *) rest="/$d$rest"; d=. ;; esac
  done
  d="$(cd -P "$d" && pwd -P)"; printf '%s\n' "${d%/}$rest"
}
inside() { local p d; p="$(real "$1")"; d="$(real "$2")"; case "$p/" in "${d%/}"/*) return 0 ;; *) return 1 ;; esac; }
# US Eastern with its clock changes, spelled so that a system without zone names reads it too
EASTERN="EST5EDT,M3.2.0,M11.1.0"
# fmt <epoch> [format]: the time as parse.py's fmt_et shows it, 8:20 PM ET (GNU date reads -d @<epoch>, BSD date -r)
fmt() {
  local t
  t="$(export TZ="${RUN_AGENT_TZ:-$EASTERN}" LC_ALL=C; f="+${2:-%I:%M %p}"
    date -d "@$1" "$f" 2>/dev/null || date -r "$1" "$f")"
  echo "${t#0} ET"
}
# Test mode (RUN_AGENT_TEST=1, exported by test.sh; same two functions as run-agent.sh). tm_guard <subcommand> <socket>: a tmux command that changes
# panes runs only on the test's own servers (socket named run-agent-test-*, or under $RUN_AGENT_TEST_DIR); on any
# other socket, the default server included, it is not run: one line on stderr, exit 2. Without the flag: no-op.
tm_guard() {
  [ "${RUN_AGENT_TEST:-}" = 1 ] || return 0
  local s="$2" d="${RUN_AGENT_TEST_DIR:-}"
  if [ -n "$s" ]; then
    case "${s##*/}" in run-agent-test|run-agent-test-*) return 0 ;; esac
    [ -n "$d" ] && inside "$s" "$d" && return 0
  fi
  echo "test mode: refusing tmux $1 on ${s:-default server}" >&2
  exit 2
}
# store_guard: in test mode the job store must be a scratch one: RUN_AGENT_HOME set and outside ~/.claude.
store_guard() {
  [ "${RUN_AGENT_TEST:-}" = 1 ] || return 0
  [ -n "${RUN_AGENT_HOME:-}" ] && ! inside "$RUN_AGENT_HOME" "$HOME/.claude" && return 0
  echo "test mode: refusing the real job store" >&2
  exit 2
}

main() {
  local id="$1"
  store_guard
  now() { date +%s; }
  log() { python3 "$J" done "$id" "$1" "${2:-}" >/dev/null; }

  local run_at source socket pane session cwd agent folder shown target from_agent
  local claude_bin env_path env_home env_shell state_dir cmd=()
  # one start of jobs.py records this pid and reads the job; no mapfile: macOS ships bash 3.2
  { for _w in run_at source socket pane session cwd agent folder shown target from_agent claude_bin env_path env_home env_shell; do
      IFS= read -r -d '' "${_w?}"
    done
    while IFS= read -r -d '' _w; do cmd+=("$_w"); done; } < <(python3 "$J" fields --pid "$$" "$id" run_at source socket pane session cwd agent folder shown target from_agent claude_bin env.PATH env.HOME env.SHELL argv)
  state_dir="${RUN_AGENT_HOME:-$HOME/.claude/run-agent}"
  [ -n "$env_shell" ] || env_shell="${SHELL:-bash}"
  rm -f "$state_dir/logs/$id.exit"

  wait_until() {  # sleep until epoch $1; never a negative sleep
    local t
    while :; do
      t=$(( $1 - $(now) ))
      [ "$t" -le 0 ] && return
      sleep "$t"
    done
  }
  wait_until "$run_at"
  local late=$(( $(now) - run_at )) outcome=fired
  if [ "$late" -gt 3600 ]; then
    log skipped "woke $((late / 60)) min late (was due $(fmt "$run_at"))"; exit 0
  fi
  [ "$late" -gt 60 ] && outcome="fired late"

  # a job that recorded where its time came from (after window: live | assumed) logs its due time to the second
  local due=""
  [ -n "$source" ] && due="due $(fmt "$run_at" "%I:%M:%S %p") $source, woke ${late} s after"

  local first TM wrap sname
  first="scheduled run #$id fired at $(fmt "$(now)"): $shown"
  TM=(tmux); [ -n "$socket" ] && TM=(tmux -S "$socket")
  local gsock="$socket"; [ -n "$gsock" ] || gsock="${TMUX:-}"; gsock="${gsock%%,*}"   # the server tmux will reach
  # $1 banner, $2 shell, $3 agent, $4 exit marker, $5 claude binary ("" = `claude` from PATH), $6 PATH, $7 HOME,
  # then the recorded claude arguments. The marker file carries claude's exit status (127 = not found).
  wrap=(bash -c 'printf "%s\n" "$1"; export SHELL="$2"; [ -n "$6" ] && export PATH="$6"; [ -n "$7" ] && export HOME="$7"
bin="${5:-claude}"
if ! command -v "$bin" >/dev/null 2>&1; then printf "%s: command not found\n" "$bin" >&2; echo 127 > "$4"; exec "$2"; fi
w=(); [ "$3" = worker ] && w=(env CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1)   # usage-guard R15, see run-agent.sh WORKER_ENV
RUN_AGENT_FROM="$3" "${w[@]}" "$bin" "${@:8}"; echo $? > "$4"; exec "$2"' run-agent "$first" "$env_shell" "$agent" \
    "$state_dir/logs/$id.exit" "$claude_bin" "$env_path" "$env_home" "${cmd[@]:1}")

  # started <pane>: after tmux took the launch, wait up to 30 s for claude under that pane. Logs the outcome.
  started() {
    local p="$1" where="$2" rc err found= end=$((SECONDS + 30))
    # A claude that cannot start is a process for a moment first: once seen, it has to be there 2 s later too,
    # or have ended with 0, before the run counts as fired. The two waits are RUN_AGENT_POLL_S (between looks,
    # 1 s) and RUN_AGENT_CONFIRM_S (after claude is seen, 2 s); the tests set shorter ones.
    while [ "$SECONDS" -lt "$end" ]; do
      if [ -s "$state_dir/logs/$id.exit" ]; then   # -s: the file is there a moment before its text
        rc=$(cat "$state_dir/logs/$id.exit"); [ "$rc" = 0 ] && break
        err=$("${TM[@]}" capture-pane -p -J -t "$p" 2>/dev/null | sed '1d' | grep -v '^$' | head -n1)
        log "failed: claude did not start" "${err:-exit $rc}${where:+, $where}"; return 1
      fi
      [ -n "$found" ] && break
      if python3 "$HERE/proc.py" claude-under "$("${TM[@]}" display -p -t "$p" '#{pane_pid}' 2>/dev/null)"
      then found=1; sleep "${RUN_AGENT_CONFIRM_S:-2}"; continue; fi
      sleep "${RUN_AGENT_POLL_S:-1}"
    done
    if [ -z "$found" ] && [ ! -s "$state_dir/logs/$id.exit" ]; then
      err=$("${TM[@]}" capture-pane -p -J -t "$p" 2>/dev/null | sed '1d' | grep -v '^$' | head -n1)
      log "failed: claude did not start" "${err:-no claude process after 30 s}${where:+, $where}"; return 1
    fi
    log "$outcome${where:+ $where}" "$due"; return 0
  }

  # every start below runs in $cwd: mark it trusted first, so claude never waits at the trust dialog (trust.py,
  # with the HOME the job recorded, whose ~/.claude.json claude reads)
  [ -n "$cwd" ] && { HOME="${env_home:-$HOME}" python3 "$HERE/trust.py" "$cwd" || true; }
  if [ -n "$pane" ] && "${TM[@]}" display -p -t "$pane" '#{pane_id}' >/dev/null 2>&1; then
    if [ -n "$target" ] && [ "$from_agent" != 1 ]; then
      # split/window: a brand-new window after the recorded pane's window; the recorded pane is left alone.
      local newp
      if newp=$(RA_SOCKET="$socket" bash "$HERE/run-agent.sh" --open window "$pane" "$cwd" "$agent: $folder" "${wrap[@]}"); then
        started "$newp" "in new window"; exit $?
      fi
    elif tm_guard respawn-pane "$gsock"; "${TM[@]}" respawn-pane -k -t "$pane" -c "$cwd" "${wrap[@]}"; then
      started "$pane" ""; exit $?
    fi
  fi
  if [ "$from_agent" = 1 ]; then
    # an agent's job never opens a window or session: wait for a human run-agent call on this server
    python3 "$J" set "$id" waiting 1 >/dev/null; python3 "$J" setpid "$id" 0 >/dev/null
    python3 "$J" log "$id" "waiting: no pane" >/dev/null; exit 0
  fi
  sname="$agent: $folder"
  if [ -n "$session" ] && "${TM[@]}" has-session -t "=$session" 2>/dev/null; then
    local newp
    tm_guard new-window "$gsock"
    if newp=$("${TM[@]}" new-window -t "=$session" -n "$sname" -c "$cwd" -P -F '#{pane_id}' "${wrap[@]}"); then started "$newp" "in new window"; exit $?; fi
  fi
  # tmux disallows ':' and '.' in session names
  sname="${sname//:/}"; sname="${sname//./_}"
  tm_guard new-session "$gsock"
  if newp=$("${TM[@]}" new-session -d -s "$sname" -c "$cwd" -P -F '#{pane_id}' "${wrap[@]}"); then started "$newp" "in new session"; exit $?; fi
  log failed "tmux could not start the command"
  exit 1
}

{ main "$@"; exit $?; }
