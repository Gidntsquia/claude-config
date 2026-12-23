#!/usr/bin/env python3
"""close_session.py <pid> <pane id>: ends the Claude session of that process once its turn is over, leaving a shell.

restore.py starts it when the user asked for the session they type in to go. The pane stays: when Claude is the pane's
own program, a new shell is started in it.
"""

import os
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from live_claude import HOME_FOLDER, is_alive, read_process
from live_tmux import tmux

GIVE_UP_AFTER = 600  # seconds
IDLE_LOOKS = 3  # half a second apart


def wait_for_turn_end(path):
    """The process once it has been idle for a few looks in a row; None when it ended or stayed busy."""
    idle, until = 0, time.monotonic() + GIVE_UP_AFTER
    while idle < IDLE_LOOKS and time.monotonic() < until:
        time.sleep(0.5)
        process = read_process(path)
        if not process or not is_alive(process):
            return None
        idle = idle + 1 if process.status == "idle" else 0
    return process if idle == IDLE_LOOKS else None


def main():
    pid, pane = sys.argv[1:]
    process = wait_for_turn_end(HOME_FOLDER / f"{pid}.json") if pid.isdigit() else None
    if not process:
        return
    is_panes_program = pane and (tmux("display", "-p", "-t", pane, "#{pane_pid}") or "").strip() == pid
    if is_panes_program:
        tmux("set-option", "-p", "-t", pane, "remain-on-exit", "on")
    os.kill(process.pid, signal.SIGTERM)  # Claude ends in order, as at a shutdown
    if is_panes_program:
        for _ in range(40):
            if (tmux("display", "-p", "-t", pane, "#{pane_dead}") or "").strip() == "1":
                tmux("respawn-pane", "-t", pane)
                break
            time.sleep(0.25)
        tmux("set-option", "-p", "-u", "-t", pane, "remain-on-exit")


if __name__ == "__main__":
    main()
