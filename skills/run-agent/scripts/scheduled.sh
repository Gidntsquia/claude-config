# shellcheck shell=bash
# run-agent.sh: scheduled runs. Each is a file in ~/.claude/run-agent/jobs/ (job_store.py) and a process asleep until
# its time, which then becomes runner.sh.
# shellcheck disable=SC2154 # run-agent.sh reads the arguments and builds the command before these run

# start_runner <id> <run_at>: start that process and record its pid. It sleeps in a fixed `bash -c` loop and execs
# runner.sh only at its time, so an edit or a commit in this folder changes nothing for the jobs asleep. Its $0 is
# `runner.sh`, by which job_store.py knows it. Its output goes to logs/<id>.log, empty unless something went wrong.
start_runner() {
  store_guard
  [ -d "$STATE/logs" ] || mkdir -p "$STATE/logs"
  # a session of its own, so closing the pane or the terminal never reaches it; macOS has no setsid(1)
  local new_session=(setsid)
  command -v setsid > /dev/null 2>&1 ||
    new_session=(python3 -c 'import os, sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])')
  # shellcheck disable=SC2016
  local loop='id=$1; at=$2; runner=$3
while :; do t=$(( at - $(exec date +%s) )); [ "$t" -le 0 ] && break; sleep "$t"; done
exec bash "$runner" "$id"'
  "${new_session[@]}" nohup bash -c "$loop" runner.sh "$1" "$2" "$HERE/runner.sh" \
    >> "$STATE/logs/$1.log" 2>&1 < /dev/null 9>&- &
  local pid=$!
  disown # at once: a run already due can be over before the next line, and then there is no job to disown
  job setpid "$1" "$pid"
}

# revive: after a reboot or a WSL restart (run-agent-revive.service), a new runner for each job whose runner is gone.
# An overdue one is skipped. Another tmux server than the recorded one means the recorded pane id may now be someone
# else's pane, so it is cleared and the run opens a new window.
revive() {
  local line id state run_at socket server_pid cmd TM server stale=()
  store_guard
  mkdir -p "$STATE"
  if command -v flock > /dev/null 2>&1; then # two revives at once would start two runners for one job
    exec 9> "$STATE/revive.lock"
    flock -n 9 || return 0
  fi
  while IFS= read -r line; do stale+=("$line"); done < <(job stale)
  for line in ${stale[@]+"${stale[@]}"}; do
    IFS=$'\t' read -r id state <<< "$line"
    read_job "$id" run_at socket server_pid
    if [ "$state" = overdue ]; then
      job "done" "$id" skipped "was due $(fmt "$run_at"); its runner stopped" > /dev/null
      continue
    fi
    tmux_on "$socket"
    server=$("${TM[@]}" display -p '#{pid}' 2> /dev/null || true) # empty when that server is gone
    [ -n "$server_pid" ] && [ "$server_pid" = "$server" ] || job set "$id" pane ""
    start_runner "$id" "$run_at"
  done
}

# fire_waiting: a job an agent made, whose pane was gone at its time, waits for a person's call on the same tmux
# server. That call opens it in a new window.
fire_waiting() {
  local id cwd agent folder shown cmd wrap
  [ -n "${TMUX:-}" ] && [ -n "${TMUX_PANE:-}" ] || return 0
  grep -qs '"waiting"' "$STATE"/jobs/*.json || return 0 # mostly none waits: no python start to find that out
  find_caller
  [ -z "$caller" ] || return 0
  for id in $(exec python3 "$HERE/jobs.py" waiting "${TMUX%%,*}"); do
    read_job "$id" cwd agent folder shown
    if [ ! -d "$cwd" ]; then
      start_of "$PWD"
      cwd="$START"
    fi
    wrap_claude "scheduled run #$id fired at $(fmt "$(exec date +%s)") (was waiting: no pane): $shown" "$agent" "${cmd[@]}"
    if open_target window "$TMUX_PANE" "$cwd" "$agent: $folder" "${wrap[@]}" > /dev/null; then
      job "done" "$id" "fired in new window" "was waiting: no pane" > /dev/null
      echo "waiting job #$id started in a new window: $shown"
    fi
  done
}

# at_window_reset: the usage window's reset, asked for once and here: the runner never asks again. Moves run_at to it when
# it is later and sets source (live | assumed, "" when unknown). Never the cache or the session estimate: either can be early. No answer
# leaves a time the call brought alone: parse.py had asked for it.
at_window_reset() {
  IFS=$'\t' read -r reset source < <(exec python3 "$HERE/parse.py" --window-reset)
  if [ "$source" != live ] && [ "$run_at" -gt "$(exec date +%s)" ]; then
    reset="$run_at" source=""
  fi
  [ "$reset" -le "$run_at" ] || run_at="$reset"
}

# skip_after_until: ends here, with a line in jobs.log, when the reset comes after the run's `until`
skip_after_until() {
  local line
  [ -n "$until_at" ] && [ "$reset" -gt "$until_at" ] || return 0
  line="skipped: reset $(fmt "$reset") is after until $(fmt "$until_at")"
  echo "$line"
  job log - "$line" "" "$shown" > /dev/null
  exit 0
}

# schedule: save the run as a job and start its runner
schedule() {
  local reset="" source="" id typed socket="${TMUX:-}" session="" server_pid="" by_agent=0 claude_bin optional=()
  store_guard
  if [ "$need_tmux" = 1 ] && [ -z "${TMUX:-}" ]; then
    echo "not scheduled — not in tmux" >&2
    echo "Relaunch: not scheduled — not in tmux; $BY_HAND" >&2
    exit 1
  fi
  [ -n "$at_text" ] || at_text="at $(fmt "$run_at")"
  if [ "$window" = 1 ]; then
    at_window_reset
    skip_after_until
  fi
  if [ -n "$socket" ]; then
    socket="${socket%%,*}"
    IFS=' ' read -r server_pid session < <(exec tmux display -p '#{pid} #{session_name}') || true
  fi
  [ -z "$caller" ] || by_agent=1
  claude_bin=$(command -v claude) || claude_bin="$HOME/.local/bin/claude"
  # the words the time came from, as the job list shows them: at_shown is `8:20 PM ET (<words>, in 3h 12m)`
  typed="$at_text"
  if [ -n "$at_shown" ]; then
    typed="${at_shown#*(}"
    typed="${typed%, in *}"
  fi
  # an array: bash 3.2 (macOS) reads the command below with IFS=tab, where an unquoted ${x:+--flag "$x"} is one word
  [ -z "$until_at" ] || optional+=(--until "$until_at")
  [ -z "$source" ] || optional+=(--source "$source")
  IFS=$'\t' read -r id _ < <(
    exec python3 "$HERE/jobs.py" write --run-at "$run_at" --at-text "$typed" --window "$window" ${optional[@]+"${optional[@]}"} \
      --cwd "$start" --target "$target" --pane "${TMUX_PANE:-}" --session "$session" --socket "$socket" \
      --server-pid "$server_pid" --from-agent "$by_agent" \
      --shown "$shown" --agent "$agent" --folder "$folder" \
      --claude-bin "$claude_bin" \
      --path "${PATH:-}" --home "$HOME" --shell "${SHELL:-bash}" --model-default "$model_default" -- "${cmd[@]}"
  )
  start_runner "$id" "$run_at"
  [ -n "$at_shown" ] || at_shown="$(fmt "$run_at")${source:+ $source} ($at_text, $(in_from_now "$run_at"))"
  echo "scheduled #$id: $shown${model_default:+ ($model_default, default)} at $at_shown$dropped$moved"
  [ "$need_tmux" = 0 ] || echo "Relaunch: $(fmt "$run_at") (job #$id)"
}
