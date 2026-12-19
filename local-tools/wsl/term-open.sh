#!/bin/bash
# usage: term-open.sh <Title> <dir> [command...]   (a title of its own: end it with a random number)
# Opens a new, HIDDEN Windows Terminal window attached to a tmux session <Title> of yours, types <command> into it, and prints
# "opened <Title> HWND=<hwnd> (hidden: ...)"; exit 1 if no hidden window appeared. Drive it with `tmux send-keys -t <Title>`,
# put it on screen with `win.sh show "<Title>" X Y W H`, end it with term-close.sh.
# TERM_OPEN_PROFILE is the Windows Terminal profile for the font and the colours (Ubuntu): without one, a bare command line gets
# the base settings, whose font has no icons.
TOOLS="$HOME/.claude/local-tools"
. "$TOOLS/evsession.sh"
wsl_only term-open.sh
[ $# -ge 2 ] || {
  echo 'usage: term-open.sh <Title> <dir> [command...]' >&2
  exit 2
}
title="$1"
dir="$2"
shift 2

# no_window <why>: ends without a window, and without its tmux session
no_window() {
  echo "$1"
  tmux kill-session -t "$title" 2> /dev/null
  exit 1
}

attached() { [ -n "$(tmux list-clients -t "$title" 2> /dev/null)" ]; }

# try <times> <command...>: until it succeeds, half a second apart
try() {
  local times=$1 _
  shift
  for _ in $(seq 1 "$times"); do
    "$@" && return
    sleep 0.5
  done
  return 1
}

find_window() { found=$("$TOOLS/win.sh" find "$title"); }

if "$TOOLS/game-guard.sh" "term-open.sh $title $dir $*" > /dev/null; then
  echo "not opened: a full-screen game is running (game-guard.sh)"
  exit 3
fi
tmux new-session -d -s "$title" -c "$dir" -x 200 -y 50 || exit 1
out=$(bash "$TOOLS/win-app.sh" --hidden --title "$title" wt -w new -p "${TERM_OPEN_PROFILE:-Ubuntu}" \
  --title "$title" --suppressApplicationTitle wsl.exe -d "${WSL_DISTRO_NAME:-Ubuntu}" -- tmux attach -t "$title") ||
  no_window "$(printf '%s\n' "$out" | grep -v '^hide-log')"
try 30 attached || no_window "window never attached"
hidden=$(printf '%s\n' "$out" | grep '^hidden: ' | head -1)
if [ -n "$hidden" ]; then
  hwnd=$(printf '%s\n' "$hidden" | awk '{print $2}')
else
  try 20 find_window || no_window "$found"
  hwnd=${found%% *}
  "$TOOLS/win.sh" reg "$hwnd" "$title" > /dev/null
fi
if [ $# -gt 0 ]; then
  tmux send-keys -t "$title" C-u
  tmux send-keys -t "$title" -l "$*"
  tmux send-keys -t "$title" Enter
fi
echo "opened $title HWND=$hwnd${hidden:+ ($hidden)}"
