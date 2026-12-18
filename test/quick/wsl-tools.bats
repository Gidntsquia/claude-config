#!/usr/bin/env bats
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.
# This file: the scripts parse; wt-profile.py.

load ../helpers/common
load ../helpers/pyhost
load ../helpers/wsl-tools

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
setup_file() { pyhost_start; }
teardown_file() { pyhost_stop; }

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

# bats test_tags=feature:wsl-tools
@test "wt-profile sets tmux-quad and the font on this distro's WSL profile only" {
  run wt_profile "$WT" Ubuntu "wsl.exe -d Ubuntu -- tmux-quad" "$FONT"
  assert_success
  assert_output "Windows Terminal Ubuntu profile now runs tmux-quad in $FONT"
  run json 'p["{ubuntu-guid}"]["commandline"]'
  assert_output "wsl.exe -d Ubuntu -- tmux-quad"
  run json 'sorted(p["{ubuntu-guid}"]["font"].items())'
  assert_output "[('face', '$FONT'), ('size', 11)]"
  run json '"commandline" in p["{debian-guid}"], "font" in p["{debian-guid}"], p["{impostor-guid}"]["commandline"], p["{powershell-guid}"]["commandline"]'
  assert_output "(False, False, 'cmd.exe', 'powershell.exe')"
  run json 's["defaultProfile"], s["copyOnSelect"], s["schemes"]'
  assert_output "('{powershell-guid}', False, [])"
}

# bats test_tags=feature:wsl-tools
@test "wt-profile --default makes the profile the default and says what the old one was" {
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT" --default
  assert_success
  assert_output --partial "and is the default profile"
  assert_output --partial "(was {powershell-guid})"
  run json 's["defaultProfile"]'
  assert_output "{ubuntu-guid}"
}

# bats test_tags=feature:wsl-tools
@test "wt-profile run twice leaves the file untouched the second time" {
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT" --default
  assert_success
  cp "$WT" "$BATS_TEST_TMPDIR/first.json"
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT" --default
  assert_success
  assert_output "Windows Terminal Ubuntu profile already runs tmux-quad in $FONT and is the default"
  run cmp "$WT" "$BATS_TEST_TMPDIR/first.json"
  assert_success
}

# bats test_tags=feature:wsl-tools
@test "wt-profile --check answers yes or no and changes nothing" {
  run wt_profile --check "$WT" Ubuntu "tmux-quad-cmd"
  assert_failure 1
  assert_output "Windows Terminal Ubuntu profile does not run tmux-quad"
  run cmp "$WT" "$FX/windows-terminal.json"
  assert_success
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT"
  assert_success
  run wt_profile --check "$WT" Ubuntu "tmux-quad-cmd"
  assert_success
  assert_output "Windows Terminal Ubuntu profile runs tmux-quad"
}

# bats test_tags=feature:wsl-tools
@test "wt-profile says when the distro has no Windows Terminal profile" {
  run wt_profile "$WT" Fedora "tmux-quad-cmd" "$FONT"
  assert_failure 1
  assert_output "no Windows Terminal profile for WSL distro 'Fedora'"
  run cmp "$WT" "$FX/windows-terminal.json"
  assert_success
}

# bats test_tags=feature:wsl-tools
@test "wt-profile will not rewrite a settings file with comments and says what to add by hand" {
  printf '// my comment\n{"profiles": {"list": []}}\n' > "$WT"
  cp "$WT" "$BATS_TEST_TMPDIR/before.json"
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT"
  assert_failure 1
  assert_output --partial "has comments or is not plain JSON"
  assert_output --partial 'add "commandline": "tmux-quad-cmd" to the Ubuntu profile by hand'
  run cmp "$WT" "$BATS_TEST_TMPDIR/before.json"
  assert_success
}

# bats test_tags=feature:wsl-tools
@test "wt-profile reads a settings file that starts with a byte order mark" {
  { printf '\357\273\277'; cat "$FX/windows-terminal.json"; } > "$WT"
  run wt_profile "$WT" Ubuntu "tmux-quad-cmd" "$FONT"
  assert_success
  run json 'p["{ubuntu-guid}"]["commandline"]'
  assert_output "tmux-quad-cmd"
}
