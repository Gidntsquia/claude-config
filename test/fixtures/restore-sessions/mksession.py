#!/usr/bin/env python3
"""Write session transcripts, and give each the folder its session worked in.

mksession.py <projects-dir> <session-id> <cwd> "<local time>" [key=value ...] [+ <session-id> ...]
  keys: agent, mode, and end: text | tool_use (it stopped in the middle of a task)
  `+` starts the next transcript: several from one start of Python
"""

import json
import os
import sys
import time


def transcript(root, sid, cwd, when, *keys):
    os.makedirs(cwd, exist_ok=True)
    given = {"agent": "worker", "mode": "auto", "end": "text", **dict(key.split("=", 1) for key in keys)}

    def message(kind, content, **extra):
        return {"type": kind, "cwd": cwd, "entrypoint": "cli", "message": {"content": content, **extra}}

    def reply(part):
        return message("assistant", [{"type": part}], model="claude-sonnet-5-5")

    rows = [
        {"type": "agent-setting", "agentSetting": given["agent"]},
        {"type": "permission-mode", "permissionMode": given["mode"]},
        message("user", "please do the thing"),
        reply("text"),
    ]
    if given["end"] == "tool_use":
        rows.append(reply("tool_use"))
    folder = os.path.join(root, cwd.replace("/", "-"))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, sid + ".jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":")) + "\n")
    t = time.mktime(time.strptime(when, "%Y-%m-%d %H:%M:%S"))
    os.utime(path, (t, t))


def main():
    root, *rest = sys.argv[1:]
    one = []
    for word in [*rest, "+"]:
        if word == "+":
            transcript(root, *one)
            one = []
        else:
            one.append(word)


if __name__ == "__main__":
    main()
