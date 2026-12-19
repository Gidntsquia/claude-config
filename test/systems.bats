#!/usr/bin/env bats
# What only a real system shows: a fresh Ubuntu container, and WSL itself. Each skips where its system is absent.
load helpers/common

setup_file() { story docker; }

# why: branch install.sh:main
@test "docker: a fresh ubuntu:24.04 container with nothing but git, python3, tmux and Claude Code installs, and --check passes" {
  saw docker-there; [ "$status" = 0 ] || skip "no docker, or no image claude-config-install-test: bin/release/docker-image.sh builds it"
  saw docker
  assert_success
  assert_output --partial "all checks passed"
  no_line '^FAIL'
}

# why: branch local-tools/wsl/win-app.sh:wslpath
@test "smoke wsl-real: in a real WSL /mnt/c is there, wslpath gives a Windows path and powershell.exe answers" {
  grep -qi microsoft /proc/version 2>/dev/null && [ -n "${WSL_DISTRO_NAME:-}" ] && command -v wslpath >/dev/null 2>&1 || skip "this is not WSL"
  [ -d /mnt/c ] || fail "/mnt/c is no folder"
  run wslpath -w "$HOME"
  case "$output" in '\\wsl'*) ;; *) fail "wslpath -w printed: $output" ;; esac
  local ps; ps="$(command -v powershell.exe)" || ps=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
  run "$ps" -NoProfile -Command '$PSVersionTable.PSVersion.Major'
  case "$status" in 126|127) return 0 ;; esac   # Windows programs are switched off in this WSL
  a_line '^[0-9]+'
}
