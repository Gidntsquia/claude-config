#!/usr/bin/env python3
"""The guard suite's hook calls in one python process: the guard is imported once and its hook() runs per case.

usage: hook_driver.py <guard folder> <request file> <reply file>      (started once by suite.sh as a coprocess)
Per case the suite writes the request file (NUL-separated: working directory, agent type or -, tool, cwd, session,
agent id, event, live count, number of fields, the `key=value` fields, then extra hook arguments such as
`--now <epoch>`) and sends one line on stdin. The driver builds the same hook JSON hooks/usage-guard/test.sh
builds, runs the hook with it as stdin, writes what the hook printed (stdout and stderr together) to the reply
file and answers with the exit status on one line.
"""

import hashlib
import io
import json
import os
import sys
import traceback

sys.path.insert(0, sys.argv[1])
import usage_guard as ug


def hook_json(at, tool, cwd, session, aid, event, fields):
    ti = {}
    for f in fields:
        k, v = f.split("=", 1)
        ti[k] = True if v == "@true" else v
    d = {
        "hook_event_name": event,
        "session_id": session,
        "cwd": cwd,
        "tool_name": tool,
        "tool_input": ti,
        "tool_use_id": "toolu_" + hashlib.sha1(json.dumps(ti, sort_keys=True).encode()).hexdigest()[:16],
    }
    if at != "-":
        d["agent_type"] = at
    if aid:
        d["agent_id"] = aid
    if event not in ("PreToolUse", "PostToolUse"):
        d.pop("tool_name")
        d.pop("tool_input")
    return json.dumps(d)


def one(args):
    pwd, at, tool, cwd, session, aid, event, live, n = args[:9]
    n = int(n)
    fields, extra = args[9 : 9 + n], args[9 + n :]
    os.chdir(pwd)
    ug.NOW, ug.LIVE = None, int(live)
    env = {}
    guarded = ug.GUARDED
    while extra:
        a = extra.pop(0)
        if a == "--now":
            ug.NOW = float(extra.pop(0))
        elif a == "--env":
            k, _, v = extra.pop(0).partition("=")
            env[k] = os.environ.get(k)
            os.environ[k] = v
        elif a == "--guarded":
            ug.GUARDED = os.path.realpath(extra.pop(0))
            del ug._ROOTS[:]
    said = io.StringIO()
    keep = sys.stdin, sys.stdout, sys.stderr
    sys.stdin, sys.stdout, sys.stderr = io.StringIO(hook_json(at, tool, cwd, session, aid, event, fields)), said, said
    try:
        rc = ug.hook() or 0
    except SystemExit as e:
        if e.code is None:
            rc = 0
        else:
            rc = e.code if isinstance(e.code, int) else 1
    except Exception:  # noqa: BLE001  a crash is the case's result, as it is for a real process
        traceback.print_exc(file=said)
        rc = 1
    finally:
        sys.stdin, sys.stdout, sys.stderr = keep
        if guarded != ug.GUARDED:
            ug.GUARDED = guarded
            del ug._ROOTS[:]
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    return rc, said.getvalue()


def main():
    request, reply = sys.argv[2:4]
    inp, out = sys.stdin, sys.stdout
    while inp.readline():
        with open(request, "rb") as f:
            args = f.read().decode("utf-8").split("\0")[:-1]
        rc, said = one(args)
        with open(reply, "w", encoding="utf-8") as f:
            f.write(said)
        out.write(f"{rc}\n")
        out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
