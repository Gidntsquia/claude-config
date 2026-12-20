#!/usr/bin/env python3
"""Write session transcripts, and give each the folder its session worked in.

mksession.py <projects-dir> <session-id> <cwd> "<local time>" [key=value ...] [+ <session-id> ...]
  keys: agent mode model name
        entry    cli, or sdk-cli for a headless session
        first    a slash command in place of the first message
        replies  0 or 1
        end      text | tool_use | tool_result | thinking | api_error | exit | resumed
  `+` starts the next transcript: several from one start of Python
"""

import json
import os
import sys
import time


def transcript(root, sid, cwd, when, *keys):
    os.makedirs(cwd, exist_ok=True)
    o = {
        "agent": "worker",
        "mode": "auto",
        "model": "claude-sonnet-5-5",
        "name": "",
        "entry": "cli",
        "first": "",
        "replies": "1",
        "end": "text",
    }
    o.update(a.split("=", 1) for a in keys)

    def msg(kind, content, **extra):
        return {"type": kind, "cwd": cwd, "entrypoint": o["entry"], "message": {"content": content, **extra}}

    def reply(part):
        return msg("assistant", [{"type": part}], model=o["model"])

    def command(c):
        return msg("user", "<command-name>%s</command-name>" % c)

    rows = [
        {"type": "agent-setting", "agentSetting": o["agent"]},
        {"type": "permission-mode", "permissionMode": o["mode"]},
    ]
    if o["name"]:
        rows.append({"type": "agent-name", "agentName": o["name"]})
    rows.append(command(o["first"]) if o["first"] else msg("user", "please do the thing"))
    if o["replies"] != "0":
        rows.append(reply("text"))
        end = o["end"]
        if end in ("tool_use", "thinking"):
            rows.append(reply(end))
        elif end == "tool_result":
            rows += [reply("tool_use"), msg("user", [{"type": "tool_result"}])]
        elif end == "api_error":
            rows.append({"type": "system", "subtype": "api_error", "cwd": cwd})
        elif end in ("exit", "resumed"):
            rows.append(command("/exit"))
            if end == "resumed":
                rows.append(reply("text"))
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
