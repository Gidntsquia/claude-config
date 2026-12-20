#!/usr/bin/env bash
# Stand-in run-agent.sh for the autopilot tests: records what it was asked to start and answers as the real one
# does when it takes the pane.
echo "$*" >> "$FAKE_CTL/run-agent"
[ -e "$FAKE_CTL/run-agent.fail" ] && {
  echo "not inside tmux; run this in a terminal instead: run-agent $2"
  exit 1
}
echo "this pane now asks to confirm: $2"
