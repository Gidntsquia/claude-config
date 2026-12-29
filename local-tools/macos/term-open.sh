#!/bin/bash
# usage: term-open.sh <Title> <dir> <command...>     ("<Title>" must be unique; a random suffix is advised)
# Makes a detached tmux session <Title> in <dir>, runs the command in it and records it as an item, with nothing on screen:
# "opened <Title> id=<id> (deferred)". `win.sh show "<Title>"` shows a page of what the session holds at that moment.
# Drive it with `tmux send-keys -t <Title> ...`; close it with `term-close.sh <Title> <id>`.
here="$(exec readlink -f "${BASH_SOURCE[0]}")"
. "${here%/*}/maclib.sh"

refuse() {
  echo "not opened: $1"
  exit 1
}

[ $# -ge 2 ] || {
  echo "usage: term-open.sh <Title> <dir> <command...>" >&2
  exit 2
}
title="$1"
dir="$2"
shift 2
use_mac_state || refuse "no session state dir (set EVSHOW_STATE)"
command -v "$TMUX_BIN" > /dev/null 2>&1 || refuse "tmux is not installed"
if "$TMUX_BIN" has-session -t "=$title" 2> /dev/null; then
  refuse "a tmux session named $title already exists (it is someone else's)"
fi
[ -d "$dir" ] || refuse "no such folder: $dir"
failure=$("$TMUX_BIN" new-session -d -s "$title" -c "$dir" -x 200 -y 50 2>&1) || refuse "tmux: $failure"
if [ $# -gt 0 ]; then
  "$TMUX_BIN" send-keys -t "$title" C-u
  "$TMUX_BIN" send-keys -t "$title" -l "$*"
  "$TMUX_BIN" send-keys -t "$title" Enter
fi
echo "opened $title id=$(item_new term "$title" "$dir") (deferred)"
