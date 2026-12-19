#!/bin/bash
# The windows on the Windows desktop, through winctl.ps1. Only windows this session launched (<state>/launched.txt; the state
# folder is per session, evsession.sh) can be shown in front, hidden or closed.
# EVSHOW_BEHIND=1: every window is placed but stays under all others and never takes the focus. EVSHOW_TERMHWND=<HWND>: `me`
# reports this window (for tests).

usage() {
  cat << 'HELP'
usage: win.sh <command>     every command but find and show takes a window's number (HWND)
  me                           this session's terminal: "me: HWND L T W H MAX"; also kept in <state>/term. In more than one
                               terminal window: the one in front, and a second line "me: took <HWND> of <N>"
  fginfo                       the window in front: "HWND L T W H MAX"
  find "<title>"               "HWND title" of the one visible window that matches, else exit 1 and the candidates
  reg HWND "<title>"           counts the window as launched by this session
  show "<title>" X Y W H [seconds] [<terminal HWND> [TX TY TW TH]]
                               waits for the one window that matches, places it on top without taking the focus, and checks
                               that it is really seen: "shown: HWND title L T W H", or exit 1 "not shown: <reason>" with the
                               window hidden again. A terminal lying over the place goes to TX TY TW TH first
  start, next                  show for the first and for a following item (evshow.sh)
  front|untop|close HWND       always on top | no longer | close
  place HWND X Y W H           un-minimize, move and size, without the focus
  setwin HWND L T W H MAX      puts a window back as fginfo gave it: "now L T W H MAX"
  wininfo HWND                 "HWND L T W H MAX"
  close-cloaked ["<title>"]    closes the windows this session opened hidden and never showed; one that carries another page
                               by now is left: "left cloaked: ..."
  list-topmost                 the windows that are always on top
  zlog <seconds>               every 100 ms "t HH:MM:SS.mmm" and "HWND|topmost|cloaked|iconic|L T W H|title" for each window
HELP
}

. "$HOME/.claude/local-tools/evsession.sh"
wsl_only win.sh
. "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/winenv.sh"

# name_terminal <marker>: shows the marker in every place Windows can see: the tmux window's name, the terminal's title, and
# a tmux status message, because a Windows Terminal tab renamed by hand ignores titles.
name_terminal() {
  [ -n "$pane" ] && tmux rename-window -t "$pane" "$1" 2> /dev/null
  [ -n "$pane_tty" ] && printf '\033]0;%s\007' "$1" > "$pane_tty" 2> /dev/null
  [ -n "$client_tty" ] && tmux display-message -c "$client_tty" -d 6000 "$1" 2> /dev/null
}

restore_terminal_name() {
  if [ -n "$pane" ]; then
    tmux rename-window -t "$pane" "${window_name:-bash}" 2> /dev/null
    [ "${auto_rename:-on}" = on ] && tmux set-window-option -t "$pane" automatic-rename on 2> /dev/null
  fi
  [ -n "$pane_tty" ] && printf '\033]0;\007' > "$pane_tty" 2> /dev/null
}

# sets pane, pane_tty, client_tty, window_name and auto_rename: where this session runs, as far as it can be told
find_pane() {
  pane=${TMUX_PANE:-} pane_tty="" client_tty="" window_name="" auto_rename=""
  if [ -z "$pane" ] && [ -n "${TMUX:-}" ]; then
    pane=$(tmux display-message -p '#{pane_id}' 2> /dev/null)
  fi
  if [ -z "$pane" ]; then # no tmux environment (a subshell of the session)
    pane_tty=$(ancestor_tty)
    pane=$(tmux list-panes -a -F '#{pane_tty} #{pane_id}' 2> /dev/null | awk -v tty="$pane_tty" '$1 == tty {print $2}')
  fi
  if [ -n "$pane" ]; then
    IFS='|' read -r client_tty pane_tty window_name < <(
      tmux display-message -p -t "$pane" '#{client_tty}|#{pane_tty}|#W' 2> /dev/null
    )
    auto_rename=$(tmux show-window-options -t "$pane" -v automatic-rename 2> /dev/null)
  fi
}

# the window that EVSHOW_TERMHWND names, in place of this session's terminal
me_given() {
  local out
  out=$("$0" wininfo "$EVSHOW_TERMHWND" | tr -d '\r')
  case "$out" in
    *"no longer exists"* | *rror*)
      echo "me: not found (EVSHOW_TERMHWND=$EVSHOW_TERMHWND: $out)"
      return 1
      ;;
  esac
  echo "me: $out (EVSHOW_TERMHWND)"
  printf '%s\n' "$out" > "$1/term"
}

me() {
  local state=$1 try marker out rc found
  local pane pane_tty client_tty window_name auto_rename
  find_pane
  for try in 1 2 3; do
    marker="ev-$RANDOM$RANDOM"
    name_terminal "$marker"
    sleep 0.4
    winctl_request me "$marker"
    out=$("${WINCTL[@]}")
    rc=$?
    out=${out//$'\r'/}
    [ -n "$client_tty" ] && tmux display-message -c "$client_tty" -d 1 "" 2> /dev/null
    [ $rc -eq 0 ] && break
    [ "$try" -lt 3 ] && echo "retry $try: $out" >&2
  done
  restore_terminal_name
  printf '%s\n' "$out"
  if [ $rc -eq 0 ]; then
    found=$(printf '%s\n' "$out" | sed -n '1s/^me: //p')
    printf '%s\n' "${found%% (*}" > "$state/term"
  fi
  return $rc
}

winctl_session || {
  echo "error: no session state dir (no transcript for this cwd; set EVSHOW_STATE)"
  exit 1
}
case "${1:-}" in
  '' | -h | --help)
    usage
    exit 2
    ;;
  show | start | next | front | place | setwin)
    if "$HOME/.claude/local-tools/game-guard.sh" "win.sh $*" > /dev/null; then
      echo "not shown: a full-screen game is running (game-guard.sh)"
      exit 3
    fi
    ;;
  me)
    state=$(ev_state_dir)
    if [ -n "${EVSHOW_TERMHWND:-}" ]; then me_given "$state"; else me "$state"; fi
    exit
    ;;
esac
winctl_request "$@"
exec "${WINCTL[@]}"
