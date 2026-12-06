#!/usr/bin/env bats
# Moved here from test/quick/assistant.bats: over 5 s there (docs/test-speed.md lists each test).
# The assistant agent's guard hook (assistant/hooks/guard.py) and the server code it reads panes with.
# The `mcp` package is the stand-in in test/fixtures/mcp-stub; tmux is real, on a socket of this test's own.

load ../helpers/common

setup() {
  temp_home
  mkdir -p "$TEST_HOME/.claude/skills" "$TEST_HOME/bin"
  ln -s "$REPO/skills/run-agent" "$TEST_HOME/.claude/skills/run-agent"
  # no claude here: `claude agents --json` fails and the server reads the screen
  export ASSISTANT_CLAUDE_BIN="$TEST_HOME/bin/no-claude" ASSISTANT_FILES="$TEST_HOME/files"
  export PYTHONPATH="$REPO/test/fixtures/mcp-stub" PYTHONDONTWRITEBYTECODE=1
  unset TMUX TMUX_PANE ASSISTANT_SELF_PANE ASSISTANT_GUARD_LOG
  SOCK=""
}

teardown() {
  [ -z "$SOCK" ] || tmux -S "$SOCK" kill-server 2>/dev/null || true
  [ -z "$SOCK" ] || rm -rf "$(dirname "$SOCK")"
}

# hook <tool name> <tool input as JSON>: run the guard as Claude Code does
hook() {
  printf '{"tool_name":"%s","tool_input":%s}' "$1" "$2" > "$BATS_TEST_TMPDIR/in.json"
  run bash -c 'python3 "$1" < "$2"' _ "$REPO/assistant/hooks/guard.py" "$BATS_TEST_TMPDIR/in.json"
}
bash_hook() { hook Bash "{\"command\":\"$1\"}"; }

# a private tmux server with one idle shell pane; sets PANE
panes() {
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) skip "Windows Git Bash has no tmux" ;; esac
  # a socket path under the test's folder is too long for a Unix socket
  SOCK="$(mktemp -d /tmp/asst.XXXXXX)/s"
  without_bats_fds tmux -S "$SOCK" -f /dev/null new-session -d -s t -x 120 -y 40 'bash --norc --noprofile' >/dev/null 2>&1
  PANE="$(tmux -S "$SOCK" list-panes -F '#{pane_id}')"
  export TMUX="$SOCK,0,0"
}

# bats test_tags=feature:assistant
@test "assistant guard: typing into or closing the assistant's own pane needs self=True" {
  panes
  export ASSISTANT_SELF_PANE="$PANE"
  local c tool args
  for c in "assistant_send|\"pane_ids\":[\"$PANE\"],\"text\":\"hi\"" "assistant_layout|\"action\":\"close\",\"target\":\"$PANE\""; do
    tool="${c%%|*}"; args="${c#*|}"
    echo "case: $tool"
    hook "mcp__assistant__$tool" "{$args}"
    assert_failure 2
    assert_output --partial "is my own pane"
    hook "mcp__assistant__$tool" "{$args,\"self\":true}"
    assert_success
  done
}

# screen_pane <line>...: a second pane that shows these lines and stays open; sets P2 and waits for the last line
screen_pane() {
  printf '%s\n' "$@" > "$BATS_TEST_TMPDIR/screen.txt"
  P2="$(tmux -S "$SOCK" split-window -d -P -F '#{pane_id}' -t "$PANE" "cat '$BATS_TEST_TMPDIR/screen.txt'; exec tail -f /dev/null")"
  wait_until 10 shows "$P2" "${!#}"
}
shows() { tmux -S "$SOCK" capture-pane -p -t "$1" | grep -qF -- "$2"; }
send_hook() { hook mcp__assistant__assistant_send "{\"pane_ids\":[\"$P2\"],$1}"; }
layout_hook() { hook mcp__assistant__assistant_layout "{\"action\":\"close\",\"target\":\"$1\"$2}"; }

# bats test_tags=feature:assistant
@test "assistant guard: force on a pane that is running or waiting on a question needs confirmed=True; on an idle shell it does not" {
  panes
  local last
  for last in "  working (esc to interrupt)" "Ready for me to move windows and start? (y/n)"; do
    echo "case: $last"
    screen_pane "Claude Code v2.1.0" "$last"
    layout_hook "$P2" ',"force":true'
    assert_failure 2
    assert_output --partial "force=True on"
    assert_output --partial "needs confirmed=True"
    layout_hook "$P2" ',"force":true,"confirmed":true'
    assert_success
    tmux -S "$SOCK" kill-pane -t "$P2"
  done
  echo "case: retile"
  screen_pane "Claude Code v2.1.0" "  working (esc to interrupt)"
  hook mcp__assistant__assistant_layout '{"action":"retile","force":true}'
  assert_failure 2
  assert_output --partial "force=True on the retile"
  echo "case: an idle shell"
  layout_hook "$PANE" ',"force":true'
  assert_success
}
