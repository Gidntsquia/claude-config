#!/usr/bin/env bats
# core
# Terminal setup: what not choosing the Claude profile as the default does to Windows Terminal's settings. The cases
# that start tmux or install.sh are in test/machine/terminal-setup.bats.

load ../helpers/common

# bats test_tags=feature:terminal-setup
@test "Windows Terminal keeps your default profile when --default-profile is not chosen" {
  temp_home
  wt="$BATS_TEST_TMPDIR/settings.json"
  cp "$REPO/test/fixtures/wsl-tools/windows-terminal.json" "$wt"
  run python3 "$REPO/wsl/wt-profile.py" "$wt" Ubuntu "wsl.exe -d Ubuntu -- tmux-quad" "JetBrainsMono Nerd Font"
  assert_success
  run python3 -c 'import json,sys; sys.stdout.write(json.load(open(sys.argv[1], encoding="utf-8"))["defaultProfile"])' "$wt"
  assert_output "{powershell-guid}"
}
