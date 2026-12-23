#!/usr/bin/env bash
# usage: apply.sh DIR
# Runs the steps of DIR/ops.tsv (from plan.sh). Never closes anything and never moves a pane out of its window.
# Each session's pane gets one line, `cd '<cwd>' && claude --resume <id> --model <model>`, and Enter.
# Exits 1 when a step ended in a WARNING; the other steps are done all the same.
# Writes in DIR:
#   actions.log       every tmux and wt.exe command, with its time
#   panes-final.tsv   plan key, pane id, where it is now, where it was planned
#   wt.tsv            each terminal window it opened: tmux session or S:W, title, window handle, status. Windows
#                     Terminal; on a Mac the app that opens .command files (Terminal), without a handle
# RS_TMUX_L=<name> uses tmux -L <name> (tests); RS_NO_WT=1 opens no window; RS_WT_PROFILE is the Windows Terminal
# profile of the new windows (default Ubuntu).
set -uo pipefail

dir="${1:?usage: apply.sh DIR}"
ops="$dir/ops.tsv"
log="$dir/actions.log"
server=()
[ -z "${RS_TMUX_L:-}" ] || server=(-L "$RS_TMUX_L")
win_sh="$HOME/.claude/local-tools/win.sh"
warnings=()
# What the steps made, as lines of "<kind> <name><TAB><id>" (bash 3.2 has no `declare -A`). The kinds: "pane", a plan
# key and its pane id; "window", a planned S:W and its window id; "theirs", a session that appeared since the plan.
made=""

warn() { warnings+=("$1"); }
now() { date '+%H:%M:%S %Z'; }

remember() { made="$made$1 $2"$'\t'"$3"$'\n'; }

recall() {
  local line found=""
  while IFS= read -r line; do
    case "$line" in "$1 $2"$'\t'*) found="${line#*$'\t'}" ;; esac
  done <<< "$made"
  printf '%s' "$found"
}

# ---------------------------------------------------------------------------- tmux

# bash 3.2 (macOS) under set -u calls an empty array unbound, hence ${server[@]+...}
ask_tmux() { tmux ${server[@]+"${server[@]}"} "$@"; }

run_tmux() {
  printf '%s tmux %s\n' "$(now)" "${server[*]-} $*" >> "$log"
  ask_tmux "$@"
}

# The window id of S:W. Callers stop when there is none: tmux reads an empty -t as the current window. A session that
# appeared since the plan has none: its panes are somebody's, and no line may be typed into them.
window_id() {
  local id
  [ -z "$(recall theirs "${1%%:*}")" ] || return
  id=$(recall window "$1")
  [ -n "$id" ] || id=$(run_tmux list-windows -t "=${1%%:*}" -F '#{window_index} #{window_id}' 2> /dev/null |
    awk -v number="${1#*:}" '$1 == number { print $2 }')
  [ -n "$id" ] && printf '%s' "$id"
}

# The pane id of a plan key; a pane that was already there has its id as key.
pane_id() {
  case "$1" in
    new:*) recall pane "$1" ;;
    *) printf '%s' "$1" ;;
  esac
}

panes_of() { run_tmux list-panes -t "$1" -F '#{pane_index} #{pane_id}' | sort -n; }
first_pane() { panes_of "$1" | head -1 | cut -d' ' -f2; }
last_pane() { panes_of "$1" | tail -1 | cut -d' ' -f2; }
tile() { run_tmux select-layout -t "$1" tiled > /dev/null; }

# split_pane <pane> [-h]
split_pane() { run_tmux split-window -d ${2:+"$2"} -t "$1" -c "$HOME" -P -F '#{pane_id}'; }

# Waits at most 5 s until the pane's shell has drawn its prompt: keys typed earlier are echoed twice.
wait_for_prompt() {
  for _ in $(seq 1 25); do
    [ -z "$(ask_tmux capture-pane -p -t "$1" 2> /dev/null | tr -d '[:space:]')" ] || return
    sleep 0.2
  done
}

type_line() {
  wait_for_prompt "$1"
  run_tmux send-keys -t "$1" "$2" Enter
}

# ---------------------------------------------------------------------------- windows and panes

new_session() {
  local session="$1" index="$2"
  if run_tmux has-session -t "=$session" 2> /dev/null; then
    warn "tmux session $session appeared meanwhile; kept it"
    remember theirs "$session" yes
  elif run_tmux new-session -d -s "$session" -c "$HOME" -x 200 -y 50; then
    remember window "$session:$index" "$(run_tmux display -p -t "=$session:" '#{window_id}')"
  else
    warn "new-session $session failed"
  fi
}

open_window() { run_tmux new-window -d -t "$1" -c "$HOME" -P -F '#{window_index} #{window_id}'; }

new_window() {
  local session="$1" index="$2" window
  # at its planned index, else (it is taken by now) at the first free one
  window=$(open_window "=$session:$index" 2>> "$log") || window=$(open_window "=$session:") || {
    warn "new-window in $session failed"
    return
  }
  remember window "$session:$index" "${window#* }"
  [ "${window%% *}" = "$index" ] || warn "window $session:$index was created as $session:${window%% *}"
}

name_first_pane() {
  local window
  window=$(window_id "$1") || {
    warn "window $1 does not exist; nothing put there"
    return
  }
  remember pane "$2" "$(first_pane "$window")"
}

split_window() {
  local window pane
  window=$(window_id "$1") || {
    warn "window $1 does not exist; no pane split there"
    return
  }
  # always the last pane: a split in the middle would move every pane after it one place on
  pane=$(split_pane "$(last_pane "$window")" 2>> "$log")
  if [ -z "$pane" ]; then # no space there
    tile "$window"
    pane=$(split_pane "$(last_pane "$window")" 2>> "$log") || pane=$(split_pane "$(last_pane "$window")" -h) || {
      warn "split in $1 failed"
      return
    }
  fi
  remember pane "$2" "$pane"
  tile "$window"
}

swap_panes() {
  local one other
  one=$(pane_id "$2")
  other=$(pane_id "$3")
  if [ -n "$one" ] && [ -n "$other" ]; then
    run_tmux swap-pane -d -s "$one" -t "$other"
  else
    warn "no pane to swap in $1; skipped"
  fi
}

lay_out() {
  local window
  window=$(window_id "$1") && tile "$window"
}

# ---------------------------------------------------------------------------- what runs in the panes

start_pet() {
  local window="$1" kind="$3" pane command="cd ~ && terminal-pet"
  pane=$(pane_id "$2")
  if [ -z "$pane" ]; then
    warn "no pane for the pet in $window; skipped"
  elif ! command -v terminal-pet > /dev/null && [ ! -x "$HOME/.cargo/bin/terminal-pet" ]; then
    warn "terminal-pet not found; no pet in $window"
  else
    [ "$kind" = squid ] || command="$command --pet $kind"
    type_line "$pane" "$command"
  fi
}

# Without --model a resumed session takes the default model, and one with an agent loses the agent's model.
resume_session() {
  local window="$1" folder="$3" id="$4" model="$5" pane
  pane=$(pane_id "$2")
  [ -n "$pane" ] || {
    warn "no pane for $id in $window; not resumed"
    return
  }
  type_line "$pane" "cd '${folder//\'/\'\\\'\'}' && claude --resume $id${model:+ --model $model}"
}

# ---------------------------------------------------------------------------- terminal windows

is_attached() { [ -n "$(ask_tmux list-clients -t "=$1" 2> /dev/null)" ]; }

windows_titled() {
  [ -x "$win_sh" ] && "$win_sh" find "$1" 2>&1 | awk '$1 ~ /^[0-9]+$/ && !/ windows? match/ { print $1 }'
}

# start_mac_terminal <tmux session> <title>: a window of the app that opens .command files (Terminal), attached to it
start_mac_terminal() {
  local script="$dir/${2//[^a-zA-Z0-9 ()-]/_}.command"
  {
    echo '#!/bin/bash'
    printf 'exec %q %sattach -t %q\n' "$(command -v tmux)" "${server[*]+${server[*]} }" "=$1"
  } > "$script"
  chmod +x "$script"
  printf '%s open %s\n' "$(now)" "$script" >> "$log"
  open "$script" >> "$log" 2>&1
}

# start_windows_terminal <tmux session> <title>
start_windows_terminal() {
  local wt distro="${WSL_DISTRO_NAME:-Ubuntu}" profile="${RS_WT_PROFILE:-Ubuntu}"
  wt=$(command -v wt.exe || bash "$HOME/.claude/local-tools/win-app.sh" --path wt || echo wt.exe)
  # without -p, wt.exe gives a bare command line the base settings: no Nerd Font, so icons show as blanks
  local options=(-w new -p "$profile" --title "$2" --suppressApplicationTitle)
  printf '%s wt.exe -w new -p "%s" --title "%s" --suppressApplicationTitle wsl.exe -d %s -- tmux %s attach -t %s\n' \
    "$(now)" "$profile" "$2" "$distro" "${server[*]-}" "$1" >> "$log"
  "$wt" "${options[@]}" wsl.exe -d "$distro" -- tmux ${server[@]+"${server[@]}"} attach -t "=$1" >> "$log" 2>&1
}

# start_terminal <tmux session> <title>: a terminal window attached to it, waiting at most 15 s for that
start_terminal() {
  if [ "$(uname -s)" = Darwin ]; then start_mac_terminal "$@"; else start_windows_terminal "$@"; fi
  for _ in $(seq 1 30); do
    is_attached "$1" && return
    sleep 0.5
  done
}

# new_handle <title> <handles>: the window with this title that is not one of these, waiting at most 10 s for it
new_handle() {
  local handle
  for _ in $(seq 1 20); do
    for handle in $(windows_titled "$1"); do
      [[ " $2 " == *" $handle "* ]] && continue
      printf '%s' "$handle"
      return
    done
    sleep 0.5
  done
}

# `front` pins a window on top of every other; `untop` lets it go behind again.
raise_window() {
  "$win_sh" reg "$1" "$2" && "$win_sh" front "$1" || return
  "$win_sh" untop "$1" || warn "win.sh could not untop window $1; it stays above every other window"
}

# show_session <tmux session> <title> <label>: in a terminal window of its own, in front (a Mac puts a new one there)
show_session() {
  local session="$1" title="$2" label="$3" earlier="" handle="" attached=no
  local status="in the taskbar (win.sh could not bring it to front)"
  [ "$(uname -s)" != Darwin ] || status="opened with open"
  if [ -n "${RS_NO_WT:-}" ]; then
    printf '%s\t%s\t\tskipped (RS_NO_WT)\n' "$label" "$title" >> "$dir/wt.tsv"
    return
  fi
  [ "$(uname -s)" = Darwin ] || earlier=$(windows_titled "$title" | tr '\n' ' ')
  start_terminal "$session" "$title"
  is_attached "$session" && attached=yes
  [ ! -x "$win_sh" ] || [ "$(uname -s)" = Darwin ] || handle=$(new_handle "$title" "$earlier")
  if [ -z "$handle" ] && [ "$attached" = no ]; then
    status="not opened"
    warn "no terminal window for $label; attach with: tmux attach -t '=$session'"
  elif [ -n "$handle" ] && raise_window "$handle" "$title" >> "$log" 2>&1; then
    status=frontmost
  fi
  printf '%s\t%s\t%s\t%s (attached: %s)\n' "$label" "$title" "$handle" "$status" "$attached" >> "$dir/wt.tsv"
}

show_restored() { show_session "$1" "tmux $1 (restored)" "$1"; }

# The window each client of a session, or of a view grouped with it, shows now: one number a line.
windows_on_screen() {
  local client window
  ask_tmux list-clients -F '#{client_session} #{window_index}' 2> /dev/null | while read -r client window; do
    if [ "$client" = "$1" ] || [ "$(ask_tmux display -p -t "=$client:" '#{session_group}')" = "$1" ]; then
      echo "$window"
    fi
  done
}

# A window no client shows gets a Windows Terminal window: the session's own when nobody watches the session, else a
# view <S>-<W>, a new tmux session grouped with it, so that nothing is moved.
show_window() {
  local session="$1" index="$2" view="$1-$2" on_screen
  on_screen=$(windows_on_screen "$session")
  if grep -qx "$index" <<< "$on_screen"; then
    return
  fi
  if [ -z "$on_screen" ]; then
    if run_tmux select-window -t "=$session:$index"; then
      show_restored "$session"
    else
      warn "window $session:$index not found"
    fi
    return
  fi
  if ! run_tmux has-session -t "=$view" 2> /dev/null && ! run_tmux new-session -d -s "$view" -t "=$session"; then
    warn "could not make a view of $session:$index; open it with: tmux select-window -t $session:$index"
  elif run_tmux select-window -t "=$view:$index"; then
    show_session "$view" "tmux $session:$index (restored)" "$session:$index"
  else
    warn "window $session:$index not found for the view"
  fi
}

# ---------------------------------------------------------------------------- the run

run_step() {
  local step="$1"
  shift
  case "$step" in
    new-session) new_session "$@" ;;
    new-window) new_window "$@" ;;
    first-pane) name_first_pane "$@" ;;
    split) split_window "$@" ;;
    swap) swap_panes "$@" ;;
    layout) lay_out "$@" ;;
    pet) start_pet "$@" ;;
    resume) resume_session "$@" ;;
    wt) show_restored "$@" ;;
    show) show_window "$@" ;;
    "") ;;
    *) warn "unknown op: $step" ;;
  esac
}

# Where a pane is now, S:W.P, or "gone". S is its planned session: a grouped view shares the window.
place_now() {
  local pane="$1" session="${2%%:*}" place=""
  [ -z "$pane" ] || place=$(ask_tmux display -p -t "$pane" '#{window_index}.#{pane_index}' 2> /dev/null)
  if [ -n "$place" ]; then echo "$session:$place"; else echo gone; fi
}

main() {
  local step one two three four five target key pane warning
  [ -f "$ops" ] || {
    echo "apply.sh: no $ops (run plan.sh first)" >&2
    exit 2
  }
  : > "$log"
  : > "$dir/wt.tsv"
  while IFS=$'\t' read -r -u 3 step one two three four five; do # fd 3: wt.exe and powershell read stdin
    run_step "$step" "$one" "$two" "$three" "$four" "$five"
  done 3< "$ops"

  while IFS=$'\t' read -r target _ _ key _; do
    pane=$(pane_id "$key")
    printf '%s\t%s\t%s\t%s\n' "$key" "$pane" "$(place_now "$pane" "$target")" "$target"
  done < "$dir/plan.tsv" > "$dir/panes-final.tsv"

  echo "applied $(grep -c . "$ops") steps; log: $log"
  sed 's/^/window: /' "$dir/wt.tsv"
  for warning in ${warnings[@]+"${warnings[@]}"}; do echo "WARNING: $warning"; done
  [ ${#warnings[@]} -eq 0 ]
}

main
