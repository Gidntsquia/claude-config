#!/bin/bash
# usage: game-guard.sh [what...]
# Without arguments: exit 0 and "game: <name>" while a full-screen game runs, else exit 1 and nothing.
# With arguments an opener (win.sh, win-app.sh, term-open.sh) asks whether it may act. The answer is exit 1, go ahead, game or
# not: the user wants the window on screen while a game runs too. Only under GAME_GUARD=refuse does a running game make it
# exit 0; the opener then refuses with exit 3, and <what> is written to the log.
# GAME_GUARD=off: no check. GAME_GUARD_PROCS="<process names>" (deadlock project8). GAME_DEFERRED_LOG=<file> instead of
# ~/.cache/claude-config/game-deferred.log.
[ "${GAME_GUARD:-}" = off ] && exit 1
[ $# -gt 0 ] && [ "${GAME_GUARD:-}" != refuse ] && exit 1
. "$HOME/.claude/local-tools/evsession.sh"
is_wsl || exit 1

# shellcheck disable=SC2086  # a list of names
names=$(printf "'%s'," ${GAME_GUARD_PROCS:-deadlock project8})
game=$(powershell.exe -NoProfile -Command \
  "(Get-Process -Name (${names%,}) -ErrorAction SilentlyContinue | Select-Object -First 1).Name" 2> /dev/null | tr -d '\r\n ')
[ -n "$game" ] || exit 1
echo "game: $game"
if [ $# -gt 0 ]; then
  log="${GAME_DEFERRED_LOG:-$HOME/.cache/claude-config/game-deferred.log}"
  mkdir -p "$(dirname "$log")"
  echo "$(TZ="$EASTERN" date '+%F %T') ET  game=$game  refused: $*" >> "$log"
  echo "deferred: $game is running; not touching any window. Request logged in $log: $*" >&2
fi
exit 0
