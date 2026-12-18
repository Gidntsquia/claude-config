#!/usr/bin/env bats
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.
# This file: winenv.sh, game-guard.sh and the not-WSL refusals.

load ../helpers/common
load ../helpers/wsl-tools

setup_file() { wsl_file_setup; }

# bats test_tags=feature:wsl-tools
@test "winenv prints the Windows user folders in Windows and WSL form" {
  as_wsl
  run /bin/bash "$T/winenv.sh"
  assert_success
  assert_output "WIN_HOME=$STUB_MNT/$U/Test User
WIN_HOME_W=C:\\Users\\Test User
WIN_LOCALAPPDATA=$STUB_MNT/$U/Test User/AppData/Local
WIN_PROGRAMFILES=$STUB_MNT/Program Files"
}

# bats test_tags=feature:wsl-tools
@test "winenv asks Windows once and answers from its cache afterwards" {
  as_wsl
  run /bin/bash "$T/winenv.sh"
  assert_success
  first="$output"
  assert_file_exist "$TEST_HOME/.cache/claude-config/winenv"
  : > "$STUB_LOG"
  run /bin/bash -c '. "$1"; printf "%s|%s\n" "$WIN_HOME_W" "$WIN_PROGRAMFILES"' _ "$T/winenv.sh"
  assert_success
  assert_output "C:\\Users\\Test User|$STUB_MNT/Program Files"
  shows "$STUB_LOG"
  assert_output ""
}

# bats test_tags=feature:wsl-tools
@test "winenv says it is not on WSL when Windows gives no user folder, and caches nothing" {
  as_wsl
  export STUB_NO_PROFILE=1
  run /bin/bash "$T/winenv.sh"
  assert_failure 1
  assert_output "winenv.sh: cmd.exe gave no %USERPROFILE% (not WSL?)"
  assert_file_not_exist "$TEST_HOME/.cache/claude-config/winenv"
}

# bats test_tags=feature:wsl-tools
@test "game guard names a running game and logs the refused request" {
  as_wsl
  export STUB_GAME=deadlock GAME_GUARD=refuse
  run /bin/bash "$T/game-guard.sh" win.sh show Demo
  assert_success
  assert_output --partial "game: deadlock"
  assert_output --partial "deferred: deadlock is running; not touching any window."
  shows "$DEFERRED"
  assert_a_line_matches '^[0-9-]+ [0-9:]+ ET  game=deadlock  refused: win\.sh show Demo$'
}

# bats test_tags=feature:wsl-tools
@test "game guard is silent and logs nothing when no game is running" {
  as_wsl
  export GAME_GUARD=refuse
  run /bin/bash "$T/game-guard.sh" win.sh show Demo
  assert_failure 1
  assert_output ""
  assert_file_not_exist "$DEFERRED"
  shows "$STUB_LOG"
  assert_output --partial "Get-Process -Name ('deadlock','project8')"
}

# bats test_tags=feature:wsl-tools
@test "game guard still names a running game, but lets an opener's request through unless GAME_GUARD=refuse" {
  as_wsl
  export STUB_GAME=deadlock
  run /bin/bash "$T/game-guard.sh"
  assert_success
  assert_output "game: deadlock"
  run /bin/bash "$T/game-guard.sh" win.sh show Demo
  assert_failure 1
  assert_output ""
  assert_file_not_exist "$DEFERRED"
}

# bats test_tags=feature:wsl-tools
@test "game guard looks for the games named in GAME_GUARD_PROCS" {
  as_wsl
  export GAME_GUARD_PROCS="alpha beta gamma"
  run /bin/bash "$T/game-guard.sh"
  assert_failure 1
  shows "$STUB_LOG"
  assert_output --partial "Get-Process -Name ('alpha','beta','gamma')"
}

# bats test_tags=feature:wsl-tools
@test "with GAME_GUARD=off, or off WSL, the game guard allows everything without asking Windows" {
  as_wsl
  local c
  for c in "GAME_GUARD=off" "STUB_WSL=0"; do
    echo "case: $c"
    run env STUB_GAME=deadlock "$c" /bin/bash "$T/game-guard.sh" win.sh show Demo
    assert_failure 1
    assert_output ""
    shows "$STUB_LOG"
    assert_output ""
  done
}

# bats test_tags=feature:wsl-tools
@test "the window tools refuse to run on a machine that is not WSL" {
  as_wsl
  export STUB_WSL=0
  for tool in win.sh term-open.sh term-close.sh screen-capture.sh open-streak.sh; do
    run /bin/bash "$T/$tool" Demo 1
    assert_failure 1
    assert_output --partial "$tool: WSL only (this is "
  done
  shows "$STUB_LOG"
  assert_output ""
}
