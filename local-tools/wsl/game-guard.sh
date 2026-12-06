#!/bin/bash
# usage: game-guard.sh [what...]   Without arguments: exit 0 and print "game: <name>" if a full-screen game is running,
# exit 1 silently otherwise (how a session tells that Deadlock is open). With arguments it is an opener (win.sh,
# term-open.sh, flash-test.sh) asking whether it may act: the answer is exit 1 (go ahead), game or not, because the
# openers put their window on screen while a game runs. Only with GAME_GUARD=refuse does a running game make it exit 0,
# so the opener refuses (exit 3) and the request is appended to ~/.cache/claude-config/game-deferred.log.
# Games: process names in GAME_GUARD_PROCS (default "deadlock project8"); GAME_GUARD=off disables the check.
[ "${GAME_GUARD:-}" = off ] && exit 1
[ $# -gt 0 ] && [ "${GAME_GUARD:-}" != refuse ] && exit 1
grep -qi microsoft /proc/version 2>/dev/null || exit 1
procs="${GAME_GUARD_PROCS:-deadlock project8}"
g=$(powershell.exe -NoProfile -Command "(Get-Process -Name ($(printf "'%s'," $procs | sed 's/,$//')) -ErrorAction SilentlyContinue | Select-Object -First 1).Name" 2>/dev/null | tr -d '\r\n ')
[ -n "$g" ] || exit 1
echo "game: $g"
if [ $# -gt 0 ]; then
  mkdir -p "$HOME/.cache/claude-config"
  echo "$(TZ=America/New_York date '+%F %T') ET  game=$g  refused: $*" >> "$HOME/.cache/claude-config/game-deferred.log"
  echo "deferred: $g is running; not touching any window. Request logged in ~/.cache/claude-config/game-deferred.log: $*" >&2
fi
exit 0
