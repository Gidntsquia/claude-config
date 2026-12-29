#!/usr/bin/env bats
# stays bats in CI: a container and a real WSL, as CI has run them; elsewhere its tests skip
# What only a real system shows: a fresh Ubuntu container, and WSL itself. Each skips where its system is absent.
load helpers/common

setup_file() { slow_story docker; } # a container install: CI only

# why: branch install.sh:main
# bats test_tags=slow
@test "docker: a fresh ubuntu:24.04 container with nothing but git, python3, tmux and Claude Code installs, and --check passes" {
  command -v docker > /dev/null 2>&1 || skip "no docker"
  saw docker
  case "$output" in
    *"No such image: claude-config-install-test"*) skip "no image claude-config-install-test: scripts/release/docker-image.sh builds it" ;;
    "failed to connect to the docker API"* | "Cannot connect to the Docker daemon"*) skip "docker is not running" ;;
  esac
  assert_success
  assert_output --partial "all checks passed"
  no_line '^FAIL'
}

# why: branch local-tools/wsl/win-app.sh:wslpath
@test "smoke wsl-real: in a real WSL /mnt/c is there, wslpath gives a Windows path and powershell.exe answers" {
  grep -qi microsoft /proc/version 2> /dev/null && [ -n "${WSL_DISTRO_NAME:-}" ] && command -v wslpath > /dev/null 2>&1 || skip "this is not WSL"
  [ -d /mnt/c ] || fail "/mnt/c is no folder"
  run wslpath -w "$HOME"
  case "$output" in '\\wsl'*) ;; *) fail "wslpath -w printed: $output" ;; esac
  local ps
  ps="$(command -v powershell.exe)" || ps=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
  run "$ps" -NoProfile -Command '$PSVersionTable.PSVersion.Major'
  case "$status" in 126 | 127) return 0 ;; esac # Windows programs are switched off in this WSL
  a_line '^[0-9]+'
}
