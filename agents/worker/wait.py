#!/usr/bin/env python3
"""The worker's wait reminder: a hook that tells a worker to stop waiting on a command and go on building.

agents/worker.md and game/worker.md start it after a Bash call that ended (`PostToolUse`) and after one that failed
(`PostToolUseFailure`). It reads the hook's JSON on stdin and prints a reminder as the hook's `additionalContext`,
which Claude Code puts beside the tool result, in two cases: a foreground command that ran LONG_S seconds or more,
and a foreground command that slept or polled (`sleep`, `watch`, `tail -f`, `gh run watch`) for WAIT_S or more.
A command started in the background gets none, because that is what the reminder asks for, and neither does a
subagent's call (it carries `agent_id`): the plan checker and the helpers have their own rules.

It refuses nothing. A hook that fails must not disturb the build: on any error it prints nothing and exits 0.
"""

import json
import os
import re
import sys

EVENTS = {"PostToolUse", "PostToolUseFailure"}
LONG_S = float(
    os.environ.get("WORKER_WAIT_LONG_S") or 60
)  # a foreground command this long could have run behind the build
WAIT_S = float(os.environ.get("WORKER_WAIT_SLEEP_S") or 5)  # a sleep or poll this long is waiting, not a settle
# a command word that waits: after the start, a separator, `do`/`then` or an opening bracket
WAITS = re.compile(
    r"(?:^|[;&|({\n]|\bdo\b|\bthen\b)\s*(?:sleep\s+[\d.$]|watch\s|tail\s+(?:-\w*\s+)*-\w*[fF]\b|gh\s+run\s+watch\b)"
)
GO_ON = (
    "Start a run like this once, with run_in_background, and go on building something that touches neither the files "
    "under test nor what the run uses. With nothing left to build, end the turn and go on at the completion notice; "
    "read the result before the hand-off."
)


def reminder(data):
    """the reminder for this hook input, or None"""
    if data.get("hook_event_name") not in EVENTS or data.get("tool_name") != "Bash" or data.get("agent_id"):
        return None
    asked = data.get("tool_input") or {}
    answer = data.get("tool_response")
    answer = answer if isinstance(answer, dict) else {}
    if asked.get("run_in_background") or answer.get("backgroundTaskId"):
        return None
    ms = data.get("duration_ms")
    took = float(ms) / 1000 if isinstance(ms, (int, float)) else None
    if WAITS.search(str(asked.get("command") or "")) and (took is None or took >= WAIT_S):
        length = "" if took is None else f" for {took:.0f} s"
        return f"worker reminder: that command slept or polled in the foreground{length}; wait with neither. {GO_ON}"
    if took is not None and took >= LONG_S:
        return f"worker reminder: that command ran {took:.0f} s in the foreground. {GO_ON}"
    return None


def main():
    try:
        data = json.load(sys.stdin)
        text = reminder(data)
        if text:
            print(
                json.dumps(
                    {"hookSpecificOutput": {"hookEventName": data["hook_event_name"], "additionalContext": text}}
                )
            )
    except Exception:  # noqa: BLE001, S110 - see the last paragraph above
        pass


if __name__ == "__main__":
    main()
