#!/usr/bin/env python3
"""The researcher's look-up count: a hook that shows a researcher `look-ups used N` after each of its tool calls.

agents/researcher.md starts it after a tool call that ended (`PostToolUse`) and after one that failed
(`PostToolUseFailure`), for every tool but Write. It reads the hook's JSON on stdin, adds one to the count kept for
that researcher (one file per session and agent under the temp folder) and prints the count as the hook's
`additionalContext`, which Claude Code puts beside the tool result. The budget is in the brief, so the line names
only the count: briefs name different budgets, and the researcher's prompt says what to do at which count.

A hook that fails must not stop a look-up: on any error it prints nothing and exits 0, and the researcher then
keeps the count itself, as its prompt says.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

# the tool calls that are no look-up: the research file's Write and the report handed back to the planner
NOT_COUNTED = {"Write", "SubagentHandback"}
EVENTS = {"PostToolUse", "PostToolUseFailure"}


def state_folder():
    return Path(os.environ.get("RESEARCHER_LOOKUPS_DIR") or Path(tempfile.gettempdir()) / "researcher-lookups")


def safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(name))[:80] or "none"


def count_one(path):
    """add one mark to the file and return how many it holds now. The append and the offset after it are one step of
    the system, so two calls that end together get two different numbers."""
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, b"x")
        return os.lseek(fd, 0, os.SEEK_CUR) or os.fstat(fd).st_size
    finally:
        os.close(fd)


def main():
    try:
        data = json.load(sys.stdin)
        event = data.get("hook_event_name")
        if event not in EVENTS or data.get("tool_name") in NOT_COUNTED:
            return
        folder = state_folder()
        folder.mkdir(parents=True, exist_ok=True)
        n = count_one(folder / f"{safe(data.get('session_id'))}-{safe(data.get('agent_id', 'main'))}")
        out = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": f"look-ups used {n}"}}
        print(json.dumps(out))
    except Exception:  # noqa: BLE001, S110 - see the last paragraph above
        pass


if __name__ == "__main__":
    main()
