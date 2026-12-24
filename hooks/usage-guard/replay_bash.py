#!/usr/bin/env python3
"""Offline replay for usage-guard: feed the Bash/Monitor commands a worker really ran through the hook and count
what it would have allowed and blocked. Nothing is launched: PATH holding only a fake `claude` that exits 99 and
leaves a marker (the replay fails if it is ever run), the clock set to each command's own timestamp.

  replay_bash.py --blocked [<guard log>] [--since YYYY-MM-DD] [--show YYYY-MM-DD] [--reading <percent>] [-v]
                            every BLOCK and ASK line of the guard's log (default ~/.cache/claude-guard/log) through
                            today's hook: the full command and folder from ~/.claude/projects, the real home's guarded
                            paths, counts and log in a scratch folder. Prints per rule how many stopped then and stop
                            now, split by what a person who read them called them (fixtures/stops-read.tsv), then one
                            row per stop since --show (default: this month; -v: all). --reading 25: each stop is
                            replayed with a fresh usage reading of 25% (both windows) on file, and a last line
                            says how many of the harmless and of the true stops remain
  replay_bash.py <claude project log dir> [--all] [-v]
Default: the commands that mention agent-replay's run.sh, scene.sh or drive.py (the Nov 5-7 assistant-agent runs).
--all: every Bash/Monitor command in the logs (the false-block check); -v prints one row per command.
Exit 1 when under 90% of the full-suite `run.sh -j >=3` commands are blocked, or when the fake claude was run.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo
from datetime import datetime

HERE = os.path.dirname(os.path.realpath(__file__))
PICK = re.compile(r"\b(run\.sh|scene\.sh|drive\.py)\b")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1.*?\n\2\b", re.S)


def commands(logdir):
    seen, rows = set(), []
    for path in sorted(glob.glob(os.path.join(logdir, "**", "*.jsonl"), recursive=True)):
        for line in open(path, errors="ignore"):
            if '"tool_use"' not in line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            content = (rec.get("message") or {}).get("content")
            for b in content if isinstance(content, list) else []:
                if b.get("type") == "tool_use" and b.get("name") in ("Bash", "Monitor") and b.get("id") not in seen:
                    seen.add(b.get("id"))
                    cmd = (b.get("input") or {}).get("command") or ""
                    if cmd and rec.get("timestamp"):
                        rows.append((rec["timestamp"], rec.get("cwd") or "", b["name"], cmd, b["input"]))
    return sorted(rows, key=lambda r: r[0])


def full_suite_j(cmd, cwd=""):
    """N when the command itself runs the whole suite at -j N >= 3 (run.sh with -j N, or no -j: the script's default
    of 3, and no scene names), outside heredoc text and comments; else 0"""
    text = HEREDOC.sub("", cmd)
    text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    best = 0
    for seg in re.split(r"[;&|\n()]+", text):
        words = seg.split(">")[0].split()
        while words and (words[0] in ("time", "nohup", "bash", "sh", "do", "then", "-x") or re.fullmatch(r"\w+=\S*", words[0])):
            words = words[1:]
        if not words or not re.search(r"(agent-replay/|^\./|^)run\.sh$", words[0].strip("\"'")):
            continue
        if "agent-replay" not in words[0] and "agent-replay" not in text.split(seg)[0] and not cwd.endswith("agent-replay"):
            continue
        args, j, names, i = words[1:], 3, 0, 0
        while i < len(args):
            if args[i] == "-j" and i + 1 < len(args) and args[i + 1].isdigit():
                j = int(args[i + 1]); i += 2; continue
            if re.fullmatch(r"-j\d+", args[i]):
                j = int(args[i][2:])
            elif not args[i].startswith("-") and not args[i][0].isdigit():
                names += 1
            i += 1
        if names == 0 and j >= 3:
            best = max(best, j)
    return best


RULES = (("guard state (Bash)", lambda t, r: "guard state" in r and t in ("Bash", "Monitor")),
         ("guard state (Edit)", lambda t, r: "guard state" in r),
         ("guarded file", lambda t, r: "guarded file" in r),
         ("own pane", lambda t, r: "own prompt" in r),
         ("budget flags", lambda t, r: " lacks " in r),
         ("at once", lambda t, r: "parallel headless" in r or "subagents running" in r),
         ("big run", lambda t, r: "this takes" in r),
         ("launch plan", lambda t, r: "launch plan" in r),
         ("bigger model", lambda t, r: "runs on" in r),
         ("repeat subagent", lambda t, r: "already dispatched" in r),
         ("30 a day", lambda t, r: "used today" in r))
TOOLS = ("Bash", "Monitor", "Edit", "Write", "NotebookEdit", "MultiEdit", "Agent")
ET = ZoneInfo("America/New_York")


def squash(text):
    return " ".join((text or "").split())


def stops(logfile, since):
    """the BLOCK and ASK lines of the guard's log: (epoch, time text, slug, verdict, used, what, reason)"""
    rows = []
    for line in open(logfile, encoding="utf-8", errors="ignore"):
        f = line.rstrip("\n").split(" | ", 4)
        if len(f) < 5 or f[2] not in ("BLOCK", "ASK") or f[0][:10] < since:
            continue
        cut = f[4].rfind(" | blocked by usage-guard:") if f[2] == "BLOCK" else f[4].rfind(" | ")
        if cut < 0:
            continue
        try:
            when = datetime.strptime(f[0], "%Y-%m-%d %I:%M:%S %p ET").replace(tzinfo=ET).timestamp()
            used = int(f[3].split("/")[0])
        except ValueError:
            continue
        rows.append((when, f[0], f[1], f[2], used, f[4][:cut], f[4][cut + 3:]))
    return rows


def shown(name, ti):
    """a tool call as the guard's log shows it"""
    if name in ("Bash", "Monitor"):
        return squash(ti.get("command"))
    if name == "Agent":
        return squash(f"Agent[{ti.get('subagent_type') or 'default'}] {ti.get('description') or ti.get('prompt') or ''}")
    return f"{name} {ti.get('file_path') or ti.get('notebook_path') or ''}"


def transcript_calls(rows, projects):
    """for each stop, the full tool call in the transcripts: same words at the start, within two minutes"""
    if not rows:
        return {}
    first = min(r[0] for r in rows)
    near = {}          # minute -> stops
    for i, r in enumerate(rows):
        for m in (-2, -1, 0, 1, 2):
            near.setdefault(int(r[0] // 60) + m, []).append(i)
    found = {}
    for path in glob.glob(os.path.join(projects, "**", "*.jsonl"), recursive=True):
        try:
            if os.path.getmtime(path) < first - 120:
                continue
            f = open(path, encoding="utf-8", errors="ignore")
        except OSError:
            continue
        with f:
            for line in f:
                if '"tool_use"' not in line or '"timestamp"' not in line:
                    continue
                try:
                    rec = json.loads(line)
                    t = datetime.fromisoformat(rec["timestamp"].replace("Z", "+00:00")).timestamp()
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
                cand = near.get(int(t // 60))
                content = (rec.get("message") or {}).get("content")
                if not cand or not isinstance(content, list):
                    continue
                for b in content:
                    if not isinstance(b, dict) or b.get("type") != "tool_use" or b.get("name") not in TOOLS:
                        continue
                    ti = b.get("input") or {}
                    text = shown(b["name"], ti)
                    for i in cand:
                        gap = abs(t - rows[i][0])
                        if gap <= 120 and text.startswith(rows[i][5][:45]) and (i not in found or gap < abs(found[i][0] - rows[i][0])):
                            found[i] = (t, b["name"], ti, rec.get("cwd") or "")
    return found


def labels():
    """what a person who read each stop called it: time -> (harmless|true|unclear, note). No file: every stop is unread."""
    out = {}
    try:
        for line in open(os.path.join(HERE, "fixtures", "stops-read.tsv"), encoding="utf-8"):
            f = line.rstrip("\n").split("\t")
            if len(f) >= 2 and not line.startswith("#"):
                out[f[0]] = (f[1], f[2] if len(f) > 2 else "")
    except OSError:
        pass
    return out


def from_git(folder, when, scratch, text=""):
    """a project folder that is gone, as the commit nearest the stop that has it and the scripts `text` names kept
    it, checked out under `scratch`: its scripts only, since what its runs wrote later was not there at the stop
    (a script that skips finished work would launch nothing). None when no commit has it"""
    top = folder
    while top != os.path.dirname(top) and not os.path.isdir(top):
        top = os.path.dirname(top)

    def git(*args, **kw):
        return subprocess.run(["git", "-C", top] + list(args), capture_output=True, **kw)

    def has(commit, path):
        return git("cat-file", "-e", f"{commit}:{path}").returncode == 0

    root = git("rev-parse", "--show-toplevel", text=True).stdout.strip()
    if not root:
        return None
    rel = os.path.relpath(os.path.realpath(folder), os.path.realpath(root)).replace(os.sep, "/")
    seen = [x.split() for x in git("log", "--all", "--format=%H %ct", "--", rel, text=True).stdout.splitlines()]
    seen = [c for c, t in sorted(seen, key=lambda x: abs(int(x[1]) - when))[:40] if has(c, rel)]
    need = sorted(set(re.findall(r"(?<![\w/.-])(?!/)[\w./-]+\.(?:sh|bash|py|js|mjs)\b", text)))[:5]
    best = [c for c in seen if all(has(c, f"{rel}/{n}") for n in need)] or seen
    if not best:
        return None
    out = os.path.join(scratch, best[0])
    if not os.path.isdir(out):
        os.makedirs(out)
        names = [x.split("\t", 1) for x in git("ls-tree", "-r", best[0], rel, text=True).stdout.splitlines()]
        names = [n for mode, n in names if mode.startswith("100755") or re.search(r"\.(sh|bash|py|js|mjs)$", n)]
        tar = git("archive", best[0], *names) if names else None
        if not tar or tar.returncode or subprocess.run(["tar", "-x", "-C", out], input=tar.stdout, capture_output=True).returncode:
            return None
    return os.path.join(out, rel)


SEED = ("import json,os,sys;a=sys.argv[1:];sys.path.insert(0,a[0]);import usage_guard as u;u.G=a[1];u.NOW=float(a[4]);"
        "s=u.slug_of(a[2]);d=u.pdir(s);os.makedirs(os.path.join(d,'plan'),exist_ok=True);"
        "open(os.path.join(d,u.today()+'.count'),'w').write(a[3]+'\\n');"
        "json.dump({'total':1000,'used':0},open(u.plan_path(s,'replay'),'w'));"
        "len(a)>5 and open(os.path.join(a[1],'usage-reading'),'w').write('%s %s %d %d %d\\n'%(a[5],a[5],u.NOW+3600,u.NOW+259200,u.NOW))")


def replay_blocked(logfile, since, show, verbose, reading=None):
    """every stop of the guard's log through today's hook, with the full command of the transcripts and the real
    home's guarded paths; counts and log go to a scratch folder. A table per rule, then the stops since `show`."""
    home = os.path.expanduser("~")
    rows = stops(logfile, since)
    calls = transcript_calls(rows, os.path.join(home, ".claude", "projects"))
    read = labels()
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "bin"))
    marker = os.path.join(tmp, "claude-called")
    with open(os.path.join(tmp, "bin", "claude"), "w") as f:
        f.write(f"#!/bin/sh\necho called >> '{marker}'\nexit 99\n")
    os.chmod(os.path.join(tmp, "bin", "claude"), 0o755)
    env = {"HOME": home, "PATH": os.path.join(tmp, "bin") + os.pathsep + os.path.dirname(sys.executable) + ":/usr/bin:/bin"}
    for k in ("SYSTEMROOT", "TMPDIR", "TEMP", "TMP", "USERPROFILE"):
        if os.environ.get(k):
            env[k] = os.environ[k]
    installed = os.path.dirname(os.path.dirname(os.path.realpath(os.path.join(home, ".claude", "hooks", "usage-guard"))))
    guarded = os.path.join(installed, "hooks", "usage-guard")
    if not os.path.isdir(guarded):
        installed, guarded = os.path.dirname(os.path.dirname(HERE)), HERE
    gone = re.compile(r"(/[^\s\"':;=|<>]+?/" + re.escape(os.path.basename(installed)) + r")(?=[/\s\"'\\]|$)")

    def moved(text):
        """a clone that no longer exists is read as the installed one, so the guarded files of then are the guarded files of now"""
        return gone.sub(lambda m: m.group(1) if os.path.isdir(m.group(1)) else installed, text)

    table, lines, slow = {}, [], 0.0
    for i, (when, stamp, slug, verdict, used, what, reason) in enumerate(rows):
        m = re.match(r"(Write|Edit|NotebookEdit|MultiEdit) (\S+)$", what)
        tool, ti, cwd, note = (m.group(1), {"file_path": m.group(2)}, "", "") if m else ("Bash", {"command": what}, "", "cut")
        if i in calls:
            _, tool, ti, cwd = calls[i]
            note = ""
        elif what.startswith("Agent["):
            tool, ti = "Agent", {"subagent_type": what[6:].split("]")[0], "description": what.split("] ", 1)[-1], "prompt": what}
        ti = json.loads(moved(json.dumps(ti)))
        cwd = moved(cwd)
        if cwd and not os.path.isdir(cwd):
            back = from_git(cwd, when, os.path.join(tmp, "tree"), shown(tool, ti))
            if back:
                cwd, note = back, (note + " from git").strip()
        if not os.path.isdir(cwd):
            note = (note + " folder gone").strip()
            cwd = os.path.join(tmp, "proj", slug)
            os.makedirs(os.path.join(cwd, ".git"), exist_ok=True)
        state = os.path.join(tmp, "state", str(i))
        data = {"hook_event_name": "PreToolUse", "tool_name": tool, "agent_type": "worker", "session_id": "replay",
                "cwd": cwd, "tool_input": ti, "tool_use_id": "t"}
        live = re.search(r"\((\d+) already running\)", reason)
        t0 = datetime.now()
        subprocess.run([sys.executable, "-c", SEED, HERE, state, cwd, str(used), str(when)] + ([str(reading)] if reading is not None else []), env=env, capture_output=True)
        p = subprocess.run([sys.executable, os.path.join(HERE, "usage_guard.py"), "--now", str(when), "--live",
                            live.group(1) if live else "0", "--state", state, "--guarded", guarded],
                           input=json.dumps(data), capture_output=True, text=True, env=env, encoding="utf-8")
        slow = max(slow, (datetime.now() - t0).total_seconds())
        now = "stops" if p.returncode == 2 else ("asks" if '"ask"' in p.stdout else ("passes" if p.returncode == 0 else f"error {p.returncode}"))
        out = [x for x in p.stderr.strip().splitlines() if x.strip()]
        counted = re.search(r"usage-guard: (\d+)/\d+ used today", p.stdout)
        if now == "passes" and counted and int(counted.group(1)) > used:
            note = (note + f" +{int(counted.group(1)) - used} launch").strip()
        rule = next((name for name, test in RULES if test(tool, reason)), "other")
        label, why = read.get(stamp, ("unread", ""))
        row = table.setdefault(rule, {})
        row[(label, "then")] = row.get((label, "then"), 0) + 1
        row[(label, now)] = row.get((label, now), 0) + 1
        if stamp[:10] >= show or verbose or now.startswith("error"):
            lines.append(f"{stamp[:22]}  {slug[:14]:14} {rule:18} {label:8} {now:6} {note:18} {squash(shown(tool, ti))[:70]}")
            if why:
                lines.append(f"{'':24}read as: {why}")
            if now == "stops":
                lines.append(f"{'':24}{out[0][:150] if out else ''}")
                lines.append(f"{'':24}last line: {out[-1][:150] if len(out) > 1 else '(none)'}")
            elif now.startswith("error"):
                lines.append(f"{'':24}{p.stderr.strip()[-300:]}")
    kinds = [k for k in ("harmless", "true", "unclear", "unread") if any((k, "then") in r for r in table.values())]
    print(f"{len(rows)} stops in {logfile}" + (f" since {since}" if since != "0000" else "")
          + f"; {len(calls)} found in the transcripts with their full command\n")
    head = f"{'rule':20} {'stops then':>10} {'stops now':>10}" + "".join(f" {k + ' then>now':>18}" for k in kinds)
    print(head + "\n" + "-" * len(head))
    total = {}
    for name in [n for n, _ in RULES] + ["other"]:
        r = table.get(name)
        if not r:
            continue
        for k, v in r.items():
            total[k] = total.get(k, 0) + v
        then, stay = sum(v for k, v in r.items() if k[1] == "then"), sum(v for k, v in r.items() if k[1] == "stops")
        print(f"{name:20} {then:>10} {stay:>10}" + "".join(f" {str(r.get((k, 'then'), 0)) + ' > ' + str(r.get((k, 'stops'), 0)):>18}" for k in kinds))
    then, stay = sum(v for k, v in total.items() if k[1] == "then"), sum(v for k, v in total.items() if k[1] == "stops")
    print("-" * len(head) + f"\n{'all':20} {then:>10} {stay:>10}"
          + "".join(f" {str(total.get((k, 'then'), 0)) + ' > ' + str(total.get((k, 'stops'), 0)):>18}" for k in kinds))
    print("\nthen>now: how many stopped then > how many of those today's guard still stops. harmless, true and unclear are\n"
          "from hooks/usage-guard/fixtures/stops-read.tsv (a person read each stop); unread: no line for that stop there.")
    if reading is not None:
        print(f"\nwith a usage reading of {reading}%: {total.get(('harmless', 'stops'), 0)} of {total.get(('harmless', 'then'), 0)} harmless stops "
              f"and {total.get(('true', 'stops'), 0)} of {total.get(('true', 'then'), 0)} true stops remain")
    if lines:
        print(f"\n{'when (ET)':22}  {'project':14} {'rule':18} {'read as':8} {'now':6} {'':18} command")
        print("\n".join(lines))
    called = os.path.exists(marker)
    print(f"\nslowest hook call {slow * 1000:.0f} ms" + ("; FAKE CLAUDE WAS RUN" if called else "; nothing was launched"))
    subprocess.run(["rm", "-rf", tmp])
    return 1 if called else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--blocked" in sys.argv:
        i = sys.argv.index("--blocked")
        named = sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith("-") else None

        def opt(name, default):
            return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default

        return replay_blocked(named or os.path.join(os.path.expanduser("~"), ".cache", "claude-guard", "log"),
                              opt("--since", "0000"), opt("--show", datetime.now(ET).strftime("%Y-%m-01")), "-v" in sys.argv,
                              opt("--reading", None))
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    every, verbose = "--all" in sys.argv, "-v" in sys.argv
    rows = commands(args[0])
    if not every:
        rows = [r for r in rows if PICK.search(r[3])]
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "bin"))
    marker = os.path.join(tmp, "claude-called")
    with open(os.path.join(tmp, "bin", "claude"), "w") as f:
        f.write(f"#!/bin/sh\necho called >> '{marker}'\nexit 99\n")
    os.chmod(os.path.join(tmp, "bin", "claude"), 0o755)
    py = os.path.dirname(sys.executable)
    env = {"HOME": tmp, "PATH": os.path.join(tmp, "bin") + os.pathsep + py + ":/usr/bin:/bin"}
    allowed = blocked = suites = suites_blocked = 0
    why, worst = {}, 0.0
    for ts, cwd, tool, cmd, ti in rows:
        epoch = datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
        data = {"hook_event_name": "PreToolUse", "tool_name": tool, "agent_type": "worker", "session_id": "replay",
                "cwd": cwd if os.path.isdir(cwd) else tmp, "tool_input": ti}
        t0 = datetime.now()
        p = subprocess.run([sys.executable, os.path.join(HERE, "usage_guard.py"), "--now", str(epoch), "--live", "0"],
                           input=json.dumps(data), capture_output=True, text=True, env=env)
        worst = max(worst, (datetime.now() - t0).total_seconds())
        n = full_suite_j(cmd, cwd)
        suites += bool(n)
        if p.returncode == 2:
            blocked += 1
            suites_blocked += bool(n)
            m = re.search(r"usage-guard: (\d+ parallel|\d+/\d+ (?:headless )?launches|guard state|this takes|.*lacks)", p.stderr)
            kind = {"p": "R3 parallel", "l": "R5 daily cap", "g": "R6 guard state"}.get((m.group(1).split()[-1][0] if m else "?"), "R4 flags")
            if m and "lacks" in m.group(1):
                kind = "R4 flags"
            if m and m.group(1) == "this takes":
                kind = "R11 big run, asked once"
            why[kind] = why.get(kind, 0) + 1
        elif p.returncode == 0:
            allowed += 1
        else:
            print(f"hook error {p.returncode}: {p.stderr.strip()[:300]}\n  on: {cmd[:200]!r}")
            blocked += 1
            why["hook error"] = why.get("hook error", 0) + 1
        if verbose or (n and p.returncode != 2):
            flag = "BLOCK" if p.returncode == 2 else "allow"
            print(f"{flag}  {ts[:16]}  {'suite -j %d' % n if n else '':11} {' '.join(cmd.split())[:110]}")
            if verbose and p.returncode == 2:
                print(f"       {p.stderr.strip()[:150]}")
    called = os.path.exists(marker)
    days = sorted({r[0][:10] for r in rows})
    print(f"replayed {len(rows)} commands ({days[0] if days else '-'} to {days[-1] if days else '-'} UTC): "
          f"{allowed} allowed, {blocked} blocked " + (str(dict(sorted(why.items()))) if why else ""))
    print(f"full-suite runs at -j >= 3: {suites_blocked}/{suites} blocked"
          + (f" ({100 * suites_blocked / suites:.0f}%)" if suites else "") + f"; slowest hook call {worst * 1000:.0f} ms"
          + ("; FAKE CLAUDE WAS RUN" if called else "; fake claude never run"))
    subprocess.run(["rm", "-rf", tmp])
    if called or (not every and suites and suites_blocked / suites < 0.9):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
