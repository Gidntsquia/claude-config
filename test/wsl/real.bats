#!/usr/bin/env bats
# Real WSL: what the stand-ins of test/quick/wsl-tools*.bats cannot show. Runs inside WSL only (CI's `wsl` job,
# `test/run wsl --release` on a WSL machine); nothing here changes the Windows side.

load ../helpers/common

setup() {
  [ -n "${REAL_HOME:-}" ] || REAL_HOME="$(cd && pwd)"
  # WSL as install.sh knows it: a microsoft kernel, a distribution name and wslpath
  grep -qi microsoft /proc/version 2>/dev/null && [ -n "${WSL_DISTRO_NAME:-}" ] && command -v wslpath >/dev/null 2>&1 \
    || fail "this is not WSL: test/run wsl runs inside WSL only"
}

# bats file_tags=feature:wsl-real

@test "real WSL: install.sh finds WSL by itself and links the WSL tools" {
  temp_home
  mkdir -p "$TEST_HOME/.claude" "$TEST_HOME/.local/bin" "$TEST_HOME/files"
  # claude keeps its install under ~/.local; let the scratch home see it
  if [ -d "$REAL_HOME/.local/share/claude" ]; then mkdir -p "$TEST_HOME/.local/share" && ln -s "$REAL_HOME/.local/share/claude" "$TEST_HOME/.local/share/claude"; fi
  unset CLAUDE_CONFIG_INSTALL_OS
  cd "$REPO"
  run ./install.sh --projects "$TEST_HOME/files" --no-terminal --statusline squid --settings merge
  assert_success
  case "$output" in *"(wsl)"*"WSL: local-tools and CLAUDE.local.md"*) ;; *) fail "install.sh did not install as WSL" ;; esac
  [ -L "$TEST_HOME/.claude/local-tools/win.sh" ] || fail "win.sh is not linked: $(ls "$TEST_HOME/.claude/local-tools" 2>&1)"
  assert_equal "$(readlink "$TEST_HOME/.claude/local-tools/win.sh")" "$REPO/local-tools/wsl/win.sh"
}

@test "real WSL: /mnt/c is a folder" {
  [ -d /mnt/c ] || fail "/mnt/c is no folder: $(ls -ld /mnt/c 2>&1)"
}

@test "real WSL: wslpath -w gives the home folder a \\\\wsl path" {
  run wslpath -w "$REAL_HOME"
  assert_success
  case "$output" in '\\wsl'*) ;; *) fail "wslpath -w printed: $output" ;; esac
}

@test "real WSL: powershell.exe answers with its version number" {
  local ps
  ps="$(command -v powershell.exe)" || ps=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
  run "$ps" -NoProfile -Command '$PSVersionTable.PSVersion.Major'
  if [ "$status" = 126 ] || [ "$status" = 127 ]; then   # it cannot start here: no file, or Windows programs are off
    echo "# powershell.exe: not available on this machine" >&3
    return 0
  fi
  assert_success
  case "${output//$'\r'/}" in ''|*[!0-9]*) fail "powershell.exe printed: $output" ;; esac
}
