"""Write one transcript and make its folder <cwd>: mksession.py <projects-dir> <session-id> <cwd> "<local time>" [key=value ...] [+ <session-id> ...]
keys: agent mode model name entry (sdk-cli = headless) first (slash command) replies (0 or 1)
      end (text | tool_use | tool_result | thinking | api_error | exit | resumed)
`+` starts the next transcript: several from one start of Python
mksession.py touch "<local time>" <file>...   sets those files' times
mksession.py --serve <fifo> <fifo>            takes such argument lists (each ended by a NUL) from the first fifo, one
      call per opening, and answers `ok` or the error on the second; the list `stop` ends it"""
import json, os, sys, time


def transcript(root, sid, cwd, when, *keys):
    os.makedirs(cwd, exist_ok=True)
    o = dict(agent="worker", mode="auto", model="claude-sonnet-5-5", name="", entry="cli", first="", replies="1", end="text")
    o.update(a.split("=", 1) for a in keys)
    def msg(kind, content, **extra):
        return dict(type=kind, cwd=cwd, entrypoint=o["entry"], message=dict(content=content, **extra))
    def reply(part):
        return msg("assistant", [{"type": part}], model=o["model"])
    def command(c):
        return msg("user", "<command-name>%s</command-name>" % c)
    rows = [{"type": "agent-setting", "agentSetting": o["agent"]},
            {"type": "permission-mode", "permissionMode": o["mode"]}]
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
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":")) + "\n")
    t = time.mktime(time.strptime(when, "%Y-%m-%d %H:%M:%S"))
    os.utime(path, (t, t))


def write(args):
    if args[0] == "touch":                                    # touch "<local time>" <file>...
        t = time.mktime(time.strptime(args[1], "%Y-%m-%d %H:%M:%S"))
        for path in args[2:]:
            os.utime(path, (t, t))
        return
    one = []
    for a in args[1:] + ["+"]:
        if a == "+":
            transcript(args[0], *one)
            one = []
        else:
            one.append(a)


if sys.argv[1] == "--serve":                                  # one process for a whole test file
    req, ans = sys.argv[2:]
    while True:
        with open(req) as f:                                  # waits for the next call
            args = f.read().split("\0")[:-1]
        if args == ["stop"]:
            break
        try:
            write(args)
            said = "ok"
        except Exception as e:
            said = repr(e)
        with open(ans, "w") as f:
            f.write(said + "\n")
else:
    write(sys.argv[1:])
