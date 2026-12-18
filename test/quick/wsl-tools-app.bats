#!/usr/bin/env bats
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.
# This file: win-app.sh.

load ../helpers/common
load ../helpers/wsl-tools

setup_file() { wsl_file_setup; }

# bats test_tags=feature:wsl-tools
@test "win-app finds Firefox under the Windows Program Files folder" {
  as_wsl
  fake_firefox
  run /bin/bash "$T/win-app.sh" --path firefox
  assert_success
  assert_output "$FIREFOX"
}

# bats test_tags=feature:wsl-tools
@test "win-app gives Firefox a file URL for a Linux path, with the safe mode key disabled" {
  as_wsl; winenv_known
  fake_firefox
  page="$BATS_TEST_TMPDIR/my page.html"
  : > "$page"
  run /bin/bash "$T/win-app.sh" firefox -new-window "$page"
  assert_success
  url="file:///W:$(printf '%s' "$page" | sed 's/ /%20/g')"
  shows "$STUB_LOG"
  assert_output --partial "app-arg -new-window
app-arg $url
WSLENV=MOZ_DISABLE_SAFE_MODE_KEY
MOZ_DISABLE_SAFE_MODE_KEY=1"
}

# bats test_tags=feature:wsl-tools
@test "win-app --hidden asks for a hidden window by title and records its handle" {
  as_wsl; winenv_known
  fake_firefox
  export EVSHOW_STATE="$BATS_TEST_TMPDIR/state" STUB_PS_OUT="hidden: 4242 stub window"
  mkdir "$EVSHOW_STATE"
  run /bin/bash "$T/win-app.sh" --hidden firefox https://example.invalid/
  assert_failure 2
  assert_output --partial "not hidden: --title is required"
  run /bin/bash "$T/win-app.sh" --hidden --title mytitle firefox https://example.invalid/
  assert_success
  assert_output "hidden: 4242 stub window"
  shows "$STUB_LOG"
  assert_output --partial "WINCTL_LINE=hidden|firefox|W:"
  assert_output --partial "firefox.exe|-new-window https://example.invalid/|mytitle|20"
  shows "$EVSHOW_STATE/hidden"
  assert_a_line_matches 'hidden: 4242 stub window$'
}

# bats test_tags=feature:wsl-tools
@test "win-app opens nothing while a game is running and logs the request" {
  as_wsl; winenv_known
  fake_firefox
  export STUB_GAME=deadlock GAME_GUARD=refuse
  run /bin/bash "$T/win-app.sh" firefox https://example.invalid/
  assert_failure 3
  assert_output "not hidden: a full-screen game is running"
  shows "$STUB_LOG"
  refute_output --partial "app-arg"
  shows "$DEFERRED"
  assert_output --partial "game=deadlock  refused: win-app.sh firefox https://example.invalid/"
}

# bats test_tags=feature:wsl-tools
@test "win-app opens Firefox while a game is running" {
  as_wsl; winenv_known
  fake_firefox
  export STUB_GAME=deadlock
  run /bin/bash "$T/win-app.sh" firefox https://example.invalid/
  assert_success
  refute_output --partial "a full-screen game is running"
  shows "$STUB_LOG"
  assert_output --partial "app-arg https://example.invalid/"
  assert_file_not_exist "$DEFERRED"
}

