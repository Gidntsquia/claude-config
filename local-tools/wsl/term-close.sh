#!/bin/bash
# usage: term-close.sh <Title> <HWND>   closes the window term-open.sh opened and ends its tmux session
. "$HOME/.claude/local-tools/evsession.sh"
wsl_only term-close.sh
"$HOME/.claude/local-tools/win.sh" close "$2"
rc=$?
tmux kill-session -t "=$1" 2> /dev/null
exit $rc
