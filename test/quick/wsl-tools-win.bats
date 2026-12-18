#!/usr/bin/env bats
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.
# This file: win.sh, win-app.sh with a wrong app, screen capture.

load ../helpers/common
load ../helpers/wsl-tools

setup_file() { wsl_file_setup; }

# bats test_tags=feature:wsl-tools
@test "win.sh hands the window request to PowerShell and returns its answer" {
  as_wsl
  export EVSHOW_STATE="$BATS_TEST_TMPDIR/state" STUB_PS_OUT="closed 123" STUB_PS_EXIT=7
  run /bin/bash "$T/win.sh" close 123 -4 "two words"
  assert_failure 7
  assert_output --partial "closed 123"
  shows "$STUB_LOG"
  assert_output --partial "winctl.ps1"
  assert_output --partial "WINCTL_LINE=close|123|-4|two words"
}

# bats test_tags=feature:wsl-tools
@test "win.sh will not show a window, or move on to the next, while a game is running" {
  as_wsl
  export EVSHOW_STATE="$BATS_TEST_TMPDIR/state" STUB_GAME=project8 GAME_GUARD=refuse
  local c
  for c in "show Demo 0 0 800 600" "next 1001 Demo"; do
    echo "case: $c"
    # shellcheck disable=SC2086
    run /bin/bash "$T/win.sh" $c
    assert_failure 3
    assert_output --partial "not shown: a full-screen game is running (game-guard.sh)"
    shows "$STUB_LOG"
    refute_output --partial "winctl.ps1"
    shows "$DEFERRED"
    assert_output --partial "refused: win.sh $c"
  done
}

# bats test_tags=feature:wsl-tools
@test "win.sh shows a window while a game is running" {
  as_wsl
  export EVSHOW_STATE="$BATS_TEST_TMPDIR/state" STUB_GAME=deadlock
  run /bin/bash "$T/win.sh" show Demo 0 0 800 600
  refute_output --partial "a full-screen game is running"
  shows "$STUB_LOG"
  assert_output --partial "winctl.ps1"
  assert_file_not_exist "$DEFERRED"
}

# bats test_tags=feature:wsl-tools
@test "win-app says VS Code is retired and rejects an unknown app" {
  as_wsl; winenv_known
  run /bin/bash "$T/win-app.sh" code notes.md
  assert_failure 2
  assert_output 'not opened: VS Code is retired; use file-page.sh "<path>"'
  run /bin/bash "$T/win-app.sh" notepad
  assert_failure 2
  assert_output "win-app.sh: unknown app notepad (firefox, wt)"
}

# bats test_tags=feature:wsl-tools
@test "screen-capture asks PowerShell for a PNG in the Windows home and prints its WSL path" {
  as_wsl
  run /bin/bash "$T/screen-capture.sh" shot
  assert_success
  assert_output "$STUB_MNT/$U/Test User/shot.png"
  shows "$STUB_LOG"
  assert_output --partial 'screen-capture.ps1 C:\Users\Test User\shot.png'
}

# bats test_tags=feature:wsl-tools
@test "every WSL shell script parses under /bin/bash" {
  count=0
  for f in "$REPO"/local-tools/wsl/*.sh; do
    run /bin/bash -n "$f"
    assert_success
    assert_output ""
    count=$((count + 1))
  done
  test "$count" -ge 9
}
