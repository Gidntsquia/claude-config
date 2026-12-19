#!/bin/bash
# usage: term-close.sh <Title> <id>     closes that item's page and ends the tmux session term-open.sh made
. "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/maclib.sh"

[ $# -ge 2 ] || {
  echo "usage: term-close.sh <Title> <id>" >&2
  exit 2
}
"$MAC_TOOLS/win.sh" close "$2"
rc=$?
"$TMUX_BIN" kill-session -t "=$1" 2> /dev/null
exit $rc
