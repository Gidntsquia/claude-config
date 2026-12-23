#!/usr/bin/env bash
# Runs INSIDE a container. cc.sh <logfile> <prompt>: drives interactive claude (the Artifact tool is not
# available in headless mode) in a tmux session, waits for /tmp/cc.done, prints its content (a URL).
#   cc.sh --by-hand            that claude in this terminal, for you to type in
#   cc.sh --login | --logout   a login of the container's own, for publishing when the token cannot
#   cc.sh --clean              forgets earlier sessions and keeps the login
set -u
DONE=/tmp/cc.done
export IS_SANDBOX=1 # claude refuses --dangerously-skip-permissions as root without this
# The driving claude gets its own config dir so its sessions don't land in ~/.claude/projects (they would be
# counted as Misc by gather_data). Skills and state.json stay shared through a symlink.
export CLAUDE_CONFIG_DIR=/root/.claude-driver
LOGIN="$CLAUDE_CONFIG_DIR/.credentials.json" # written by `cc.sh --login` only

# use_token: run.sh's setup token, unless the container has its own login (the variable would win over it)
use_token() {
  [ ! -s "$LOGIN" ] || return 0
  CLAUDE_CODE_OAUTH_TOKEN="$(cat /root/.oauth-token)"
  export CLAUDE_CODE_OAUTH_TOKEN
}

make_config() {
  mkdir -p "$CLAUDE_CONFIG_DIR"
  ln -sfn /root/.claude/skills "$CLAUDE_CONFIG_DIR/skills"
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

# drive <logfile> <prompt>
drive() {
  LOG="$1"
  make_config
  use_token
  : > "$LOG" # a container has many calls; check.py reads one call's log
  rm -f "$DONE"
  tmux kill-server 2> /dev/null
  cd /root || exit 1
  tmux new-session -d -s cc -x 220 -y 60 "claude --dangerously-skip-permissions" # must keep a TTY (no pipe)
  tmux pipe-pane -t cc "cat >> '$LOG'"
  wait_for_input_box
  tmux send-keys -t cc -l "$2 When completely finished, run in Bash: echo '<the URL asked for, or DONE>' > $DONE  (that file must be the very last thing you write)."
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

by_hand() {
  make_config
  use_token
  cd /root || exit 1
  exec claude --dangerously-skip-permissions
}

case "$1" in
  --by-hand) by_hand ;;
  --login) make_config && claude auth login ;;
  --logout) claude auth logout ;;
  --clean) find "$CLAUDE_CONFIG_DIR" -mindepth 1 -maxdepth 1 ! -name "${LOGIN##*/}" -exec rm -rf {} + ;;
  *) drive "$@" ;;
esac
