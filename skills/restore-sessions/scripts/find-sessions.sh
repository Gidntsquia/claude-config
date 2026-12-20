#!/usr/bin/env bash
# usage: find-sessions.sh <stop-time> [projects-dir] [--since <time>]
# Lists the Claude Code sessions a WSL/Windows stop killed: a top-level <projects-dir>/<project>/<id>.jsonl counts if
#  (a) its mtime is within [stop - 60 min, stop + 5 s] ("recent"), or
#  (b) Claude's process file <sessions-dir>/<pid>.json for it survived (deleted on a clean exit), last written in
#      [since, stop + 5 s] ("open at stop"). since = --since (the stopped boot's start), else stop - 24 h.
# projects-dir defaults to $RS_PROJECTS or ~/.claude/projects. sessions-dir is $RS_SESSIONS, else ~/.claude/sessions
# unless a projects dir was given (tests): then (b) is off. Ignores <id>/subagents/ and memory/.
# A session whose last prompt was /exit (or /quit) was closed on purpose and is never listed.
# Prints one TSV line per candidate, oldest mtime first:
#   session-id  cwd  agent  model  permission-mode  mid-task(yes/no)  mtime-ET  transcript-path  why(recent|open at stop)
#   name  entrypoint  first-command  replies
# name = the session's --name (Claude shows it on the prompt box instead of the agent), entrypoint = cli for an
# interactive session (sdk-* = a headless `claude -p` run), first-command = the slash command of the first prompt
# (e.g. /restore-sessions; empty if it was plain text), replies = Claude replies in it. plan.sh filters on these.
# cwd is the directory the session was started in (its project folder), not where it last cd'ed: resuming
# elsewhere makes Claude continue in a new session under another project folder.
# Times are anything `date -d` reads, e.g. '2026-10-15 04:56:11' (local = ET) or 'Thu 2026-10-15 04:56:11 EDT'.
set -euo pipefail
pos=() since=""
# value <flags left> <flag>: a flag given last has no value
value() { [ "$1" -ge 2 ] || { echo "find-sessions.sh: $2 needs a value" >&2; exit 2; }; }
while [ $# -gt 0 ]; do
  case "$1" in
    --since) value $# "$1"; since="$2"; shift 2 ;;
    -h|--help) sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) pos+=("$1"); shift ;;
  esac
done
[ ${#pos[@]} -ge 1 ] || { sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
stop=$(date -d "${pos[0]}" +%s) || { echo "find-sessions: cannot read stop time: ${pos[0]}" >&2; exit 2; }
if [ -n "$since" ]; then
  since=$(date -d "$since" +%s) || { echo "find-sessions: cannot read --since time" >&2; exit 2; }
else
  since=$((stop - 86400))
fi
sess="${RS_SESSIONS:-}"
if [ -z "$sess" ] && [ ${#pos[@]} -lt 2 ] && [ -z "${RS_PROJECTS:-}" ]; then sess="$HOME/.claude/sessions"; fi
dir="${pos[1]:-${RS_PROJECTS:-$HOME/.claude/projects}}"
[ -d "$dir" ] || { echo "find-sessions: no such projects dir: $dir" >&2; exit 2; }
dir=$(CDPATH= cd -- "$dir" && pwd -P)   # absolute, so no path ever starts with '-'

python3 -I - "$stop" "$dir" "$since" "$sess" <<'PY'
import glob, json, os, re, sys, time
stop, root, since, sessdir = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]
lo, hi = stop - 3600, stop + 5
CONV = {"user", "assistant", "system"}
END_SUBTYPES_MIDTASK = {"api_error"}           # a turn that died while retrying counts as mid-task

def parts(msg):
    c = (msg or {}).get("content")
    return [p for p in c if isinstance(p, dict)] if isinstance(c, list) else []

def scan(path):
    cwd = agent = model = mode = name = entry = first = ""
    replies, prompted = 0, False
    exited = False                             # last prompt was /exit or /quit
    last = None                                # last conversation entry (user/assistant/system)
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not isinstance(d, dict):
                continue
            t = d.get("type")
            if d.get("cwd") and not cwd:
                cwd = d["cwd"]                 # first cwd = where the session was started
            if d.get("entrypoint") and not entry:
                entry = d["entrypoint"]
            if t == "agent-setting":
                agent = d.get("agentSetting") or ""
            elif t == "agent-name":
                name = d.get("agentName") or name
            elif t == "permission-mode":
                mode = d.get("permissionMode") or ""
            if t == "assistant":
                m = (d.get("message") or {}).get("model") or ""
                if m and m != "<synthetic>":
                    model = m
                    replies += 1
            if t in CONV:
                last = d
                c = (d.get("message") or {}).get("content")
                if t == "user" and not prompted and isinstance(c, str) and not c.lstrip().startswith(("<local-command-", "<command-name>/clear<")):
                    prompted = True
                    m = re.search(r"<command-name>(/[^<]+)</command-name>", c)
                    first = m.group(1) if m else ""
                if t == "user" and isinstance(c, str) and ("<command-name>/exit</command-name>" in c or "<command-name>/quit</command-name>" in c):
                    exited = True
                elif t == "assistant" or (t == "user" and not (isinstance(c, str) and c.lstrip().startswith("<local-command-"))):
                    exited = False             # the session went on after the /exit (e.g. resumed)
    mid = "no"
    if last is not None:
        t = last.get("type")
        kinds = {p.get("type") for p in parts(last.get("message"))}
        if t == "user" and "tool_result" in kinds:
            mid = "yes"
        elif t == "assistant" and ("tool_use" in kinds or (kinds and kinds <= {"thinking", "redacted_thinking"})):
            mid = "yes"
        elif t == "system" and last.get("subtype") in END_SUBTYPES_MIDTASK:
            mid = "yes"
    return cwd, agent, model, mode, mid, exited, name, entry, first, replies

rows = {}
for proj in sorted(os.listdir(root)):
    pdir = os.path.join(root, proj)
    if proj == "memory" or not os.path.isdir(pdir):
        continue
    for name in os.listdir(pdir):
        p = os.path.join(pdir, name)
        if not name.endswith(".jsonl") or not os.path.isfile(p):
            continue                           # <id>/subagents/ and memory/ are directories: skipped
        mt = os.stat(p).st_mtime
        if lo <= mt <= hi:
            rows[name[:-6]] = (mt, p, "recent")

def alive(d):
    try:
        with open("/proc/%d/stat" % int(d.get("pid")), encoding="utf-8") as fh:
            return fh.read().rsplit(")", 1)[1].split()[19] == str(d.get("procStart"))
    except (OSError, ValueError, TypeError, IndexError):
        return False

if sessdir and os.path.isdir(sessdir):
    for f in glob.glob(os.path.join(sessdir, "*.json")):
        try:
            fmt = os.stat(f).st_mtime
            d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        sid = d.get("sessionId") if isinstance(d, dict) else None
        if not sid or sid in rows or not (since <= fmt <= hi) or d.get("kind", "interactive") != "interactive" or alive(d):
            continue
        hits = glob.glob(os.path.join(root, "*", sid + ".jsonl"))
        if hits:
            rows[sid] = (os.stat(hits[0]).st_mtime, hits[0], "open at stop")

for sid, (mt, p, why) in sorted(rows.items(), key=lambda kv: kv[1][0]):
    cwd, agent, model, mode, mid, exited, name, entry, first, replies = scan(p)
    if exited:
        continue
    stamp = time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(mt))
    print("\t".join([sid, cwd, agent, model, mode, mid, stamp, p, why, name.replace("\t", " "), entry, first, str(replies)]))
PY
