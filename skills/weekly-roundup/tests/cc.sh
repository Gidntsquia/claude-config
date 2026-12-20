#!/usr/bin/env bash
# Runs INSIDE a container. cc.sh <logfile> <prompt>: drives interactive claude (the Artifact tool is not
# available in headless mode) in a tmux session, waits for /tmp/cc.done, prints its content (a URL).
set -u
LOG="$1"
PROMPT="$2"
DONE=/tmp/cc.done
export IS_SANDBOX=1 # claude refuses --dangerously-skip-permissions as root without this
# The driving claude gets its own config dir so its sessions don't land in ~/.claude/projects (they would be
# counted as Misc by gather_data). Skills and state.json stay shared through a symlink.
export CLAUDE_CONFIG_DIR=/root/.claude-driver

make_config() {
  mkdir -p "$CLAUDE_CONFIG_DIR"
  ln -sfn /root/.claude/skills "$CLAUDE_CONFIG_DIR/skills"
  cp /root/.claude/.credentials.json "$CLAUDE_CONFIG_DIR/.credentials.json"
  chmod 600 "$CLAUDE_CONFIG_DIR/.credentials.json"
  if [ ! -f "$CLAUDE_CONFIG_DIR/.claude.json" ] && [ -f /root/.claude.json ]; then
    cp /root/.claude.json "$CLAUDE_CONFIG_DIR/.claude.json"
  fi
  python3 - << 'EOF'
import json
import os
from pathlib import Path

path = Path(os.environ["CLAUDE_CONFIG_DIR"], ".claude.json")
config = json.loads(path.read_text()) if path.exists() else {}
config["bypassPermissionsModeAccepted"] = True
config["hasCompletedOnboarding"] = True
config.setdefault("projects", {}).setdefault("/root", {})["hasTrustDialogAccepted"] = True
path.write_text(json.dumps(config))
EOF
}

# the trust and bypass dialogs are answered ("Yes" is the 2nd option) until the input box is there
wait_for_input_box() {
  local pane
  for _ in $(seq 1 60); do
    pane=$(tmux capture-pane -p -t cc 2> /dev/null)
    case "$pane" in
      *'Yes, I accept'* | *'Yes, I trust'*)
        tmux send-keys -t cc Down
        sleep 0.5
        tmux send-keys -t cc Enter
        ;;
      *'? for shortcuts'* | *'❯ Try'* | *'bypass permissions on'*) return ;;
    esac
    sleep 2
  done
}

# 20 minutes at most
wait_for_answer() {
  for _ in $(seq 1 400); do
    [ -s "$DONE" ] && return
    sleep 3
  done
}

main() {
  make_config
  : > "$LOG" # a container has many calls; check.py reads one call's log
  rm -f "$DONE"
  tmux kill-server 2> /dev/null
  cd /root || exit 1
  tmux new-session -d -s cc -x 220 -y 60 "claude --dangerously-skip-permissions" # must keep a TTY (no pipe)
  tmux pipe-pane -t cc "cat >> '$LOG'"
  wait_for_input_box
  tmux send-keys -t cc -l "$PROMPT When completely finished, run in Bash: echo '<the URL asked for, or DONE>' > $DONE  (that file must be the very last thing you write)."
  sleep 1
  tmux send-keys -t cc Enter
  wait_for_answer
  sleep 2
  tmux capture-pane -p -S -200 -t cc >> "$LOG" 2> /dev/null
  tmux send-keys -t cc "/exit" Enter
  sleep 3
  tmux kill-server 2> /dev/null
  [ -s "$DONE" ] && tr -d '\r' < "$DONE" | tail -1
}

main
