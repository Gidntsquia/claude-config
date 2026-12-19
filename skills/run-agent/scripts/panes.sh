# shellcheck shell=bash
# run-agent.sh: the tmux windows and panes a run opens.
# shellcheck disable=SC2034 # `wrap` is the answer its callers read

# largest_pane <pane>: the largest one of its window, as `<id> <width> <height>`
largest_pane() {
  local id width height best="" area=0
  while read -r id width height; do
    if [ $((width * height)) -gt "$area" ]; then
      area=$((width * height))
      best="$id $width $height"
    fi
  done < <("${TM[@]}" list-panes -t "$1" -F '#{pane_id} #{pane_width} #{pane_height}')
  [ -n "$best" ] && echo "$best"
}

# add_pane <pane> <socket> <dir> <command...>: split the largest pane of <pane>'s window, then tile it (four = 2x2)
add_pane() {
  local pane="$1" socket="$2" dir="$3" largest id width height way=-v new
  shift 3
  largest=$(largest_pane "$pane") || return 1
  read -r id width height <<< "$largest"
  [ "$width" -lt $((height * 2)) ] || way=-h
  tm_guard split-window "$socket"
  new=$("${TM[@]}" split-window "$way" -t "$id" -c "$dir" -P -F '#{pane_id}' "$@") || return 1
  "${TM[@]}" select-layout -t "$pane" tiled > /dev/null || true # left untiled, it runs all the same
  echo "$new"
}

# open_target <split|window|into:<pane>> <pane> <dir> <window name> <command...>: start it and print the new pane's id.
# split and window both open a new window after <pane>'s: a start never adds a pane to a window someone has open.
# into:<pane> is for several runs at once (group.py), whose own window that pane is in.
# RA_SOCKET names the tmux server in place of this one (runner.sh).
open_target() {
  local target="$1" pane="$2" dir="$3" name="$4" socket="${RA_SOCKET:-}" after TM
  shift 4
  tmux_on "$socket"
  [ -n "$socket" ] || socket="${TMUX:-}"
  socket="${socket%%,*}"
  trust_dir "$dir"
  case "$target" in
    into:*) add_pane "${target#into:}" "$socket" "$dir" "$@" ;;
    *)
      after=$("${TM[@]}" display -p -t "$pane" '#{session_id}:#{window_id}') || return 1
      tm_guard new-window "$socket"
      "${TM[@]}" new-window -a -t "$after" -n "$name" -c "$dir" -P -F '#{pane_id}' "$@"
      ;;
  esac
}

# wrap_claude <first line> <agent> <claude command...>: sets wrap, the command a pane gets. It passes claude's
# arguments on as they are and then keeps a shell in the pane, so that the pane does not close.
wrap_claude() {
  local first="$1" agent="$2" script
  shift 2
  # shellcheck disable=SC2016
  script='printf "%s\n" "$1"; '"$WORKER_ENV_SH"' RUN_AGENT_FROM="$3" "${w[@]}" "${@:4}"; exec "$2"'
  wrap=(bash -c "$script" run-agent "$first" "${SHELL:-bash}" "$agent" "$@")
}
