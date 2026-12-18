#!/usr/bin/env bats
# The assistant agent's guard hook (assistant/hooks/guard.py) and the server code it reads panes with.
# The `mcp` package is the stand-in in test/fixtures/mcp-stub.
# The cases that read real tmux panes are in test/machine/assistant.bats.

load ../helpers/common
load ../helpers/pyhost

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
setup_file() { pyhost_start; }
teardown_file() { pyhost_stop; }

setup() {
  temp_home
  native_home
  mkdir -p "$TEST_HOME/.claude/skills" "$TEST_HOME/bin"
  ln -s "$REPO/skills/run-agent" "$TEST_HOME/.claude/skills/run-agent"
  # no claude here: `claude agents --json` fails and the server reads the screen
  export ASSISTANT_CLAUDE_BIN="$TEST_HOME/bin/no-claude" ASSISTANT_FILES="$TEST_HOME/files"
  export PYTHONPATH="$REPO/test/fixtures/mcp-stub" PYTHONDONTWRITEBYTECODE=1
  unset TMUX TMUX_PANE ASSISTANT_SELF_PANE ASSISTANT_GUARD_LOG
}

# hook <tool name> <tool input as JSON>: run the guard as Claude Code does
hook() {
  printf '{"tool_name":"%s","tool_input":%s}' "$1" "$2" > "$BATS_TEST_TMPDIR/in.json"
  run bash -c 'python3 "$1" < "$2"' _ "$REPO/assistant/hooks/guard.py" "$BATS_TEST_TMPDIR/in.json"
}
bash_hook() { hook Bash "{\"command\":\"$1\"}"; }


# bats test_tags=feature:assistant
@test "assistant guard: tmux commands that only read are allowed" {
  for c in "tmux list-panes -a" "tmux -S /tmp/x capture-pane -p" "tmux display-message -p ok" "git status"; do
    bash_hook "$c"
    assert_success
    assert_output ""
  done
}

# bats test_tags=feature:assistant
@test "assistant guard: typing into a pane from the shell is blocked and names assistant_send" {
  bash_hook "tmux send-keys -t %1 hello Enter"
  assert_failure 2
  assert_output --partial "blocked: \`tmux send-keys\` is not run from the shell"
  assert_output --partial "assistant_send"
}

# bats test_tags=feature:assistant
@test "assistant guard: starting and closing panes from the shell are blocked, wrapped or chained too" {
  bash_hook "tmux split-window -h"
  assert_failure 2
  assert_output --partial "assistant_launch"
  bash_hook "ls; /opt/homebrew/bin/tmux kill-pane -t %2"
  assert_failure 2
  assert_output --partial "assistant_layout"
  bash_hook "bash -c 'tmux kill-server'"
  assert_failure 2
  bash_hook "tmux list-panes \\\; kill-server"
  assert_failure 2
  assert_output --partial "a chained tmux command"
}

# bats test_tags=feature:assistant
@test "assistant guard: background commands are blocked and point at assistant_schedule" {
  hook Bash '{"command":"echo hi","run_in_background":true}'
  assert_failure 2
  assert_output --partial "assistant_schedule"
}

# bats test_tags=feature:assistant
@test "assistant guard: a forced launch needs confirmed=True" {
  hook mcp__assistant__assistant_launch '{"agent":"worker","force":true}'
  assert_failure 2
  assert_output --partial "needs confirmed=True"
  hook mcp__assistant__assistant_launch '{"agent":"worker","force":true,"confirmed":true}'
  assert_success
  hook mcp__assistant__assistant_launch '{"agent":"worker"}'
  assert_success
}

# bats test_tags=feature:assistant
@test "assistant guard: other tools and unreadable input are let through" {
  hook Read '{"file_path":"/etc/hosts"}'
  assert_success
  run bash -c 'echo not-json | python3 "$1"' _ "$REPO/assistant/hooks/guard.py"
  assert_success
}

# bats test_tags=feature:assistant
@test "assistant server: the projects root is \$ASSISTANT_FILES, else projects in claude-config.json, else files in the home folder" {
  mkdir -p "$TEST_HOME/files" "$TEST_HOME/env-root" "$TEST_HOME/cfg-root"
  root() {
    python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("a", sys.argv[1]); a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
print(a.FILES)' "$REPO/assistant/mcp/server.py"
  }
  unset ASSISTANT_FILES
  run root; assert_success; assert_output "$TEST_HOME/files"
  printf '{"projects": "%s"}\n' "$TEST_HOME/cfg-root" > "$TEST_HOME/.claude/claude-config.json"
  run root; assert_success; assert_output "$TEST_HOME/cfg-root"
  export ASSISTANT_FILES="$TEST_HOME/env-root"
  run root; assert_success; assert_output "$TEST_HOME/env-root"
  unset ASSISTANT_FILES
  printf '{"projects": "%s"}\n' "$TEST_HOME/missing" > "$TEST_HOME/.claude/claude-config.json"
  run root; assert_success; assert_output "$TEST_HOME/files"
}

# bats test_tags=feature:assistant
@test "assistant server: a folder written in Git Bash form on Windows is opened through cygpath" {
  # Windows Python cannot open /c/... or /tmp/...; the path is read from a file, because Git Bash rewrites
  # such a path when it is an argument. Off Windows a stand-in cygpath answers; on Windows the real one does.
  local real="$TEST_HOME/real"
  mkdir -p "$real"
  printf '#!/bin/sh\n[ "$1" = -m ] && [ "$2" = /gitbash/files ] && echo "%s"\n' "$real" > "$TEST_HOME/bin/cygpath"
  chmod +x "$TEST_HOME/bin/cygpath"
  opens() {
    printf '%s' "$1" > "$BATS_TEST_TMPDIR/path.txt"
    PATH="$TEST_HOME/bin:$PATH" python3 -c '
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = m.native(open(sys.argv[2], encoding="utf-8").read(), windows=(sys.argv[3] == "windows"))
print(p if sys.argv[4:] else os.path.isdir(p))' "$REPO/assistant/mcp/server.py" "$BATS_TEST_TMPDIR/path.txt" "${@:2}"
  }
  run opens "$real" windows; assert_success; assert_output True
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac
  run opens /gitbash/files windows; assert_success; assert_output True
  run opens /gitbash/files windows show; assert_success; assert_output "$real"
  # off Windows a path stays as written
  run opens /gitbash/files linux show; assert_success; assert_output /gitbash/files
}

# bats test_tags=feature:assistant
@test "assistant server: on Windows the projects root is spelled with forward slashes, as install.sh writes it" {
  spelled() {
    python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(m.slashed(sys.argv[2] + chr(92) + "files", windows=(sys.argv[3] == "windows")))' "$REPO/assistant/mcp/server.py" "$@"
  }
  run spelled "C:/a/b" windows; assert_success; assert_output "C:/a/b/files"
  run spelled "name" linux; assert_success; assert_output 'name\files'
}
