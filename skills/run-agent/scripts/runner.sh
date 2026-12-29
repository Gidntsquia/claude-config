#!/usr/bin/env bash
# runner.sh <job id>: start a scheduled run at its time. The process asleep behind the job (start_runner in
# scheduled.sh) becomes this one then, so a job gets the code as it is at its time.
#
# The time was fixed when the job was made: the usage window is not asked about again here. A pane that is gone gives a
# new window in the recorded session, a server that is gone a new session; an agent's job (from_agent) opens neither
# and waits for a person's next run-agent call on that server. The outcome goes to jobs.log.
set -uo pipefail

HERE="$(cd "${0%/*}" && pwd)" # started by its full path (start_runner)
# shellcheck source=skills/run-agent/scripts/common.sh
. "$HERE/common.sh"
LATE_S=60       # later than this is `fired late`
TOO_LATE_S=3600 # later than this is skipped
START_WAIT_S=30 # how long claude may take to show up in the pane

finish() { job "done" "$id" "$1" "${2:-}" > /dev/null; }

# wrap_recorded: sets wrap, the command the pane gets: claude as the job recorded it, with the PATH, HOME and shell of
# the session that made it, so that a runner in a stripped environment starts it too (a job of an older version has
# none of these). Its exit status goes to $exit_file, and a shell stays in the pane.
wrap_recorded() {
  local script
  # $1 first line, $2 shell, $3 agent, $4 exit file, $5 claude, $6 PATH, $7 HOME, then claude's arguments
  # shellcheck disable=SC2016
  script='printf "%s\n" "$1"; export SHELL="$2"; [ -n "$6" ] && export PATH="$6"; [ -n "$7" ] && export HOME="$7"
bin="${5:-claude}"
if ! command -v "$bin" >/dev/null 2>&1; then printf "%s: command not found\n" "$bin" >&2; echo 127 > "$4"; exec "$2"; fi
'"$WORKER_ENV_SH"'
sched=(); [ "$3" = worker ] && sched=(--settings "{\"permissions\":{\"denyInsteadOfPrompting\":true}}")
RUN_AGENT_SCHEDULED=1 RUN_AGENT_FROM="$3" "${w[@]}" "$bin" "${sched[@]}" "${@:8}"; echo $? > "$4"; exec "$2"'
  wrap=(bash -c "$script" run-agent "scheduled run #$id fired at $(fmt "$(exec date +%s)"): $shown"
    "${env_SHELL:-${SHELL:-bash}}" "$agent" "$exit_file" "$claude_bin" "$env_PATH" "$env_HOME" "${cmd[@]:1}")
}

# open_pane: start it where the job says; sets new, the pane it runs in, and where, what the log says of a new one
open_pane() {
  local name="$agent: $folder" socket_path="${socket:-${TMUX:-}}"
  socket_path="${socket_path%%,*}"
  if [ -n "$pane" ] && "${TM[@]}" display -p -t "$pane" '#{pane_id}' > /dev/null 2>&1; then
    if [ -n "$target" ] && [ "$from_agent" != 1 ]; then
      where="in new window"
      new=$(RA_SOCKET="$socket" bash "$HERE/run-agent.sh" --open window "$pane" "$cwd" "$name" "${wrap[@]}") && return 0
    else
      where="" new="$pane"
      tm_guard respawn-pane "$socket_path"
      "${TM[@]}" respawn-pane -k -t "$pane" -c "$cwd" "${wrap[@]}" && return 0
    fi
  fi
  if [ "$from_agent" = 1 ]; then
    job set "$id" waiting 1
    job setpid "$id" 0
    job log "$id" "waiting: no pane" > /dev/null
    exit 0
  fi
  if [ -n "$session" ] && "${TM[@]}" has-session -t "=$session" 2> /dev/null; then
    where="in new window"
    tm_guard new-window "$socket_path"
    new=$("${TM[@]}" new-window -t "=$session" -n "$name" -c "$cwd" -P -F '#{pane_id}' "${wrap[@]}") && return 0
  fi
  where="in new session"
  name="${name//:/}" # tmux takes no `:` and no `.` in a session's name
  tm_guard new-session "$socket_path"
  new=$("${TM[@]}" new-session -d -s "${name//./_}" -c "$cwd" -P -F '#{pane_id}' "${wrap[@]}")
}

claude_runs() { python3 "$HERE/proc.py" claude-under "$(exec "${TM[@]}" display -p -t "$new" '#{pane_pid}')"; }

# started: wait for claude in the new pane. A claude that cannot start is a process for a moment first: once seen it
# has to be there RUN_AGENT_CONFIRM_S later too, or have ended with 0. Exit 1 when it did not start, reason says why.
started() {
  local seen="" status end=$((SECONDS + START_WAIT_S))
  reason="no claude process after $START_WAIT_S s"
  while [ "$SECONDS" -lt "$end" ]; do
    if [ -s "$exit_file" ]; then # -s: the file is there a moment before its text
      status=$(cat "$exit_file")
      reason="exit $status"
      [ "$status" = 0 ]
      return
    fi
    [ -z "$seen" ] || return 0
    if claude_runs; then
      seen=1
      sleep "${RUN_AGENT_CONFIRM_S:-2}"
    else
      sleep "${RUN_AGENT_POLL_S:-1}"
    fi
  done
  [ -n "$seen" ]
}

# first_error: the pane's first line under the one the wrapper printed
first_error() { "${TM[@]}" capture-pane -p -J -t "$new" | sed 1d | grep -v '^$' | head -n 1; }

main() {
  local id="$1" exit_file="$STATE/logs/$1.exit" late outcome=fired due="" error
  local run_at source socket pane session cwd agent folder shown target from_agent claude_bin env_PATH env_HOME env_SHELL
  local cmd TM wrap new where reason
  store_guard
  read_job --pid "$$" "$id" run_at source socket pane session cwd agent folder shown target from_agent claude_bin \
    env.PATH env.HOME env.SHELL
  [ ! -e "$exit_file" ] || rm -f "$exit_file"
  late=$(($(exec date +%s) - run_at))
  if [ "$late" -gt "$TOO_LATE_S" ]; then
    finish skipped "woke $((late / 60)) min late (was due $(fmt "$run_at"))"
    return 0
  fi
  [ "$late" -le "$LATE_S" ] || outcome="fired late"
  [ -z "$source" ] || due="due $(fmt "$run_at" "%-I:%M:%S %p") $source, woke ${late} s after"

  tmux_on "$socket"
  wrap_recorded
  [ -z "$cwd" ] || HOME="${env_HOME:-$HOME}" trust_dir "$cwd" # claude reads the ~/.claude.json of the recorded HOME
  if ! open_pane; then
    finish failed "tmux could not start the command"
    return 1
  fi
  if ! started; then
    error=$(first_error)
    finish "failed: claude did not start" "${error:-$reason}${where:+, $where}"
    return 1
  fi
  finish "$outcome${where:+ $where}" "$due"
}

# in braces: bash has then read the whole file before it runs any of it, and an edit meanwhile changes nothing
{
  main "$@"
  exit $?
}
