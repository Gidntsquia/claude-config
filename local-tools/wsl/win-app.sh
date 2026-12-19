#!/bin/bash
# Runs Windows' Firefox or Windows Terminal, found without naming the user (winenv.sh).
#   win-app.sh [--path] [--hidden --title "<t>"] firefox|wt [argument...]
#   --path     prints the program's path instead
#   --hidden   opens the window invisibly, records it for this session, and ends once its title holds <t> (EVSHOW_HIDE_TIMEOUT
#              seconds, 20, at most). `win.sh show|start|next` place it on screen; `win.sh close-cloaked` closes leftovers.
#
# --hidden prints, and keeps in <state>/hidden, for each window
#   hidden: HWND <visible-ms> <hidden-ms> <title> (create <create-ms> <hide-done-ms>)
# in ms since the launch: the window was first visible, and the hide was in place; the difference is the longest a frame of it
# can have been on screen. `hide-log:` lines carry every event. Failure is one line, "not hidden: <cause>", exit 1:
#   title not loaded within Ns (want '<t>'; hidden N window(s): '<titles seen>')
#   <App> dialog: <its text>                 the program answered with a dialog; it is closed, never shown
#   a full-screen game is running            exit 3, only under GAME_GUARD=refuse; "not opened: ..." without --hidden
#   --title is required                      exit 2
# An argument for firefox that is an existing Linux path becomes a file:/// URL: Firefox cannot load the bare path.
. "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/winenv.sh"
. "$HOME/.claude/local-tools/evsession.sh"

# app_path <app>: the program's path, or exit 1
app_path() {
  local candidates candidate
  case "$1" in
    firefox)
      candidates=(
        "${WIN_PROGRAMFILES:-/mnt/c/Program Files}/Mozilla Firefox/firefox.exe"
        "/mnt/c/Program Files (x86)/Mozilla Firefox/firefox.exe"
        "$(command -v firefox.exe)"
      )
      ;;
    wt) candidates=("$(command -v wt.exe)" "${WIN_LOCALAPPDATA:-/nonexistent}/Microsoft/WindowsApps/wt.exe") ;;
  esac
  for candidate in "${candidates[@]}"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
      echo "$candidate"
      return
    fi
  done
  echo "win-app.sh: $1 not found (tried: ${candidates[*]})" >&2
  return 1
}

# the arguments, each ended by a NUL, with every existing Linux path as a URL (\\wsl.localhost\... is file://///wsl.localhost/...)
with_file_urls() {
  python3 -I -c '
import os, subprocess, sys, urllib.parse
for arg in sys.argv[1:]:
    if arg.startswith("/") and os.path.exists(arg):
        path = subprocess.run(["wslpath", "-w", arg], stdout=subprocess.PIPE, check=True).stdout.decode().rstrip("\n")
        arg = "file:///" + urllib.parse.quote(path.replace("\\", "/"), safe="/:")
    sys.stdout.write(arg + "\0")' "$@"
}

# The arguments as one Windows command line. A quote inside an argument is written \", and the backslashes before a quote are
# doubled: that is how a Windows program takes its command line apart.
windows_command_line() {
  local arg line=""
  for arg in "$@"; do
    case "$arg" in
      "" | *[\ \"]*) line+=" \"$(printf '%s' "$arg" | sed -E 's/(\\*)"/\1\1\\"/g; s/(\\+)$/\1\1/')\"" ;;
      *) line+=" $arg" ;;
    esac
  done
  printf '%s' "${line# }"
}

# keep_hidden <HWND> <window in front before the launch>: a detached winctl.ps1 that keeps the window hidden for
# EVSHOW_LINGER_MS more (6000). Windows Terminal adds its taskbar button about 1.7 s in and takes the focus, Firefox moves its
# window back about 1 s in, both after the title loaded and this script ended.
keep_hidden() {
  winctl_request linger "$1" 1 "${EVSHOW_LINGER_MS:-6000}" "${2:-0}"
  setsid nohup "${WINCTL[@]}" > /dev/null 2>&1 < /dev/null &
}

# open_hidden <app> <exe> <title> [argument...]
open_hidden() {
  local app=$1 exe=$2 title=$3 state out rc hidden in_front window
  shift 3
  wsl_only "win-app.sh --hidden"
  winctl_session || {
    echo "not hidden: no session state dir (set EVSHOW_STATE)"
    return 1
  }
  [ -n "$title" ] || {
    echo "not hidden: --title is required (a window counts as loaded only when its title holds it)"
    return 2
  }
  if [ "$app" = firefox ]; then
    case " $* " in
      *" -new-window "* | *" --new-window "*) ;;
      *) set -- -new-window "$@" ;; # a tab in a running window would be nothing new to hide
    esac
  fi
  state=$(ev_state_dir)
  winctl_request hidden "$app" "$(wslpath -w "$exe")" "$(windows_command_line "$@")" "$title" "${EVSHOW_HIDE_TIMEOUT:-20}"
  out=$("${WINCTL[@]}")
  rc=$?
  out=${out//$'\r'/}
  printf '%s\n' "$out"
  hidden=$(printf '%s\n' "$out" | grep '^hidden: ')
  if [ -n "$hidden" ]; then
    printf '%s\n' "$hidden" | sed "s/^/$(et) /" >> "$state/hidden"
    in_front=$(printf '%s\n' "$out" | sed -n 's/^hide-log: fg0 //p' | head -1)
    while read -r _ window _; do keep_hidden "$window" "$in_front"; done <<< "$hidden"
  fi
  return $rc
}

path_only="" hidden="" title=""
while :; do
  case "${1:-}" in
    --path) path_only=1 ;;
    --hidden) hidden=1 ;;
    --title)
      title="${2:-}"
      shift
      ;;
    *) break ;;
  esac
  shift
done
app="${1:?usage: win-app.sh [--path] [--hidden --title t] firefox|wt [args...]}"
shift
case "$app" in
  firefox | wt) ;;
  code)
    echo 'not opened: VS Code is retired; use file-page.sh "<path>"'
    exit 2
    ;;
  *)
    echo "win-app.sh: unknown app $app (firefox, wt)" >&2
    exit 2
    ;;
esac
exe=$(app_path "$app") || exit 1
if [ -n "$path_only" ]; then
  echo "$exe"
  exit 0
fi
request="win-app.sh ${hidden:+--hidden }${title:+--title $title }$app $*"
if "$HOME/.claude/local-tools/game-guard.sh" "$request" > /dev/null 2>&1; then
  [ -n "$hidden" ] && refused="not hidden" || refused="not opened"
  echo "$refused: a full-screen game is running"
  exit 3
fi
if [ "$app" = firefox ]; then
  arguments=$(mktemp)
  with_file_urls "$@" > "$arguments" || {
    rm -f "$arguments"
    echo "win-app.sh: a path could not be made a file:/// URL (wslpath)" >&2
    exit 1
  }
  set --
  while IFS= read -r -d '' argument; do set -- "$@" "$argument"; done < "$arguments"
  rm -f "$arguments"
  # With Shift down at launch (the user is typing) Firefox opens its "Troubleshoot Mode" prompt instead of the page; this
  # makes it ignore the key
  export MOZ_DISABLE_SAFE_MODE_KEY=1 WSLENV="${WSLENV:+$WSLENV:}MOZ_DISABLE_SAFE_MODE_KEY"
fi
if [ -n "$hidden" ]; then
  open_hidden "$app" "$exe" "$title" "$@"
  exit
fi
exec "$exe" "$@"
