#!/usr/bin/env bats
# Moved here from test/quick/wsl-tools.bats: over 5 s there (docs/test-speed.md lists each test).
# The WSL tools, checked off Windows: stand-in cmd.exe, powershell.exe, wslpath and tmux on PATH, a stand-in grep that
# decides what /proc/version says, and wt-profile.py on a copy of a fixture Windows Terminal settings file.

load ../helpers/common

U=Users  # the Windows folder name, apart from its slashes: the personal-path check reads this file too

FX="$REPO/test/fixtures/wsl-tools"
FONT="Test Nerd Font"

setup() {
  temp_home
  unset XDG_CACHE_HOME GAME_GUARD GAME_GUARD_PROCS GAME_GUARD_CMD GAME_DEFERRED_LOG TERM_OPEN_PROFILE WSL_DISTRO_NAME
  unset WSLENV WIN_HOME WIN_HOME_W WIN_LOCALAPPDATA WIN_PROGRAMFILES TMUX TMUX_PANE EVSHOW_TERMHWND CLAUDE_CODE_SESSION_ID
  export STUB_LOG="$BATS_TEST_TMPDIR/stub.log"
  : > "$STUB_LOG"
  T="$TEST_HOME/.claude/local-tools"
  DEFERRED="$TEST_HOME/.cache/claude-config/game-deferred.log"
  WT="$BATS_TEST_TMPDIR/windows-terminal.json"
  cp "$FX/windows-terminal.json" "$WT"
}

# Put the stand-ins on PATH and act as a WSL machine, with the real tools linked where an install puts them.
as_wsl() {
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) skip "stand-in .exe scripts cannot run on Windows Git Bash" ;; esac
  export PATH="$FX/bin:$PATH" STUB_WSL=1 STUB_MNT="$BATS_TEST_TMPDIR/mnt/c"
  mkdir -p "$T"
  for f in "$REPO"/local-tools/wsl/* "$REPO"/local-tools/common/evsession.sh; do ln -s "$f" "$T/$(basename "$f")"; done
}

# Replace one installed tool with a stand-in (removes the link first, so the repo file is never written through it).
stand_in() { rm -f "$T/$1"; cp "$FX/$1" "$T/$1"; }

fake_firefox() {
  FIREFOX="$STUB_MNT/Program Files/Mozilla Firefox/firefox.exe"
  mkdir -p "$(dirname "$FIREFOX")"
  cp "$FX/app.exe" "$FIREFOX"
  export WIN_PROGRAMFILES="$STUB_MNT/Program Files"
}

# Windows python ends lines with CR LF; the CR is dropped and the python exit status kept.
wt_profile() { python3 "$REPO/wsl/wt-profile.py" "$@" 2>&1 | tr -d '\r'; return "${PIPESTATUS[0]}"; }

# json <python expression over s> : evaluate it on the edited Windows Terminal file
json() { python3 -c 'import json,sys; s=json.load(open(sys.argv[1], encoding="utf-8")); p={x["guid"]: x for x in s["profiles"]["list"]}; print(eval(sys.argv[2]))' "$WT" "$1" | tr -d '\r'; }

# bats test_tags=feature:wsl-tools
@test "term-open fails when the opened window cannot be found" {
  as_wsl
  stand_in win-app.sh
  stand_in win.sh
  export STUB_APP_SILENT=1 STUB_WIN_EXIT=1
  run /bin/bash "$T/term-open.sh" demo-6 "$BATS_TEST_TMPDIR" echo hello
  assert_failure 1
  refute_output --partial "opened demo-6"
  run cat "$STUB_LOG"
  assert_output --partial "tmux kill-session -t demo-6"
  refute_output --partial "send-keys"
}
