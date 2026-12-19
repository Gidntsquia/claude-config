#!/usr/bin/env bats
# What only a real system shows: a fresh Ubuntu container, and WSL itself. Each skips where its system is absent.
load helpers/common

IMG=claude-config-install-test

# why: branch install.sh:main
@test "docker: a fresh ubuntu:24.04 container with nothing but git, python3, tmux and Claude Code installs, and --check passes" {
  command -v docker >/dev/null 2>&1 || skip "docker missing"
  docker image inspect "$IMG" >/dev/null 2>&1 || skip "no image $IMG (or no docker daemon): bin/release/docker-image.sh builds it"
  copy_repo "$BATS_TEST_TMPDIR/clone" && chmod -R a+rX "$BATS_TEST_TMPDIR/clone"   # the container has a user of its own
  run docker run --rm --init -v "$BATS_TEST_TMPDIR/clone:/src:ro" "$IMG" bash -lc '
    rm -rf ~/claude-config && cp -R /src ~/claude-config && cd ~/claude-config && git init -q && git add -A . &&
    ./install.sh --projects ~/files --no-terminal --statusline squid --settings merge && ./install.sh --check'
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
