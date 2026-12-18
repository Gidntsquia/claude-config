#!/usr/bin/env bats
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.
# This file: screen capture, term-open.sh, term-close.sh and the volume service.

load ../helpers/common
load ../helpers/wsl-tools

setup_file() { wsl_file_setup; }

# bats test_tags=feature:wsl-tools
@test "screen-capture prints no path when PowerShell fails" {
  as_wsl; winenv_known
  export STUB_PS_EXIT=1
  run /bin/bash "$T/screen-capture.sh" shot
  assert_failure 1
  assert_output ""
}

# bats test_tags=feature:wsl-tools
@test "term-open starts a tmux session in a hidden terminal and types the command into it" {
  as_wsl
  stand_in win-app.sh
  run /bin/bash "$T/term-open.sh" demo-1 "$BATS_TEST_TMPDIR" echo hello world
  assert_success
  assert_output "opened demo-1 HWND=4242 (hidden: 4242 10 10 stub-title (create 5 12))"
  shows "$STUB_LOG"
  assert_output --partial "tmux new-session -d -s demo-1 -c $BATS_TEST_TMPDIR -x 200 -y 50"
  assert_output --partial "win-app.sh --hidden --title demo-1 wt -w new -p Ubuntu --title demo-1 --suppressApplicationTitle wsl.exe -d Ubuntu -- tmux attach -t demo-1"
  assert_output --partial "tmux send-keys -t demo-1 C-u
tmux send-keys -t demo-1 -l echo hello world
tmux send-keys -t demo-1 Enter"
}

# bats test_tags=feature:wsl-tools
@test "term-open kills its tmux session when the window cannot be opened hidden" {
  as_wsl
  stand_in win-app.sh
  export STUB_APP_FAIL="title not loaded"
  run /bin/bash "$T/term-open.sh" demo-2 "$BATS_TEST_TMPDIR" echo hello
  assert_failure 1
  assert_output "not hidden: title not loaded"
  shows "$STUB_LOG"
  assert_output --partial "tmux kill-session -t demo-2"
  refute_output --partial "send-keys"
}

# bats test_tags=feature:wsl-tools
@test "term-open does nothing while a game is running" {
  as_wsl
  stand_in win-app.sh
  export STUB_GAME=deadlock GAME_GUARD=refuse
  run /bin/bash "$T/term-open.sh" demo-3 "$BATS_TEST_TMPDIR" echo hello
  assert_failure 3
  assert_output --partial "not opened: a full-screen game is running (game-guard.sh)"
  shows "$STUB_LOG"
  refute_output --partial "tmux"
  refute_output --partial "win-app.sh --hidden"
}

# bats test_tags=feature:wsl-tools
@test "term-open opens its terminal while a game is running" {
  as_wsl
  stand_in win-app.sh
  export STUB_GAME=deadlock
  run /bin/bash "$T/term-open.sh" demo-3 "$BATS_TEST_TMPDIR" echo hello
  refute_output --partial "a full-screen game is running"
  shows "$STUB_LOG"
  assert_output --partial "win-app.sh --hidden"
}

# bats test_tags=feature:wsl-tools
@test "term-close closes the window, kills the session and reports a failed close" {
  as_wsl
  stand_in win.sh
  export STUB_WIN_EXIT=5
  run /bin/bash "$T/term-close.sh" demo-4 4242
  assert_failure 5
  shows "$STUB_LOG"
  assert_output "win.sh close 4242
tmux kill-session -t demo-4"
}

# bats test_tags=feature:wsl-tools
@test "the terminal volume service runs the scheduled task the installer registers for an existing script" {
  unit="$REPO/wsl/terminal-volume.service"
  run grep -x 'ExecStart=/mnt/c/Windows/System32/schtasks.exe /run /tn "Pin Windows Terminal Volume"' "$unit"
  assert_success
  run grep -x 'WantedBy=default.target' "$unit"
  assert_success
  assert_file_exist "$REPO/wsl/terminal-volume.ps1"
  code="$BATS_TEST_TMPDIR/install-code"   # install.sh without its comment lines
  grep -v '^[[:space:]]*#' "$REPO/install.sh" > "$code"
  run grep -F "Register-ScheduledTask -TaskName 'Pin Windows Terminal Volume'" "$code"
  assert_success
  run grep -F 'cp "$R/wsl/terminal-volume.ps1" ' "$code"
  assert_success
  run grep -F -- '-File $WP\\Scripts\\terminal-volume.ps1' "$code"
  assert_success
  run grep -F 'link "$R/wsl/terminal-volume.service" ' "$code"
  assert_success
  run grep -F 'systemctl --user enable terminal-volume.service' "$code"
  assert_success
}
