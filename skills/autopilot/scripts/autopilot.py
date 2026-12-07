#!/usr/bin/env python3
"""autopilot.py: the steps of an unattended run, one subcommand each, one status line each (see autopilot.sh).

A run lives in <project>/plans/auto/<run-id>/: DIRECTIVE.md, criteria.json, state.json, ASSUMED.md, NOTDONE.md,
JUDGE.md, jobs/ (pid, done and wait files), logs/, results/ (check output), checks/ (checker findings), findings/
(what each builder gets in the next round), judge/, gallery/ (the app's real outputs on the merged branch), report/. Worktrees are outside the project, under
$AUTOPILOT_HOME/wt/<project>-<run-id>/ (default ~/.claude/autopilot), so criteria and checks are never inside one.

Jobs (b<k> a builder, k<k> the checker of builder k, j the judge, m the merge, g the gallery) run detached in their own process
group and are known by their files, so an orchestrator that died loses nothing: `status` reads the files again.
There is no time, round or cost limit on a run. A single check command is stopped after AUTOPILOT_CHECK_TIMEOUT
seconds (default 1800) and counts as failed, so one hung command cannot hold a run for ever.

Env: AUTOPILOT_HOME, AUTOPILOT_CLAUDE (the claude binary; tests use a stand-in), AUTOPILOT_CLAUDE_FLAGS (extra
claude flags), AUTOPILOT_STALL_MIN (15), AUTOPILOT_POLL (5 s), AUTOPILOT_PHONE_SHOT, AUTOPILOT_RESET_IN (tests:
seconds until the usage reset), AUTOPILOT_CHECK_TIMEOUT, AUTOPILOT_RUN_AGENT (run-agent.sh), AUTOPILOT_PROJECTS (the
folder of interactive session logs, default ~/.claude/projects). Stdlib only; Python 3.8+.
"""
import argparse
import datetime
import glob
import hashlib
import html
import json
import os
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import textwrap
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.realpath(__file__))
SH = os.path.join(HERE, "autopilot.sh")
ME = os.path.realpath(__file__)
POLL = float(os.environ.get("AUTOPILOT_POLL", "5"))
WAIT = POLL / 5  # the fixed waits below are these seconds at the default poll and shrink with it (tests set 0.1)
CHECK_TIMEOUT = float(os.environ.get("AUTOPILOT_CHECK_TIMEOUT", "1800"))
LIMIT_RE = re.compile(r"usage limit|hit your limit|limit reached|out of (extra )?usage|rate.?limit", re.I)
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SCREEN_RE = re.compile(r"^(url|html|md|text) \S")
ALLOW_RULE = "Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)"
SHORT_MAX, WHAT_WORDS, INPUT_WORDS, SCREENS_MAX, TITLE_WORDS = 60, 25, 40, 10, 8
SCREEN_H = 844   # one phone screen, css px
HEADLESS = ["--permission-mode", "auto", "--permission-prompts", "none", "--output-format", "stream-json", "--verbose"]

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass


# ------------------------------------------------------------------------------------------------ small helpers
def say(line, code=0):
    print(" ".join(str(line).split()))
    sys.exit(code)


def die(line):
    say(line, 1)


def read(path, default=""):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return default


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def append(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def git_ok(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True).returncode == 0


def et(ts=None):
    """a clock time in US Eastern, e.g. 9:40 PM ET"""
    ts = time.time() if ts is None else ts
    try:
        from zoneinfo import ZoneInfo
        d = datetime.datetime.fromtimestamp(ts, ZoneInfo("America/New_York"))
    except Exception:  # noqa: BLE001  (no zone data: Windows without tzdata)
        d = datetime.datetime.fromtimestamp(ts, datetime.timezone(datetime.timedelta(hours=-5)))
    return f"{d.strftime('%I').lstrip('0')}:{d.strftime('%M %p')} ET"


def clip(s, n=44):
    s = " ".join(str(s).split())
    if len(s) <= n:
        return s
    cut = s[: n - 1]
    if " " in cut[n // 2:]:   # end on a whole word when one ends in the second half
        cut = cut[: cut.rindex(" ")]
    return cut.rstrip(" ,;:") + "…"


def mins(seconds):
    return f"{int(seconds // 60)}m"


def span(seconds):
    """a run's length for the report: "14 min" under an hour, "2 h 5 min" from an hour on; never less than 1 min"""
    m = max(1, round(seconds / 60))
    return f"{m} min" if m < 60 else f"{m // 60} h {m % 60} min"


# ------------------------------------------------------------------------------------------------ runs and state
def project_root(cwd):
    try:
        common = git(cwd, "rev-parse", "--git-common-dir")
    except (RuntimeError, OSError):
        die(f"refused: {cwd} is not inside a git repository")
    if not os.path.isabs(common):
        common = os.path.join(cwd, common)
    return os.path.dirname(os.path.realpath(common))


def find_run(name):
    env = os.environ.get("AUTOPILOT_RUN_DIR")
    if not name and env:
        return env
    if name and os.path.isfile(os.path.join(name, "state.json")):
        return os.path.realpath(name)
    base = os.path.join(project_root(os.getcwd()), "plans", "auto")
    if name:
        d = os.path.join(base, name)
        if not os.path.isfile(os.path.join(d, "state.json")):
            die(f"no run {name} under {base}")
        return d
    runs = sorted(d for d in glob.glob(os.path.join(base, "*")) if os.path.isfile(os.path.join(d, "state.json")))
    open_ = [d for d in runs if not json.loads(read(os.path.join(d, "state.json"), "{}")).get("reported")]
    pick = runs if len(runs) == 1 else open_
    if len(pick) != 1:
        die(f"name the run with --run <id>: {len(open_)} unfinished of {len(runs)} under {base}")
    return pick[0]


def load(run):
    return json.loads(read(os.path.join(run, "state.json"), "{}"))


def save(run, st):
    write(os.path.join(run, "state.json"), json.dumps(st, indent=1) + "\n")


def criteria(run, strict=False):
    """(criteria, error). strict: what a new run needs before it starts (`short` on each, a gallery); a run started
    before those fields existed still loads without them."""
    try:
        data = json.loads(read(os.path.join(run, "criteria.json")))
    except ValueError as e:
        return None, f"criteria.json is not JSON ({e})"
    items = data.get("criteria") if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        return None, "criteria.json holds no criteria list"
    seen = set()
    for c in items:
        if not isinstance(c, dict):
            return None, "a criterion is not an object"
        cid = str(c.get("id", ""))
        if not ID_RE.match(cid) or cid in seen:
            return None, f"criterion id {cid!r} is missing, repeated or not lower-case letters, digits, - and _"
        seen.add(cid)
        if not str(c.get("text", "")).strip():
            return None, f"{cid} has no text"
        check, screen = str(c.get("check") or "").strip(), str(c.get("screen") or "").strip()
        if not check and not screen:
            return None, f"{cid} has no check command and no screen capture"
        if screen and not SCREEN_RE.match(screen):
            return None, f"{cid}: screen is '<url|html|md|text> <source>', not {screen!r}"
        if not isinstance(c.get("passes"), bool):
            return None, f"{cid}: passes is true or false"
        if "model" in c and not isinstance(c["model"], bool):
            return None, f"{cid}: model is true or false"
        short = " ".join(str(c.get("short") or "").split())
        if strict and not short:
            return None, f"{cid} has no short (what the report prints for it, {SHORT_MAX} characters at most)"
        if len(short) > SHORT_MAX:
            return None, f"{cid}: short is {len(short)} characters; {SHORT_MAX} at most"
    gal = data.get("gallery") if isinstance(data, dict) else None
    if strict and not gal:
        return None, "criteria.json has no gallery (1 to 4 items: title, input, screen)"
    if gal is not None:
        if not isinstance(gal, list) or not 1 <= len(gal) <= 4:
            return None, "gallery is a list of 1 to 4 items"
        for i, g in enumerate(gal, 1):
            if not isinstance(g, dict):
                return None, f"gallery item {i} is not an object"
            title, text = (" ".join(str(g.get(k) or "").split()) for k in ("title", "input"))
            if not title or len(title) > SHORT_MAX:
                return None, f"gallery item {i}: title is 1 to {SHORT_MAX} characters"
            if not text or len(text.split()) > INPUT_WORDS:
                return None, f"gallery item {i}: input is the text given to the app, 1 to {INPUT_WORDS} words"
            if not SCREEN_RE.match(str(g.get("screen") or "").strip()):
                return None, f"gallery item {i}: screen is '<url|html|md|text> <source>' of the output"
    return items, ""


def gallery_items(run):
    try:
        data = json.loads(read(os.path.join(run, "criteria.json")))
    except ValueError:
        return []
    gal = data.get("gallery") if isinstance(data, dict) else None
    return gal if isinstance(gal, list) else []


def crit_hash(items, gallery=None):
    """a fingerprint of everything but `passes`; the newer fields count only where present, so a run started before
    they existed keeps its fingerprint"""
    core = []
    for c in items:
        d = {k: str(c.get(k) or "") for k in ("id", "text", "check", "screen", "serve")}
        if c.get("short"):
            d["short"] = str(c["short"])
        if c.get("model"):
            d["model"] = "true"
        core.append(d)
    if gallery:
        core = {"criteria": core, "gallery": [{k: str(g.get(k) or "") for k in ("title", "input", "screen", "run", "serve")} for g in gallery]}
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()


def frozen(run, st):
    """the criteria as fixed at the start; a later edit of anything but `passes` stops the run's commands"""
    items, err = criteria(run)
    if err:
        die(f"refused: {err}")
    if st.get("criteria_sha") and crit_hash(items, gallery_items(run)) != st["criteria_sha"]:
        die("refused: criteria.json changed after the start (only `passes` may change); restore it")
    return items


def wt_root(st):
    home = os.environ.get("AUTOPILOT_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "autopilot")
    return os.path.join(home, "wt", f"{os.path.basename(st['project'])}-{st['run']}")


def wt(st, name):
    return os.path.join(wt_root(st), name)


def branch(st, k):
    return f"auto/{st['run']}/b{k}"


def dirty(cwd):
    return [l for l in git(cwd, "status", "--porcelain").splitlines() if l.strip()]


# ------------------------------------------------------------------------------------------------ checks
def phone_shot():
    for p in (os.environ.get("AUTOPILOT_PHONE_SHOT"),
              os.path.join(os.path.expanduser("~"), ".claude", "local-tools", "phone-shot.sh"),
              os.path.join(HERE, "..", "..", "..", "local-tools", "common", "phone-shot.sh")):
        if p and os.path.isfile(p):
            return p
    return ""


def png_size(path):
    try:
        with open(path, "rb") as f:
            b = f.read(24)
        return "%dx%d" % struct.unpack(">II", b[16:24])
    except (OSError, struct.error):
        return "unreadable"


def kill_group(pid, wait=3.0):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pid, sig)
        except OSError:
            return
        end = time.time() + wait
        while time.time() < end:
            try:
                os.killpg(pid, 0)
            except OSError:
                return
            time.sleep(0.1)


def start_server(serve, screen, cwd, env, logfile):
    """start a criterion's or gallery item's `serve` command and wait until its url answers (30 s at most)"""
    server = subprocess.Popen(["bash", "-c", serve], cwd=cwd, stdin=subprocess.DEVNULL, env=env,
                              stdout=open(logfile, "wb"), stderr=subprocess.STDOUT, start_new_session=True)
    url = screen.split(" ", 1)[1] if screen.startswith("url ") else ""
    end = time.time() + 30
    while url and time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2).close()
            break
        except Exception:  # noqa: BLE001
            time.sleep(0.5 * WAIT)
    if not url:
        time.sleep(1 * WAIT)
    return server


def run_command(cmd, cwd, env, outfile):
    """(exit code, error) of one bash command, its output in outfile; stopped after CHECK_TIMEOUT seconds"""
    with open(outfile, "wb") as f:
        p = subprocess.Popen(["bash", "-c", cmd], cwd=cwd, stdin=subprocess.DEVNULL, stdout=f,
                             stderr=subprocess.STDOUT, env=env, start_new_session=True)
        try:
            return p.wait(timeout=CHECK_TIMEOUT), ""
        except subprocess.TimeoutExpired:
            kill_group(p.pid)
            return 124, f"no end after {int(CHECK_TIMEOUT)} s"


def run_checks(run, items, cwd, label):
    """run every criterion's check (and screen capture) in cwd; results go to results/<label>.json"""
    out_dir = os.path.join(run, "results")
    os.makedirs(out_dir, exist_ok=True)
    results = []
    for c in items:
        cid = c["id"]
        check, screen, serve = (str(c.get(k) or "").strip() for k in ("check", "screen", "serve"))
        r = {"id": cid, "exit": 0, "pass": True, "error": "", "tail": "", "seconds": 0, "screens": [], "screen_error": ""}
        outfile = os.path.join(out_dir, f"{label}.{cid}.txt")
        env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
        t0 = time.time()
        server = None
        if serve:
            server = start_server(serve, screen, cwd, env, outfile + ".serve")
        try:
            if check:
                # a check that asks a model is run up to 3 times and passes on 2, so one unlucky answer decides nothing
                need, tries, good, bad = (2, 3, 0, 0) if c.get("model") is True else (1, 1, 0, 0)
                while good < need and bad <= tries - need:
                    r["exit"], r["error"] = run_command(check, cwd, env, outfile)
                    good, bad = good + (r["exit"] == 0), bad + (r["exit"] != 0)
                if c.get("model") is True:
                    r["runs"], r["passed_runs"] = good + bad, good
                    if good >= need:
                        r["exit"] = 0
                text = read(outfile)
                lines = [l for l in text.splitlines() if l.strip()]
                r["tail"] = clip(lines[-1], 200) if lines else ""
                if r["exit"] in (126, 127) or (r["exit"] == 2 and "syntax error" in text):
                    r["error"] = r["tail"] or f"exit {r['exit']}"
                r["pass"] = r["exit"] == 0
            if screen and r["pass"]:
                tool = phone_shot()
                kind, src = screen.split(" ", 1)
                if not tool:
                    r["pass"], r["error"] = False, "phone-shot.sh is not installed"
                else:
                    base = os.path.join(out_dir, f"{label}.{cid}")
                    for old in glob.glob(base + "*.png"):
                        os.remove(old)
                    s = subprocess.run([tool, base, kind, *shlex.split(src)], cwd=cwd, capture_output=True, text=True)
                    r["screens"] = sorted(glob.glob(base + "*.png"))
                    if s.returncode != 0 or not r["screens"]:
                        r["pass"] = False
                        r["screen_error"] = clip((s.stdout + s.stderr).strip().splitlines()[-1] if (s.stdout + s.stderr).strip() else "no picture", 200)
        finally:
            if server:
                kill_group(server.pid)
        r["seconds"] = round(time.time() - t0, 1)
        r["output"] = outfile if check else ""
        results.append(r)
    write(os.path.join(out_dir, f"{label}.json"), json.dumps(results, indent=1) + "\n")
    return results


def passed(results):
    return sum(1 for r in results if r["pass"])


def failing(results):
    return ", ".join(f"{r['id']} ({r['screen_error'] or 'exit ' + str(r['exit'])})" for r in results if not r["pass"])


def checkout(st, name, sha):
    """a clean detached checkout of sha outside the project; any earlier one of that name is replaced"""
    path = wt(st, name)
    drop_checkout(st, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for attempt in (1, 2, 3, 4):   # jobs start side by side, and git locks its worktree list for a moment
        try:
            git(st["project"], "worktree", "add", "--detach", path, sha)
            break
        except RuntimeError:
            if attempt == 4:
                raise
            time.sleep(0.5 * attempt * WAIT)
    return path


def drop_checkout(st, name):
    path = wt(st, name)
    if os.path.isdir(path):
        git(st["project"], "worktree", "remove", "--force", path, check=False)
        shutil.rmtree(path, ignore_errors=True)
    git(st["project"], "worktree", "prune", check=False)


def results_md(items, results):
    by = {r["id"]: r for r in results}
    lines = []
    for c in items:
        r = by.get(c["id"], {})
        lines.append(f"- {c['id']}: {'pass' if r.get('pass') else 'FAIL'}: {c['text']}")
        if c.get("check"):
            lines.append(f"  check: `{c['check']}` (exit {r.get('exit')}, {r.get('seconds')} s); last output: {r.get('tail') or 'none'}")
            if not r.get("pass") and r.get("output"):
                tail = read(r["output"]).splitlines()[-40:]
                lines += ["  output, last lines:", "  ```"] + ["  " + l for l in tail] + ["  ```"]
        if c.get("screen"):
            lines.append(f"  screen: {c['screen']}: {', '.join(r.get('screens') or []) or r.get('screen_error') or 'not taken'}")
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------ jobs
def jf(run, job, rnd, ext):
    return os.path.join(run, "jobs", f"{job}.r{rnd}.{ext}")


def alive(pid):
    try:
        os.kill(pid, 0)
    except (OSError, ValueError):
        return False
    try:
        out = subprocess.run(["ps", "-p", str(pid), "-o", "args="], capture_output=True, text=True).stdout
    except OSError:
        return True
    return "autopilot" in out


def logs_of(run, job, rnd):
    def attempt(p):
        m = re.search(r"\.a(\d+)\.log$", p)
        return int(m.group(1)) if m else 0
    return sorted(glob.glob(os.path.join(run, "logs", f"{job}.r{rnd}.a*.log")), key=attempt)


def stall_min(st):
    return float(os.environ.get("AUTOPILOT_STALL_MIN") or st.get("stall_min") or 15)


def job_state(run, st, job, rnd):
    """(state, detail): idle, running, waiting (for the usage reset), stalled, exited (no done marker) or done"""
    if os.path.exists(jf(run, job, rnd, "done")):
        return "done", read(jf(run, job, rnd, "done")).strip()
    pid = read(jf(run, job, rnd, "pid")).strip()
    if not pid:
        return "idle", ""
    logs = logs_of(run, job, rnd)
    quiet = time.time() - os.path.getmtime(logs[-1]) if logs else 0
    if alive(int(pid)):
        until = read(jf(run, job, rnd, "wait")).strip()
        if until and float(until) > time.time():
            return "waiting", f"usage reset {et(float(until))}"
        if quiet >= stall_min(st) * 60:
            return "stalled", f"silent {mins(quiet)}"
        return "running", f"quiet {mins(quiet)}"
    code = read(jf(run, job, rnd, "exit")).strip()
    return "exited", f"exit {code}" if code else "killed"


def kill_job(run, job, rnd):
    pid = read(jf(run, job, rnd, "pid")).strip()
    if pid and alive(int(pid)):
        kill_group(int(pid))


def spawn(run, st, job, restart=False):
    rnd = st["round"]
    state, detail = job_state(run, st, job, rnd)
    if state == "done":
        return f"{job}: already done ({clip(detail, 40)})"
    if state in ("running", "waiting") and not restart:
        return f"{job}: already running ({detail})"
    if state != "idle" and not restart:
        return f"{job}: {state} ({detail}); add --restart to start it again"
    again = state != "idle"
    if again:
        kill_job(run, job, rnd)
        st["restarts"] = st.get("restarts", 0) + 1
        st.setdefault("restarted", {})[f"{job}.r{rnd}"] = st.get("restarted", {}).get(f"{job}.r{rnd}", 0) + 1
        save(run, st)
    for ext in ("exit", "wait"):
        if os.path.exists(jf(run, job, rnd, ext)):
            os.remove(jf(run, job, rnd, ext))
    attempt = len(logs_of(run, job, rnd)) + 1
    log = os.path.join(run, "logs", f"{job}.r{rnd}.a{attempt}.log")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    os.makedirs(os.path.join(run, "jobs"), exist_ok=True)
    with open(log, "ab") as f:
        p = subprocess.Popen([sys.executable, ME, "_job", run, job, str(rnd), str(attempt)], stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, start_new_session=True, close_fds=True,
                             cwd=st["project"])
    write(jf(run, job, rnd, "pid"), str(p.pid))
    return f"{job}: {'restarted' if again else 'started'} (pid {p.pid}, attempt {attempt}, log {os.path.relpath(log, st['project'])})"


def note(text):
    print(f"autopilot: {et()} {text}", flush=True)


class Beat:
    """touch the job's log every 30 s while the script itself works, so only a silent claude reads as stalled"""

    def __init__(self, log):
        self.log, self.stop = log, threading.Event()

    def __enter__(self):
        def loop():
            while not self.stop.wait(30):
                try:
                    os.utime(self.log, None)
                except OSError:
                    pass
        threading.Thread(target=loop, daemon=True).start()
        return self

    def __exit__(self, *a):
        self.stop.set()


def reset_time():
    """epoch of the next usage-window reset: run-agent's reader when it is installed beside this skill, else now + 5 h"""
    if os.environ.get("AUTOPILOT_RESET_IN"):
        return time.time() + float(os.environ["AUTOPILOT_RESET_IN"])
    parse = os.path.join(HERE, "..", "..", "run-agent", "scripts", "parse.py")
    try:
        out = subprocess.run([sys.executable, parse, "--window-reset"], capture_output=True, text=True, timeout=60).stdout
        ts = float(out.split("\t")[0])
        if ts > time.time():
            return ts + 60
    except Exception:  # noqa: BLE001
        pass
    return time.time() + 5 * 3600


def last_result(log, start):
    """(result event or {}, the other text) of what claude wrote to the log from byte `start` on"""
    with open(log, "rb") as f:
        f.seek(start)
        text = f.read().decode("utf-8", "replace")
    result, other = {}, []
    for line in text.splitlines():
        if line.startswith("autopilot:"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            other.append(line)
            continue
        if isinstance(ev, dict) and ev.get("type") == "result":
            result = ev
    return result, "\n".join(other[-20:])


def run_claude(run, st, job, rnd, agent, prompt, cwd, log):
    """one headless claude; at the usage limit wait for the reset and start it again. Returns the result text."""
    limit_file = os.path.join(run, "jobs", "limit")
    again = False
    while True:
        until = float(read(limit_file, "0").strip() or 0)
        if until > time.time():
            write(jf(run, job, rnd, "wait"), str(until))
            note(f"{job}: waiting for the usage reset at {et(until)}")
            while time.time() < until:
                time.sleep(min(30, max(0.2, until - time.time())))
            os.remove(jf(run, job, rnd, "wait"))
        text = prompt + ("\n\nYou were stopped at the usage limit and started again: read `git status` and "
                         "`git log` first, then go on." if again else "")
        cmd = [os.environ.get("AUTOPILOT_CLAUDE") or "claude", "-p", text, "--agent", agent, *HEADLESS,
               *shlex.split(os.environ.get("AUTOPILOT_CLAUDE_FLAGS", ""))]
        env = dict(os.environ, AUTOPILOT_RUN_DIR=run, AUTOPILOT_JOB=job, AUTOPILOT_ROUND=str(rnd), AUTOPILOT_SH=SH)
        start = os.path.getsize(log)
        note(f"{job}: claude --agent {agent} starts in {cwd}")
        try:
            with open(log, "ab") as f:
                rc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
        except OSError as e:
            note(f"{job}: claude did not start: {e}")
            return None
        result, other = last_result(log, start)
        for d in result.get("permission_denials") or []:
            what = d.get("tool_input", {})
            what = what.get("command") or what.get("file_path") or json.dumps(what)
            assumed(run, job, f"refused: {d.get('tool_name', 'tool')} `{clip(what, 160)}`")
        said = str(result.get("result") or "")
        if (rc != 0 or result.get("is_error")) and LIMIT_RE.search(said + "\n" + other):
            until = reset_time()
            write(limit_file, str(until))
            append(os.path.join(run, "jobs", "limit.log"), f"{job} r{rnd} {int(time.time())} until {int(until)}\n")
            note(f"{job}: usage limit; reset {et(until)}")
            again = True
            continue
        note(f"{job}: claude ended with exit {rc}")
        return said


def crit_list(items, sh):
    lines = []
    for c in items:
        lines.append(f"- {c['id']}: {c['text']}")
        if c.get("check"):
            lines.append(f"  check: `{c['check']}`")
        if c.get("serve"):
            lines.append(f"  started first and stopped after: `{c['serve']}`")
        if c.get("screen"):
            lines.append(f"  screen capture: {c['screen']}")
    return "\n".join(lines)


def job_builder(run, st, items, k, rnd, attempt, log):
    q = shlex.quote(SH)
    prompt = (f"Run {st['run']}, builder b{k} of {st['builders']}, round {rnd}. This folder is your worktree, on branch "
              f"{branch(st, k)}, started from {st['base'][:10]}.\n\n## Directive\n\n{read(os.path.join(run, 'DIRECTIVE.md')).strip()}\n\n"
              f"## Criteria\n\nEach is decided by its check, run from the top of this folder in a clean checkout.\n\n{crit_list(items, q)}\n\n"
              f"## Commands\n\n- `{q} self-check` runs every check here and prints which fail.\n"
              f"- `{q} finish --what \"<what you built, {WHAT_WORDS} words at most>\" --start \"<the command that starts it>\"` "
              f"records your committed work as done; run it last. The user reads both first, and the checker fails a build where either is untrue.\n"
              f"- `{q} assume \"<text>\"` records a refused action or a point you settled yourself; add `--not-done` for a part of the directive you left unbuilt.\n")
    found = read(os.path.join(run, "findings", f"b{k}.r{rnd - 1}.md")).strip()
    if found:
        prompt += f"\n## Findings from round {rnd - 1}\n\n{found[:12000]}\n"
    if attempt > 1:
        prompt += "\nYou were started again after a stall or a crash: read `git status` and `git log` first, then go on.\n"
    run_claude(run, st, f"b{k}", rnd, "builder", prompt, wt(st, f"b{k}"), log)


def job_checker(run, st, items, k, rnd, log):
    sha = read(jf(run, f"b{k}", rnd, "done")).strip().split()[0]
    with Beat(log):
        co = checkout(st, f"c{k}", sha)
        note(f"k{k}: checks of b{k} at {sha[:10]} in a clean checkout {co}")
        results = run_checks(run, items, co, f"b{k}.r{rnd}")
    summary = results_md(items, results)
    head = f"# Check of b{k}, round {rnd}, commit {sha[:10]}\n\n## Commands, run in a clean checkout\n\n{summary}\n"
    out = os.path.join(run, "checks", f"b{k}.r{rnd}.md")
    if passed(results) < len(results):
        # a failed command decides it; the checker session is kept for builds whose commands all pass
        write(out, head + f"\nverdict: fail ({failing(results)})\n")
        verdict = "fail"
    else:
        what = build_says(run, k, rnd)
        prompt = (f"Run {st['run']}: check build b{k}, round {rnd}. This folder is a clean checkout of its commit {sha[:10]}; "
                  f"the builder started from {st['base'][:10]} (`git diff {st['base'][:10]} HEAD` is its whole change).\n\n"
                  f"## Directive\n\n{read(os.path.join(run, 'DIRECTIVE.md')).strip()}\n\n## Criteria and what their commands gave here\n\n"
                  f"{summary}\n\n## What the builder says it built\n\n- What: {what.get('what') or 'not given'}\n"
                  f"- Start command: `{what.get('start') or 'not given'}`\n\nRun the start command here; fail the build when it does not "
                  f"start what the first line describes, or when that line is untrue.\n\n"
                  f"Write each reason to fail as one line `finding: <one sentence the user can read>`, and each thing the user should "
                  f"know that does not fail the build as `note: <one sentence>`. End with one line: `verdict: pass` or `verdict: fail`.\n")
        said = run_claude(run, st, f"k{k}", rnd, "checker", prompt, co, log)
        m = re.findall(r"(?mi)^\W*verdict:\s*(pass|fail)\b", said or "")
        if not m:
            note(f"k{k}: the checker gave no verdict line")
            drop_checkout(st, f"c{k}")
            return
        verdict = m[-1].lower()
        write(out, head + f"\n## Checker\n\n{said.strip()}\n")
    drop_checkout(st, f"c{k}")
    write(jf(run, f"k{k}", rnd, "done"), verdict)


def out_of_round(run, k, rnd):
    """"dropped" (after stalls), "stopped" (another build passed first) or "" for a build still in the round"""
    for word in ("dropped", "stopped"):
        if os.path.exists(jf(run, f"b{k}", rnd, word)):
            return word
    return ""


def passers(run, st, rnd):
    return [k for k in range(1, st["builders"] + 1)
            if not out_of_round(run, k, rnd) and read(jf(run, f"k{k}", rnd, "done")).strip() == "pass"]


def build_says(run, k, rnd):
    """what build k said of itself at `finish`: {"what": ..., "start": ...}, empty for a run older than those flags"""
    try:
        d = json.loads(read(jf(run, f"b{k}", rnd, "what.json"), "{}"))
    except ValueError:
        d = {}
    return d if isinstance(d, dict) else {}


def checker_lines(run, k, rnd, word):
    """the checker's `finding:` or `note:` lines on build k, without the label"""
    text = read(os.path.join(run, "checks", f"b{k}.r{rnd}.md")).split("\n## Checker\n", 1)
    out = []
    for line in (text[1] if len(text) == 2 else "").splitlines():
        m = re.match(rf"(?i)^\W*{word}:\s*(.+)$", line)
        if m:
            out.append(m.group(1).strip())
    return out


def keep_only(run, st, rnd, k):
    write(os.path.join(run, "JUDGE.md"), f"# Judge, run {st['run']}, round {rnd}\n\nkept: b{k}\npassed every check: b{k}\n\n"
          f"## Reason\n\nreason: b{k} is the only build that passed every check, so no judge compared it.\nkeep: b{k}\n")
    write(jf(run, "j", rnd, "done"), f"b{k}")


def job_judge(run, st, items, rnd, log):
    ps = passers(run, st, rnd)
    d = os.path.join(run, "judge", f"r{rnd}")
    os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(run, "DIRECTIVE.md"), os.path.join(d, "DIRECTIVE.md"))
    write(os.path.join(d, "criteria.md"), crit_list(items, SH) + "\n")
    for k in ps:
        sha = read(jf(run, f"b{k}", rnd, "done")).strip().split()[0]
        write(os.path.join(d, f"b{k}.diff"), git(st["project"], "diff", st["base"], sha) + "\n")
        write(os.path.join(d, f"b{k}.stat"), git(st["project"], "diff", "--stat", st["base"], sha) + "\n")
        shutil.copy(os.path.join(run, "checks", f"b{k}.r{rnd}.md"), os.path.join(d, f"b{k}.checks.md"))
    names = ", ".join(f"b{k}" for k in ps)
    prompt = (f"Run {st['run']}, round {rnd}: {len(ps)} builds passed every check: {names}. This folder holds DIRECTIVE.md, "
              f"criteria.md and, per build, b<k>.diff (its whole change), b<k>.stat and b<k>.checks.md (check output and the "
              f"checker's findings). Compare them in pairs and keep one. End with `reason:` lines and a last line `keep: b<k>`.\n")
    said = run_claude(run, st, "j", rnd, "judge", prompt, d, log)
    m = re.findall(r"(?mi)^\W*keep:\s*b(\d+)\b", said or "")
    if not m or int(m[-1]) not in ps:
        note("j: the judge named no build that passed")
        return
    keep = int(m[-1])
    write(os.path.join(run, "JUDGE.md"), f"# Judge, run {st['run']}, round {rnd}\n\nkept: b{keep}\npassed every check: {names}\n\n"
          f"## The judge's comparison\n\n{said.strip()}\n")
    write(jf(run, "j", rnd, "done"), f"b{keep}")


def job_merge(run, st, items, rnd, log):
    proj, target = st["project"], st["target"]
    keep = read(jf(run, "j", rnd, "done")).strip()
    k = int(keep[1:])
    sha = read(jf(run, f"b{k}", rnd, "done")).strip().split()[0]
    done = jf(run, "m", rnd, "done")
    cur = git(proj, "branch", "--show-current")
    if cur != target:
        return write(done, f"blocked the project is on branch {cur or 'none'}, not {target}")
    changed = dirty(proj)
    if changed:
        return write(done, f"blocked {target} has {len(changed)} uncommitted change(s): {clip(changed[0], 60)}")
    before = git(proj, "rev-parse", "HEAD")
    r = subprocess.run(["git", "merge", "--no-ff", "-m", f"autopilot {st['run']}: merge {keep} (round {rnd})", sha],
                       cwd=proj, capture_output=True, text=True)
    if r.returncode != 0:
        git(proj, "merge", "--abort", check=False)
        write(os.path.join(run, "results", f"main.r{rnd}.md"), f"`git merge` of {keep} into {target} at {before[:10]} stopped:\n\n```\n{(r.stdout + r.stderr).strip()}\n```\n\nRun `git merge {target}` in your worktree and settle the conflicts.\n")
        return write(done, f"undone the merge of {keep} into {target} had conflicts")
    after = git(proj, "rev-parse", "HEAD")
    note(f"m: merged {keep} into {target} at {after[:10]}; checks on {target}")
    with Beat(log):
        co = checkout(st, "main", after)
        results = run_checks(run, items, co, f"main.r{rnd}")
        drop_checkout(st, "main")
    if passed(results) == len(results):
        return write(done, f"ok {after} {before}")
    if git(proj, "rev-parse", "HEAD") == after and not [l for l in dirty(proj) if not l.startswith("??")]:
        git(proj, "reset", "--hard", before)
        undone = f"the merge was undone ({target} is back at {before[:10]})"
    else:
        undone = f"{target} moved after the merge, so the merge commit {after[:10]} is still there"
    write(os.path.join(run, "results", f"main.r{rnd}.md"), f"After the merge of {keep} into {target} these checks failed on {target}; {undone}.\n\n{results_md(items, results)}\n\nIf {target} has commits your branch lacks, run `git merge {target}` in your worktree first.\n")
    write(done, f"undone {failing(results)} failed on {target} after the merge of {keep}")


def natural(path):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", path)]


GALLERY_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{name}: what it makes</title><style>
body{{margin:0;padding:0 0 40px;background:#fff;color:#111;font:18px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}}
h1{{font-size:26px;margin:20px 16px 6px}}h2{{font-size:22px;margin:34px 16px 10px}}
p{{margin:0 16px 12px;overflow-wrap:anywhere}}.in{{margin:0 16px 14px;padding:12px 14px;background:#eef2f7;border-radius:10px;overflow-wrap:anywhere}}
.lab{{font-size:14px;font-weight:700;color:#555;margin:0 16px 4px;text-transform:uppercase}}
img{{display:block;width:100%;border-top:1px solid #ccc;border-bottom:1px solid #ccc}}.bad{{color:#b00020}}
</style></head><body><h1>{name}</h1>
{items}
</body></html>
"""


def write_gallery(run, st, recs):
    """gallery/gallery.json and gallery/index.html: per item its title, the input, then the output's pictures"""
    d = os.path.join(run, "gallery")
    parts = []
    for r in recs:
        pics = "\n".join(f'<img src="{html.escape(os.path.basename(p))}" alt="output">' for p in r["pictures"])
        if not pics:
            pics = f'<p class="bad">No picture: {html.escape(r["error"] or "nothing was captured")}</p>'
        given = "" if r.get("legacy") else f'<div class="lab">Input</div>\n<div class="in">{html.escape(r["input"])}</div>\n'
        parts.append(f'<h2>{html.escape(r["title"])}</h2>\n{given}<div class="lab">Output</div>\n{pics}')
    write(os.path.join(d, "gallery.json"), json.dumps(recs, indent=1) + "\n")
    write(os.path.join(d, "index.html"), GALLERY_PAGE.format(name=html.escape(os.path.basename(st["project"])),
                                                             items="\n".join(parts)))


def job_gallery(run, st, rnd, log):
    """capture each gallery item on the merged commit: its `run` command (if any), then a picture of its `screen`"""
    d = os.path.join(run, "gallery")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    tool = phone_shot()
    env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
    recs = []
    with Beat(log):
        co = checkout(st, "gal", st["merged"])
        for i, g in enumerate(gallery_items(run), 1):
            screen, serve, cmd = (str(g.get(k) or "").strip() for k in ("screen", "serve", "run"))
            rec = {"title": " ".join(str(g["title"]).split()), "input": " ".join(str(g["input"]).split()), "pictures": [], "error": ""}
            base = os.path.join(d, str(i))
            server = start_server(serve, screen, co, env, base + ".serve.txt") if serve else None
            try:
                if cmd:
                    code, err = run_command(cmd, co, env, base + ".run.txt")
                    if code != 0:
                        rec["error"] = "the command that makes this output failed" + (f" ({err})" if err else "")
                if not tool:
                    rec["error"] = "phone-shot.sh is not installed"
                if not rec["error"]:
                    kind, src = screen.split(" ", 1)
                    s = subprocess.run([tool, base, kind, *shlex.split(src)], cwd=co, capture_output=True, text=True)
                    rec["pictures"] = sorted(glob.glob(base + "*.png"), key=natural)
                    if s.returncode != 0 or not rec["pictures"]:
                        rec["error"] = "no picture of this output could be taken"
                        note(f"g: item {i}: {(s.stdout + s.stderr).strip()[-300:]}")
            finally:
                if server:
                    kill_group(server.pid)
            recs.append(rec)
        drop_checkout(st, "gal")
    write_gallery(run, st, recs)
    good = sum(1 for r in recs if r["pictures"])
    write(jf(run, "g", rnd, "done"), f"{good} of {len(recs)} captured")


# ------------------------------------------------------------------------------------------------ cost and time
def log_cost(path):
    """what one job log says the session cost: its `result` lines (one per start; a job stopped at the usage limit
    has several), or, for a session killed before its result, the usage of each message once"""
    out = {"size": os.path.getsize(path), "dollars": 0.0, "seconds": 0.0, "turns": 0, "tokens": 0, "model": ""}
    msgs, results = {}, 0
    tok = lambda u: sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))  # noqa: E731
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            kind = ev.get("type")
            if kind == "system" and ev.get("model"):
                out["model"] = str(ev["model"])
            elif kind == "assistant" and isinstance(ev.get("message"), dict):
                m = ev["message"]
                msgs[m.get("id") or len(msgs)] = tok(m.get("usage") or {})
                out["model"] = out["model"] or str(m.get("model") or "")
            elif kind == "result":
                results += 1
                out["dollars"] += float(ev.get("total_cost_usd") or 0)
                out["seconds"] += float(ev.get("duration_ms") or 0) / 1000
                out["turns"] += int(ev.get("num_turns") or 0)
                out["tokens"] += tok(ev.get("usage") or {})
                if not out["model"] and isinstance(ev.get("modelUsage"), dict) and ev["modelUsage"]:
                    out["model"] = sorted(ev["modelUsage"])[0]
    if not results:
        out["tokens"] = sum(msgs.values())
    out["dollars"], out["seconds"] = round(out["dollars"], 4), round(out["seconds"], 1)
    return out


def ledger(run, st):
    """fold the logs of ended headless jobs into st["jobs"]; True when something changed. A log is read again only
    when its size changed."""
    jobs, changed = st.setdefault("jobs", {}), False
    for path in glob.glob(os.path.join(run, "logs", "*.log")):
        m = re.match(r"(.+)\.r(\d+)\.a\d+\.log$", os.path.basename(path))
        if not m or m.group(1) in ("m", "g"):
            continue
        name = os.path.basename(path)[:-4]
        try:
            if jobs.get(name, {}).get("size") == os.path.getsize(path):
                continue
            if job_state(run, st, m.group(1), int(m.group(2)))[0] in ("running", "waiting"):
                continue
            jobs[name] = log_cost(path)
        except OSError:
            continue
        changed = True
    return changed


def interactive_tokens(st, t0, t1):
    """tokens of the project's interactive sessions (the director, the orchestrator and their subagents) between t0
    and t1, each message id once. Headless jobs run in other folders, so their logs are not under this one."""
    root = os.environ.get("AUTOPILOT_PROJECTS") or os.path.join(os.path.expanduser("~"), ".claude", "projects")
    slug = re.sub(r"[^A-Za-z0-9]", "-", st["project"])
    seen = {}
    for path in glob.glob(os.path.join(root, slug, "**", "*.jsonl"), recursive=True):
        try:
            if os.path.getmtime(path) < t0:
                continue
            f = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with f:
            for line in f:
                if '"usage"' not in line:
                    continue
                try:
                    ev = json.loads(line)
                    m = ev["message"]
                    ts = datetime.datetime.fromisoformat(str(ev["timestamp"]).replace("Z", "+00:00")).timestamp()
                    u = m["usage"]
                except (ValueError, KeyError, TypeError):
                    continue
                if ev.get("type") != "assistant" or not t0 <= ts <= t1:
                    continue
                n = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
                seen[m.get("id") or len(seen)] = max(n, seen.get(m.get("id"), 0))
    return sum(seen.values())


def figures(run, st):
    """the run's cost and time: dollars and tokens, asking (created to start), waiting (start to the first launch,
    plus waits for the usage reset), working (first launch to merge, less those waits), builds started/stopped/kept"""
    now = st.get("reported_at") or time.time()
    created = st.get("created") or st.get("started") or now
    started = st.get("started") or now
    launched = st.get("launched")
    if not launched:   # a run from before `launched` was kept: the first builder's pid file
        first = [os.path.getmtime(p) for p in glob.glob(os.path.join(run, "jobs", "b*.r1.pid"))]
        launched = min([t for t in first if t >= started] or [started])
    finished = st.get("finished") or now
    waits, until_seen = 0.0, set()
    for line in read(os.path.join(run, "jobs", "limit.log")).splitlines():
        w = line.split()
        if len(w) == 5 and w[4] not in until_seen:
            until_seen.add(w[4])
            waits += max(0.0, float(w[4]) - float(w[2]))
    waits = min(waits, max(0.0, finished - launched))
    jobs = (st.get("jobs") or {}).values()
    return {"run": st["run"], "dollars": round(sum(j["dollars"] for j in jobs), 2),
            "tokens": sum(j["tokens"] for j in jobs) + interactive_tokens(st, created, now),
            "asking_s": int(max(0, started - created)), "waiting_s": int(max(0, launched - started) + waits),
            "working_s": int(max(0, finished - launched - waits)), "wall_s": int(max(0, finished - created)),
            "started": len(glob.glob(os.path.join(run, "jobs", "b*.r*.pid"))),
            "stopped": len(glob.glob(os.path.join(run, "jobs", "b*.r*.stopped"))), "kept": 1 if st.get("merged") else 0}


def cmd_job(a):
    run, job, rnd, attempt = a.rundir, a.job, int(a.round), int(a.attempt)
    st = load(run)
    items, _ = criteria(run)
    log = os.path.join(run, "logs", f"{job}.r{rnd}.a{attempt}.log")
    code = 0
    try:
        if job == "j":
            job_judge(run, st, items, rnd, log)
        elif job == "m":
            job_merge(run, st, items, rnd, log)
        elif job == "g":
            job_gallery(run, st, rnd, log)
        elif job[0] == "b":
            job_builder(run, st, items, int(job[1:]), rnd, attempt, log)
        else:
            job_checker(run, st, items, int(job[1:]), rnd, log)
    except Exception as e:  # noqa: BLE001
        note(f"{job}: stopped: {e}")
        code = 1
    write(jf(run, job, rnd, "exit"), str(code))


# ------------------------------------------------------------------------------------------------ the picture of a run
def absorb(run, st):
    """fold a finished merge job into state.json (jobs never write it themselves)"""
    rnd = st.get("round", 1)
    done = read(jf(run, "m", rnd, "done")).strip()
    if done.startswith("ok ") and not st.get("merged"):
        st["merged"], st["before_merge"] = done.split()[1], done.split()[2]
        st["kept"] = read(jf(run, "j", rnd, "done")).strip()
        st["finished"] = os.path.getmtime(jf(run, "m", rnd, "done"))
        st.setdefault("history", []).append(round_record(run, st, rnd, "merged"))
        items, _ = criteria(run)
        main = {r["id"]: r["pass"] for r in json.loads(read(os.path.join(run, "results", f"main.r{rnd}.json"), "[]"))}
        raw = json.loads(read(os.path.join(run, "criteria.json")))
        for c in (raw["criteria"] if isinstance(raw, dict) else raw):
            c["passes"] = bool(main.get(c["id"]))
        write(os.path.join(run, "criteria.json"), json.dumps(raw, indent=1) + "\n")
        save(run, st)
    if ledger(run, st):
        save(run, st)
    return st


def round_record(run, st, rnd, merge):
    rec = {"round": rnd, "builds": {}, "kept": read(jf(run, "j", rnd, "done")).strip(), "merge": merge}
    for k in range(1, st["builders"] + 1):
        if out_of_round(run, k, rnd):
            rec["builds"][f"b{k}"] = out_of_round(run, k, rnd)
        else:
            rec["builds"][f"b{k}"] = read(jf(run, f"k{k}", rnd, "done")).strip() or "unfinished"
    return rec


def survey(run, st):
    """(parts of the status line, the next steps) from the job files"""
    rnd, n = st["round"], st["builders"]
    if not st.get("base"):
        return ["not started"], ["start"]
    if st.get("merged"):
        parts = [f"{st.get('kept')} merged into {st['target']} at {st['merged'][:10]}"]
        gs, gd = job_state(run, st, "g", rnd)
        if gallery_items(run) and gs != "done" and not st.get("reported"):
            parts.append(f"gallery: {gs}" + (f" ({gd})" if gd else ""))
            return parts, ["gallery" if gs == "idle" else "gallery --restart" if gs in ("exited", "stalled") else "wait"]
        if not st.get("reported"):
            return parts, ["report"]
        if not st.get("cleaned"):
            return parts, ["cleanup"]
        return parts, ["done" if st.get("evaluator") else "evaluator"]
    if not all(os.path.isdir(wt(st, f"b{k}")) for k in range(1, n + 1)):
        return ["no worktrees yet"], ["worktrees"]
    builds, checks, nxt, settled = [], [], [], True
    for k in range(1, n + 1):
        if out_of_round(run, k, rnd):
            builds.append(f"b{k} {out_of_round(run, k, rnd)}")
            continue
        s, d = job_state(run, st, f"b{k}", rnd)
        builds.append(f"b{k} {s}" + (f" ({d})" if s not in ("done", "idle") else ""))
        if s == "idle":
            nxt.append(f"launch {k}")
        elif s in ("exited", "stalled"):
            nxt.append(f"launch {k} --restart")
        if s != "done":
            settled = False
            continue
        ks, kd = job_state(run, st, f"k{k}", rnd)
        checks.append(f"b{k} {kd if ks == 'done' else ks + (' (' + kd + ')' if ks != 'idle' and kd else '')}")
        if ks == "idle":
            nxt.append(f"check {k}")
        elif ks in ("exited", "stalled"):
            nxt.append(f"check {k} --restart")
        if ks != "done":
            settled = False
    parts = [", ".join(builds), "checks: " + (", ".join(checks) or "none yet")]
    if not settled and passers(run, st, rnd):
        # one build passed its commands and its checker: the others are not waited for
        return parts, ["stop-others"]
    if settled:
        ps = passers(run, st, rnd)
        if not ps:
            nxt.append("round")
        else:
            keep = read(jf(run, "j", rnd, "done")).strip()
            js, jd = job_state(run, st, "j", rnd)
            if not keep:
                parts.append(f"judge: {js}" + (f" ({jd})" if jd else ""))
                nxt.append("judge" if js == "idle" else "judge --restart" if js in ("exited", "stalled") else "wait")
            else:
                ms, md = job_state(run, st, "m", rnd)
                parts.append(f"kept: {keep}")
                parts.append(f"merge: {md if ms == 'done' else ms + (' (' + md + ')' if md else '')}")
                if ms == "idle":
                    nxt.append("merge")
                elif ms in ("exited", "stalled"):
                    nxt.append("merge --restart")
                elif ms == "done" and md.startswith("undone"):
                    nxt.append("round")
                elif ms == "done" and md.startswith("blocked"):
                    nxt.append("blocked")
                else:
                    nxt.append("wait")
    if not nxt:
        nxt = ["wait"]
    if "wait" in nxt and len(nxt) > 1:
        nxt.remove("wait")
    return parts, nxt


def status_line(run, st):
    st = absorb(run, st)
    parts, nxt = survey(run, st)
    limit = float(read(os.path.join(run, "jobs", "limit"), "0").strip() or 0)
    if limit > time.time():
        parts.append(f"usage limit until {et(limit)}")
    return f"run {st['run']} round {st.get('round', 1)} | " + " | ".join(parts) + " | next: " + "; ".join(nxt), (parts, nxt)


def assumed(run, who, text, not_done=False):
    name = "NOTDONE.md" if not_done else "ASSUMED.md"
    path = os.path.join(run, name)
    n = len([l for l in read(path).splitlines() if l.startswith("- ")]) + 1
    append(path, f"- [{et()}] {who}: {' '.join(text.split())}\n")
    return n


# ------------------------------------------------------------------------------------------------ subcommands
def cmd_init(a):
    proj = project_root(os.getcwd())
    if not git_ok(proj, "rev-parse", "HEAD"):
        die("refused: this repository has no commit yet; make one first")
    info = os.path.join(proj, ".git", "info", "exclude")
    if os.path.isdir(os.path.join(proj, ".git")) and "plans/auto/" not in read(info):
        append(info, "plans/auto/\n")
    changed = dirty(proj)
    if changed:
        die(f"refused: the tree has {len(changed)} uncommitted change(s), first {clip(changed[0], 60)}; commit or stash them, then start again")
    rid = time.strftime("%m%d") + "-" + os.urandom(2).hex()
    run = os.path.join(proj, "plans", "auto", rid)
    os.makedirs(run)
    save(run, {"run": rid, "project": proj, "created": time.time(), "round": 1, "builders": 3})
    say(f"run {rid}: created {run}; write DIRECTIVE.md and criteria.json there, then validate")


def cmd_validate(a):
    run = find_run(a.run)
    items, err = criteria(run, strict=True)
    if err:
        die(f"criteria: invalid: {err}")
    if not read(os.path.join(run, "DIRECTIVE.md")).strip():
        die("criteria: invalid: DIRECTIVE.md is missing or empty")
    if not idea(run):
        die("criteria: invalid: DIRECTIVE.md quotes none of the user's words; under `## The user's words` the first bullet "
            "is their idea in double quotes (the report prints it as Asked)")
    not_false = [c["id"] for c in items if c["passes"]]
    if not_false and not load(run).get("base"):
        die(f"criteria: invalid: passes starts false ({', '.join(not_false)})")
    say(f"criteria: {len(items)} ok, each with a short line and a check or a screen capture; gallery: {len(gallery_items(run))} item(s); next: try")


def cmd_try(a):
    run = find_run(a.run)
    st = load(run)
    items, err = criteria(run, strict=True)
    if err:
        die(f"criteria: invalid: {err}")
    head = git(st["project"], "rev-parse", "HEAD")
    co = checkout(st, "try", head)
    try:
        results = run_checks(run, items, co, "try")
    finally:
        drop_checkout(st, "try")
    bad = [r for r in results if r["error"]]
    st["tried"] = "" if bad else crit_hash(items, gallery_items(run))
    save(run, st)
    if bad:
        die(f"try: {len(bad)} of {len(results)} checks errored, rewrite them: " + "; ".join(f"{r['id']} ({clip(r['error'], 90)})" for r in bad))
    say(f"try: {len(results)} checks ran without an error ({passed(results)} already pass, {len(results) - passed(results)} fail as the work is not built); {allow_note()}next: start")


def allow_note():
    """empty when the user's settings allow this script; else the rule to add, because a refused `start` cannot
    print anything itself (the permission check stops the command before the script runs)"""
    for f in (os.path.join(os.path.expanduser("~"), ".claude", "settings.json"),
              os.path.join(os.path.expanduser("~"), ".claude", "settings.local.json")):
        try:
            allow = json.loads(read(f, "{}")).get("permissions", {}).get("allow", [])
        except (ValueError, AttributeError):
            allow = []
        if any("autopilot.sh" in str(r) and str(r).startswith("Bash(") for r in allow):
            return ""
    return f"start is refused until settings.json allows it, allow rule: {ALLOW_RULE} ; "


def cmd_start(a):
    run = find_run(a.run)
    st = load(run)
    if st.get("base"):
        say(f"started: already, {st['builders']} builders from {st['base'][:10]} on {st['target']}; next: worktrees")
    items, err = criteria(run, strict=True)
    if err:
        die(f"refused: {err}")
    if st.get("tried") != crit_hash(items, gallery_items(run)):
        die("refused: run try first; every check has to run once without an error on the criteria as they are now")
    if not 1 <= a.builders <= 5:
        die(f"refused: {a.builders} builders; the count is 1 to 5")
    proj = st["project"]
    changed = dirty(proj)
    if changed:
        die(f"refused: the tree has {len(changed)} uncommitted change(s), first {clip(changed[0], 60)}")
    target = git(proj, "branch", "--show-current")
    if not target:
        die("refused: the project is on no branch (detached HEAD)")
    st.update(builders=a.builders, base=git(proj, "rev-parse", "HEAD"), target=target, started=time.time(),
              criteria_sha=crit_hash(items, gallery_items(run)), restarts=0, history=[])
    if a.stall_min:
        st["stall_min"] = a.stall_min
    save(run, st)
    say(f"started: run {st['run']}, {a.builders} builder{'s' if a.builders != 1 else ''} from {st['base'][:10]} on {target}; next: hand over to the orchestrator")


def cmd_worktrees(a):
    run = find_run(a.run)
    st = load(run)
    if not st.get("base"):
        die("refused: the run is not started")
    frozen(run, st)
    made = 0
    for k in range(1, st["builders"] + 1):
        path = wt(st, f"b{k}")
        if os.path.isdir(path):
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if git_ok(st["project"], "rev-parse", "--verify", "-q", branch(st, k)):
            git(st["project"], "worktree", "add", path, branch(st, k))
        else:
            git(st["project"], "worktree", "add", "-b", branch(st, k), path, st["base"])
        made += 1
    say(f"worktrees: {st['builders']} under {wt_root(st)} ({made} made now), branches auto/{st['run']}/b1..b{st['builders']}; next: launch all")


def numbers(st, which):
    if which == "all":
        return list(range(1, st["builders"] + 1))
    if not which.lstrip("b").isdigit() or not 1 <= int(which.lstrip("b")) <= st["builders"]:
        die(f"refused: builder {which}; this run has b1..b{st['builders']}")
    return [int(which.lstrip("b"))]


def cmd_launch(a):
    run = find_run(a.run)
    st = load(run)
    frozen(run, st)
    out = []
    for k in numbers(st, a.which):
        if not os.path.isdir(wt(st, f"b{k}")):
            die("refused: no worktrees yet; run worktrees first")
        if out_of_round(run, k, st["round"]):
            out.append(f"b{k}: {out_of_round(run, k, st['round'])} for this round")
            continue
        out.append(spawn(run, st, f"b{k}", a.restart))
    if not st.get("launched"):
        st = load(run)
        st["launched"] = time.time()
        save(run, st)
    say("launch: " + "; ".join(out))


def cmd_check(a):
    run = find_run(a.run)
    st = load(run)
    frozen(run, st)
    out = []
    for k in numbers(st, a.which):
        if not os.path.exists(jf(run, f"b{k}", st["round"], "done")):
            out.append(f"b{k}: not finished, nothing to check")
            continue
        out.append(spawn(run, st, f"k{k}", a.restart).replace(f"k{k}:", f"checker of b{k}:"))
    say("check: " + "; ".join(out))


def cmd_drop(a):
    run = find_run(a.run)
    st = load(run)
    k = numbers(st, a.which)[0]
    rnd = st["round"]
    if os.path.exists(jf(run, f"k{k}", rnd, "done")):
        die(f"refused: b{k} is already checked this round")
    kill_job(run, f"b{k}", rnd)
    kill_job(run, f"k{k}", rnd)
    write(jf(run, f"b{k}", rnd, "dropped"), str(time.time()))
    say(f"drop: b{k} is out of round {rnd}; it starts again in the next round")


def cmd_status(a):
    run = find_run(a.run)
    say(status_line(run, load(run))[0])


def cmd_wait(a):
    run = find_run(a.run)
    line, first = status_line(run, load(run))
    end = time.time() + a.minutes * 60
    while first[1] == ["wait"] and time.time() < end:
        time.sleep(POLL)
        line, now = status_line(run, load(run))
        strip = lambda parts: [re.sub(r"quiet \d+m", "", p) for p in parts]  # noqa: E731
        if now[1] != first[1] or strip(now[0]) != strip(first[0]):
            break
    say(line)


def cmd_judge(a):
    run = find_run(a.run)
    st = load(run)
    items = frozen(run, st)
    rnd = st["round"]
    _, nxt = survey(run, st)
    keep = read(jf(run, "j", rnd, "done")).strip()
    if keep:
        say(f"judge: already kept {keep}; reason in JUDGE.md; next: merge")
    if not any(x.startswith("judge") for x in nxt) and job_state(run, st, "j", rnd)[0] == "idle":
        die(f"refused: not ready for the judge; next: {'; '.join(nxt)}")
    ps = passers(run, st, rnd)
    if len(ps) == 1:
        keep_only(run, st, rnd, ps[0])
        say(f"judge: b{ps[0]} is the only build that passed every check; kept without a judge; next: merge")
    say("judge: " + spawn(run, st, "j", a.restart).replace("j:", f"comparing {', '.join('b%d' % k for k in ps)}:"))


def cmd_merge(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    frozen(run, st)
    rnd = st["round"]
    if st.get("merged"):
        say(f"merge: already done, {st['kept']} is on {st['target']} at {st['merged'][:10]}; next: report")
    keep = read(jf(run, "j", rnd, "done")).strip()
    if not keep:
        die("refused: no build is kept yet; run judge first")
    done = read(jf(run, "m", rnd, "done")).strip()
    if done.startswith("blocked") and a.restart:
        os.remove(jf(run, "m", rnd, "done"))
        os.remove(jf(run, "m", rnd, "pid"))
    elif done:
        say(f"merge: {done}")
    say("merge: " + spawn(run, st, "m", a.restart and not done).replace("m:", f"{keep} into {st['target']}, then the checks on {st['target']}:"))


def cmd_round(a):
    run = find_run(a.run)
    st = load(run)
    frozen(run, st)
    rnd = st["round"]
    _, nxt = survey(run, st)
    if "round" not in nxt:
        die(f"refused: round {rnd} is not over; next: {'; '.join(nxt)}")
    main = read(os.path.join(run, "results", f"main.r{rnd}.md")).strip()
    n = st["builders"]
    best, found = (0, []) if main else best_build(run, st, rnd)
    seeded = ""
    if best:
        # no build passed: every builder goes on from the build that passed the most criteria, each with another
        # of its findings first, so the next round does not repeat three times what the best one already did
        sha = read(jf(run, f"b{best}", rnd, "done")).strip().split()[0]
        for k in range(1, n + 1):
            path = wt(st, f"b{k}")
            if os.path.isdir(path):
                git(path, "reset", "--hard", sha)
                git(path, "clean", "-fd")
            else:
                git(st["project"], "branch", "-f", branch(st, k), sha)
        st["seed"] = sha
        seeded = f"; every branch starts at b{best}'s commit {sha[:10]} (most criteria passed)"
    for k in range(1, n + 1):
        own = read(os.path.join(run, "checks", f"b{k}.r{rnd}.md")).strip()
        if out_of_round(run, k, rnd):
            own = f"Your build was dropped from round {rnd} after repeated stalls; finish and run `finish` sooner."
        if best:
            first = (k - 1) % len(found) + 1
            text = (f"No build passed round {rnd}. Your branch now holds build b{best}, the one that passed the most criteria "
                    f"(`git log` shows its commits). Its findings:\n\n" + "\n".join(f"{i}. {f}" for i, f in enumerate(found, 1)) +
                    f"\n\nBegin with finding {first}, then settle the others; the other builders begin with another one.\n\n"
                    f"## The whole check of b{best}\n\n" + read(os.path.join(run, "checks", f"b{best}.r{rnd}.md")).strip())
        else:
            text = "\n\n".join(x for x in (main, own) if x)
        write(os.path.join(run, "findings", f"b{k}.r{rnd}.md"), text + "\n")
    st.setdefault("history", []).append(round_record(run, st, rnd, "undone" if main else "none passed"))
    st["round"] = rnd + 1
    save(run, st)
    say(f"round {rnd + 1}: every builder gets its findings from round {rnd} (findings/b<k>.r{rnd}.md){seeded}; next: launch all")


def best_build(run, st, rnd):
    """(k, findings) of the build with the most criteria passed in its clean checkout (a tie: the lowest number);
    (0, []) when no build of the round was checked"""
    items, _ = criteria(run)
    text = {c["id"]: c for c in items}
    best, most, res = 0, -1, []
    for k in range(1, st["builders"] + 1):
        if out_of_round(run, k, rnd) or not os.path.exists(jf(run, f"b{k}", rnd, "done")):
            continue
        try:
            r = json.loads(read(os.path.join(run, "results", f"b{k}.r{rnd}.json"), ""))
        except ValueError:
            continue
        if passed(r) > most:
            best, most, res = k, passed(r), r
    if not best:
        return 0, []
    found = [f"{r['id']} fails ({r.get('screen_error') or 'exit ' + str(r.get('exit'))}): {text.get(r['id'], {}).get('text', '')}"
             for r in res if not r["pass"]]
    found += checker_lines(run, best, rnd, "finding")
    if not found:
        said = read(os.path.join(run, "checks", f"b{best}.r{rnd}.md")).split("\n## Checker\n", 1)
        found = [" ".join(said[-1].split()) or "the checker failed the build and gave no reason"]
    return best, found


def cmd_stop_others(a):
    run = find_run(a.run)
    st = load(run)
    frozen(run, st)
    rnd = st["round"]
    ps = passers(run, st, rnd)
    if not ps:
        die("refused: no build has passed its commands and its checker yet")
    if read(jf(run, "j", rnd, "done")).strip():
        say(f"stop-others: already done, {read(jf(run, 'j', rnd, 'done')).strip()} is kept; next: merge")
    ended = []
    for k in range(1, st["builders"] + 1):
        if k in ps or out_of_round(run, k, rnd):
            continue
        kill_job(run, f"b{k}", rnd)
        kill_job(run, f"k{k}", rnd)
        drop_checkout(st, f"c{k}")
        write(jf(run, f"b{k}", rnd, "stopped"), str(time.time()))
        ended.append(f"b{k}")
    names = ", ".join(f"b{k}" for k in ps)
    if len(ps) == 1:
        keep_only(run, st, rnd, ps[0])
        say(f"stop-others: {names} passed first; ended {', '.join(ended) or 'none'}; {names} is kept; next: merge")
    say(f"stop-others: {names} passed; ended {', '.join(ended) or 'none'}; next: judge")


def cmd_self_check(a):
    run = find_run(a.run)
    st = load(run)
    job = os.environ.get("AUTOPILOT_JOB") or "b?"
    top = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if os.path.realpath(top) == os.path.realpath(st["project"]):
        die("refused: self-check runs inside a builder's worktree, not in the project")
    results = run_checks(run, frozen(run, st), top, f"{job}.self")
    if passed(results) == len(results):
        say(f"self-check {job}: {len(results)} of {len(results)} pass; commit, then run finish")
    die(f"self-check {job}: {passed(results)} of {len(results)} pass; failing: {failing(results)}; output in {os.path.join(run, 'results')}/{job}.self.<id>.txt")


def cmd_finish(a):
    run = find_run(a.run)
    st = load(run)
    job = os.environ.get("AUTOPILOT_JOB") or ""
    top = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if not job:
        m = re.match(rf"auto/{re.escape(st['run'])}/(b\d+)$", git(top, "branch", "--show-current"))
        if not m:
            die("refused: finish runs inside a builder's worktree")
        job = m.group(1)
    rnd = int(os.environ.get("AUTOPILOT_ROUND") or st["round"])
    changed = dirty(top)
    if changed:
        die(f"{job}: not finished: {len(changed)} uncommitted change(s), first {clip(changed[0], 60)}; commit, then run finish again")
    sha = git(top, "rev-parse", "HEAD")
    if sha in (st["base"], st.get("seed")):
        die(f"{job}: not finished: this branch has no commit of yours yet")
    what, start = " ".join((a.what or "").split()), " ".join((a.start or "").split())
    if not what or not start:
        die(f"{job}: not finished: add --what \"<what you built, {WHAT_WORDS} words at most>\" and --start \"<the command that starts it>\"")
    if len(what.split()) > WHAT_WORDS:
        die(f"{job}: not finished: --what is {len(what.split())} words; {WHAT_WORDS} at most")
    write(jf(run, job, rnd, "what.json"), json.dumps({"what": what, "start": start}) + "\n")
    write(jf(run, job, rnd, "done"), sha)
    say(f"{job}: finished at {sha[:10]}; a fresh checker takes it from here, so end your turn")


def cmd_assume(a):
    run = find_run(a.run)
    who = os.environ.get("AUTOPILOT_JOB") or "orchestrator"
    n = assumed(run, who, a.text, a.not_done)
    say(f"{'not done' if a.not_done else 'assumed'}: #{n} recorded in {'NOTDONE.md' if a.not_done else 'ASSUMED.md'}")


def cmd_cleanup(a):
    run = find_run(a.run)
    st = load(run)
    n = 0
    for k in range(1, st["builders"] + 1):
        for job in (f"b{k}", f"k{k}"):
            kill_job(run, job, st["round"])
        for name in (f"b{k}", f"c{k}"):
            if os.path.isdir(wt(st, name)):
                drop_checkout(st, name)
                n += name.startswith("b")
    kill_job(run, "g", st["round"])
    for name in ("main", "try", "gal"):
        drop_checkout(st, name)
    shutil.rmtree(wt_root(st), ignore_errors=True)
    st["cleaned"] = True
    save(run, st)
    say(f"cleanup: {n} worktrees removed; branches auto/{st['run']}/b1..b{st['builders']} are kept; next: evaluator")


def cmd_gallery(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    if not st.get("merged"):
        die("refused: nothing is merged yet; the gallery shows the merged app")
    if not gallery_items(run):
        say("gallery: this run has no gallery items; the report shows its screen captures; next: report")
    say("gallery: " + spawn(run, st, "g", a.restart).replace("g:", f"{len(gallery_items(run))} item(s) on {st['target']}:"))


def cmd_evaluator(a):
    run = find_run(a.run)
    st = load(run)
    if not st.get("reported") or not st.get("cleaned"):
        die("refused: report and cleanup come first")
    what = f'evaluator "auto {st["run"]}"'
    tool = os.environ.get("AUTOPILOT_RUN_AGENT") or os.path.join(HERE, "..", "..", "run-agent", "scripts", "run-agent.sh")
    st["evaluator"] = time.time()   # saved first: taking the pane ends this process
    save(run, st)
    try:
        r = subprocess.run([tool, "--relaunch", what], cwd=st["project"], capture_output=True, text=True)
        said, rc = (r.stdout + r.stderr).strip().splitlines(), r.returncode
    except OSError as e:
        said, rc = [str(e)], 1
    if rc != 0:
        st.pop("evaluator")
        save(run, st)
        die(f"evaluator: not started ({said[-1] if said else 'run-agent printed nothing'}); in the project run: claude --agent {what}")
    say(f"evaluator: started with the prompt \"auto {st['run']}\" ({said[-1] if said else 'no line'}); next: done")


# ------------------------------------------------------------------------------------------------ the report
PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{name} - {k} of {n}</title><style>
html,body{{margin:0;padding:0;width:390px;background:#fff;color:#111;
font:18px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif}}
.bar{{background:#1f3a5f;color:#fff;font-weight:700;font-size:19px;padding:14px 16px}}
h1{{font-size:27px;line-height:1.2;margin:22px 16px 14px}}
p{{margin:0 16px 13px;overflow-wrap:anywhere}}
.ok h1{{color:#0a6b2b}}.bad h1{{color:#b00020}}
.pic{{margin-top:6px;border-top:2px solid #1f3a5f;overflow:hidden}}
.pic img{{display:block;width:100%}}
.pic+p{{margin-top:10px}}
</style></head><body class="{cls}"><div class="bar">{name} - {k} of {n}</div><h1>{title}</h1>
{lines}
</body></html>
"""
PIC_TOP, MORE_H = 8, 48   # css px over a screen's picture (margin and rule), and of the More line under it


# How tall PAGE draws a thing, in css px, never under what a browser gives it: the characters per row are fewer than
# fit, so a screen filled by these numbers is at most one phone screen. cmd_report checks the picture that comes back.
def rows(text, per):
    return max(1, len(textwrap.wrap(str(text), per)))


def bar_h(name):
    return 28 + 26 * rows(f"{name} - {SCREENS_MAX} of {SCREENS_MAX}", 26)


def title_h(title):
    return 36 + 33 * rows(title, 18)


def line_h(line):
    return 13 + 25 * rows(line, 32)


def pages(title, lines, top):
    """split lines into screens no taller than a phone screen (`top`: the banner's height), between lines; a line
    taller than a whole screen goes on, after a clause, on the next. Nothing is cut."""
    room = SCREEN_H - top - title_h(title + " (9)")
    out, cur, used = [], [], 0
    for line in lines:
        line = " ".join(str(line).split())
        while line:
            h = line_h(line)
            if used + h <= room:
                cur.append(line)
                used += h
                break
            free = (room - used - 13) // 25   # rows left on this screen
            if h > room and free >= 3:   # taller than a whole screen: fill this one, ending on a clause
                w = line.split()
                cut = clause_cut(w, max(1, len(" ".join(textwrap.wrap(line, 32)[:free]).split()) - 1))
                cur.append(" ".join(w[:cut]))
                line = " ".join(["Continued:"] + w[cut:])
            out.append(cur)
            cur, used = [], 0
    if cur or not out:
        out.append(cur)
    return [(title if i == 0 else f"{title} ({i + 1})", p) for i, p in enumerate(out)]


def clause_cut(w, n):
    """how many of the words w to keep on a full screen of n free words: up to the last sentence end, else the last
    semicolon or colon, else the last comma, in the second half of the room; else n"""
    for marks in (".!?", ";:", ","):
        for i in range(min(n, len(w)), max(1, n // 2) - 1, -1):
            if w[i - 1][-1] in marks:
                return i
    return n


def fit(title, lines, room, more, top, tail=()):
    """pages() of lines then tail, held to `room` screens: the lines that do not fit become one line, more(count),
    above the tail"""
    tail = list(tail)
    got = pages(title, lines + tail, top)
    keep = len(lines)
    while len(got) > room and keep > 0:
        keep -= 1
        got = pages(title, lines[:keep] + [more(len(lines) - keep)] + tail, top)
    return got


def idea(run):
    """the user's idea in their words: the first quoted text of the first bullet under DIRECTIVE.md's "The user's
    words"; in a directive without that heading, its first quoted text"""
    text = read(os.path.join(run, "DIRECTIVE.md"))
    m = re.search(r"(?im)^#+\s*The user[’']s words\s*$", text)
    if m:
        text = re.split(r"(?m)^#+\s", text[m.end():], 1)[0]
        b = re.search(r"(?ms)^\s*[-*]\s+(.*?)(?=^\s*[-*]\s|\Z)", text)
        text = b.group(1) if b else text
    q = re.search(r'["“]([^"”]+)["”]', " ".join(text.split()))
    return q.group(1).strip() if q else ""


def titled(line):
    """the title a checker opened a finding or note with (`<title> | <detail>`, TITLE_WORDS words at most), or ''"""
    head, sep, rest = str(line).partition(" | ")
    head = " ".join(head.split())
    return head if sep and rest.strip() and 1 <= len(head.split()) <= TITLE_WORDS else ""


def output_fit(pics, room):
    """(css px of the output's first picture to show, whether the output goes on below that) for a screen with
    `room` css px left. The capture tool measured where the output may end without slicing a line or a table row
    (<n>.cuts.json beside the picture); a capture without those numbers ends where the room does."""
    first = pics[0]
    try:
        w, h = (int(x) for x in png_size(first).split("x"))
    except ValueError:
        return room, False
    part = h * 390.0 / w
    try:
        m = json.loads(read(re.sub(r"(-p\d+)?\.png$", "", first) + ".cuts.json", "{}"))
    except ValueError:
        m = {}
    num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)  # noqa: E731
    m = m if isinstance(m, dict) else {}
    total = m["height"] if num(m.get("height")) else part
    if len(pics) == 1 and total <= room:
        return min(part, total), False
    avail = min(room - MORE_H, part)
    ends = [c for c in (m.get("cuts") if isinstance(m.get("cuts"), list) else []) if num(c) and 0 < c <= avail]
    return (max(ends) if ends else avail), True


def scrubber(run, st, items):
    """a function that takes builder, checker and criterion ids and the worktree paths out of a line for the user"""
    short = {c["id"]: " ".join(str(c.get("short") or "").split()) for c in items}
    ids = sorted(short, key=len, reverse=True)

    def scrub(text):
        text = " ".join(str(text).split()).replace("…", "...")
        for path in (wt_root(st), os.path.dirname(wt_root(st))):
            text = re.sub(re.escape(path) + r"/?\S*", "the build folder", text)
        text = re.sub(r"\S*/wt/\S*", "the build folder", text)
        for cid in ids:
            text = re.sub(rf"(?<![\w/.-]){re.escape(cid)}(?![\w/-])", f'"{short[cid]}"' if short[cid] else "a criterion", text)
        text = re.sub(r"(?<![\w/.-])b([1-9])(?![\w/-])", r"build \1", text)
        return re.sub(r"(?<![\w/.-])k([1-9])(?![\w/-])", r"checker \1", text)
    return scrub


def money(d):
    return f"${d:,.2f}"


def count(n):
    return f"{n / 1e6:.2f} million" if n >= 1e6 else f"{int(n):,}"


def report_gallery(run, st, items, rnd):
    """the gallery items as records; for a run from before the gallery existed, its first 4 screen captures"""
    try:
        recs = json.loads(read(os.path.join(run, "gallery", "gallery.json"), ""))
        if isinstance(recs, list) and recs:
            return recs
    except ValueError:
        pass
    if gallery_items(run):
        return [{"title": " ".join(str(g["title"]).split()), "input": " ".join(str(g["input"]).split()), "pictures": [],
                 "error": "the gallery was not captured"} for g in gallery_items(run)] if st.get("merged") else []
    recs = []
    d = os.path.join(run, "gallery")
    for c in items:
        pics = sorted(glob.glob(os.path.join(run, "results", f"main.r{rnd}.{c['id']}*.png")), key=natural)
        if not c.get("screen") or not pics or len(recs) == 4:
            continue
        os.makedirs(d, exist_ok=True)
        n, copies = len(recs) + 1, []
        for i, pic in enumerate(pics, 1):
            copies.append(os.path.join(d, f"{n}.png" if len(pics) == 1 else f"{n}-p{i}.png"))
            shutil.copy(pic, copies[-1])
        shown = os.path.splitext(str(c["screen"]).split(None, 1)[-1])[0].replace("\\", "/").split("/")[-2:]
        recs.append({"title": f"Output {n}: " + " ".join(shown).replace("-", " ").replace("_", " "), "input": "not recorded",
                     "pictures": copies, "error": "", "legacy": True})
    if recs:
        write_gallery(run, st, recs)
    return recs


def screens(run, st):
    """the report as (title, lines, class, picture, css px of it shown) screens, every line `Label: value` and no
    written sentence but the user's own idea, quoted: the app (asked, start, on main, checks); one per gallery item
    (title, input, the real output as far as whole lines fit); fail or pass per check; the open notes by title; the
    run's numbers. SCREENS_MAX screens, each at most one phone screen."""
    items, _ = criteria(run)
    for c in items:   # the report names a check by its short title and has no other name for it
        if not " ".join(str(c.get("short") or "").split()):
            die(f"report: {c['id']} has no short in criteria.json (the title the report prints for a check, {SHORT_MAX} characters at most)")
    asked = idea(run)
    if not asked:
        die("report: DIRECTIVE.md quotes none of the user's words (the first bullet under `## The user's words`, in double quotes)")
    rnd = st.get("round", 1)
    target = st.get("target", "main")
    merged = st.get("merged")
    kept = st.get("kept") or read(jf(run, "j", rnd, "done")).strip()
    scrub = scrubber(run, st, items)
    top = bar_h(os.path.basename(st["project"]))
    if merged:
        kn = int(kept[1:])
        res = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", f"main.r{rnd}.json"), "[]"))}
    else:   # nothing merged: the build that came closest speaks for the run
        kn = int(kept[1:]) if kept else best_build(run, st, rnd)[0]
        res = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", f"b{kn}.r{rnd}.json"), "[]"))}
    ok = lambda c: bool(res.get(c["id"], {}).get("pass"))  # noqa: E731
    n_pass = sum(1 for c in items if ok(c))
    gal = report_gallery(run, st, items, rnd)
    no_pic = sum(1 for g in gal if not g["pictures"])

    # what the kept build's checker and the run left open: the titles; a line without a title is counted
    titles, untitled, not_done = [], 0, 0
    for word, label in (("finding", "Finding"), ("note", "Note")):
        for line in (checker_lines(run, kn, rnd, word) if kn else []):
            if titled(line):
                titles.append(f"{label}: {scrub(titled(line))}")
            else:
                untitled += 1
    for line in read(os.path.join(run, "NOTDONE.md")).splitlines():
        m = re.match(r"- \[[^\]]*\] (\S+): (.*)$", line)
        not_done += bool(m and m.group(1) in ("orchestrator", f"b{kn}"))
    counts = ([f"Untitled notes: {untitled}"] if untitled else []) + ([f"Not-done lines: {not_done}, NOTDONE.md"] if not_done else [])

    # 1: what was asked for, the start command and where the app stands
    start = " ".join(str((build_says(run, kn, rnd) if kn else {}).get("start") or "").split())
    first = [f'Asked: "{asked}"']
    if merged:
        if not start:
            die(f"report: the kept build recorded no start command ({os.path.relpath(jf(run, f'b{kn}', rnd, 'what.json'), run)}: "
                '{"what": ..., "start": ...})')
        first += [f"Start: {start}", f"On {target}: yes", f"Checks: {n_pass} of {len(items)} pass"]
    else:
        mdone = read(jf(run, "m", rnd, "done")).strip()
        why = "merge waiting" if mdone.startswith("blocked") else "merge undone" if mdone.startswith("undone") else "no build passed"
        first += ([f"Start: {start}"] if start else []) + [f"On {target}: no ({why})", f"Closest build: {n_pass} of {len(items)} checks pass"]
    if no_pic:
        first.append(f"Outputs without a picture: {no_pic}")
    clean = merged and n_pass == len(items) and not no_pic and not titles and not counts
    out = [(t, l, "ok" if clean else "bad", "", 0) for t, l in pages("The app", first, top)]

    # one screen per gallery item: its title, its input, then the real output down to the last whole line that fits
    for n, g in enumerate(gal, 1):
        title = scrub(g["title"])
        lines = ["Input: " + (" ".join(str(g.get("input") or "").split()) or "not recorded")]
        if not g["pictures"]:
            out.append((title, lines + ["Output: no picture"], "", "", 0))
            continue
        room = SCREEN_H - top - title_h(title) - sum(line_h(l) for l in lines) - PIC_TOP
        show, more = output_fit(g["pictures"], room)
        out.append((title, lines + ([f"More: gallery item {n}"] if more else []), "", g["pictures"][0], show))

    # the run: cost and time, beside the baseline run's when the project has one
    fig = figures(run, st)
    try:
        base = json.loads(read(os.path.join(os.path.dirname(run), "baseline.json"), "{}"))
    except ValueError:
        base = {}
    was = lambda key, fmt: f" (was {fmt(base[key])})" if isinstance(base.get(key), (int, float)) else ""  # noqa: E731
    builds = f"Builds: {fig['started']} started, {fig['stopped']} stopped, {fig['kept']} kept"
    if all(isinstance(base.get(k), (int, float)) for k in ("started", "stopped", "kept")):
        builds += f" (was {base['started']}, {base['stopped']}, {base['kept']})"
    the_run = [f"Cost: {money(fig['dollars'])}{was('dollars', money)}", f"Tokens: {count(fig['tokens'])}{was('tokens', count)}",
               f"Asking you: {span(fig['asking_s'])}{was('asking_s', span)}", f"Waiting: {span(fig['waiting_s'])}{was('waiting_s', span)}",
               f"Working: {span(fig['working_s'])}{was('working_s', span)}", builds]

    failed = [f"Fail: {scrub(c['short'])}" for c in items if not ok(c)]
    checked = (failed or ["Fail: none"]) + [f"Pass: {scrub(c['short'])}" for c in items if ok(c)]
    left = SCREENS_MAX - len(out) - 1   # screens for the checks and the open notes
    checks = fit("What was checked", checked, max(1, left - 1), lambda n: f"More checks: {n}, criteria.json", top)
    notes = fit("Open notes", titles, max(1, left - len(checks)), lambda n: f"More notes: {n}", top, counts)
    if not titles and not counts:
        notes = [("Open notes", ["Open notes: none"])]
    out += [(t, l, "bad" if failed else "", "", 0) for t, l in checks]
    out += [(t, l, "bad" if titles or counts else "", "", 0) for t, l in notes]
    out.append(("The run", the_run, "", "", 0))
    return out, fig


def hide(text):
    """text that cannot end the comment it is written into"""
    return text.replace("-->", "->")


def cmd_report(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    tool = phone_shot()
    if not tool:
        die("report: phone-shot.sh is not installed, no screens made")
    scr, fig = screens(run, st)
    if st.get("merged") and not st.get("reported_at"):
        legacy = os.path.join(run, "REPORT.md")   # a run reported before this field: its first report's time
        st["reported_at"] = os.path.getmtime(legacy) if os.path.exists(legacy) and st.get("reported") else time.time()
    d = os.path.join(run, "report")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    name = os.path.basename(st["project"])
    pngs, text, wrong = [], [], []
    for i, (title, lines, cls, pic, show) in enumerate(scr, 1):
        page = os.path.join(d, f"{i:02d}.html")
        over = [l for l in lines if not l.startswith("More: ")] if pic else lines   # the More line stands under the output
        body = "\n".join(f"<p>{html.escape(l)}</p>" for l in over)
        if pic:
            body += (f'\n<div class="pic" style="height:{show:g}px"><img src="../gallery/{html.escape(os.path.basename(pic))}" alt="output"></div>'
                     + "".join(f"\n<p>{html.escape(l)}</p>" for l in lines if l.startswith("More: ")))
        write(page, PAGE.format(name=html.escape(name), k=i, n=len(scr), cls=cls, title=html.escape(title), lines=body))
        base = os.path.join(d, f"{i:02d}")
        r = subprocess.run([tool, base, "html", page], capture_output=True, text=True)
        got = sorted(glob.glob(base + "*.png"))
        if r.returncode != 0 or not got:
            die(f"report: no picture of screen {i}: {' '.join((r.stdout + r.stderr).split())[-300:] or 'nothing printed'}")
        if os.path.exists(base + ".cuts.json"):
            os.remove(base + ".cuts.json")
        pngs.append(got[0])
        w, _, h = png_size(got[0]).partition("x")
        if len(got) != 1 or w != "780" or not h.isdigit() or int(h) > 2 * SCREEN_H:
            wrong.append(f"{os.path.basename(got[0])} {png_size(got[0])}" + (f" in {len(got)} parts" if len(got) != 1 else ""))
        # shown, a screen is its picture alone, starting a phone part of its own; its title and lines are text in a comment
        text.append(f"<!-- part -->\n<!-- {i} of {len(scr)}: {hide(title)}\n" + "".join(f"- {hide(l)}\n" for l in lines)
                    + f"-->\n![screen {i}](report/{i:02d}.png)\n")
    write(os.path.join(d, "screens.txt"), "\n".join(pngs) + "\n")
    write(os.path.join(run, "REPORT.md"), f"<!-- {hide(name)}: each screen is a picture; its title and lines are the comment over it -->\n\n"
          + "\n".join(text))
    st["figures"] = fig
    if st.get("merged"):
        st["reported"] = True
    save(run, st)
    if wrong:
        die(f"report: {len(pngs)} screens, but not one picture 780 px wide and at most {2 * SCREEN_H} tall: {', '.join(wrong)}")
    say(f"report: {len(pngs)} screens, each 780 px wide and as tall as its lines (list in report/screens.txt), text in REPORT.md; "
        f"{money(fig['dollars'])}, {count(fig['tokens'])} tokens; next: cleanup")


def main():
    ap = argparse.ArgumentParser(prog="autopilot.sh")
    sub = ap.add_subparsers(dest="cmd")

    def add(name, fn, *args):
        p = sub.add_parser(name)
        p.add_argument("--run", default="")
        p.set_defaults(fn=fn)
        for names, kw in args:
            p.add_argument(*names, **kw)
        return p
    restart = (["--restart"], {"action": "store_true"})
    which = (["which"], {})
    add("init", cmd_init)
    add("validate", cmd_validate)
    add("try", cmd_try)
    add("start", cmd_start, (["--builders"], {"type": int, "default": 3}), (["--stall-min"], {"type": float, "default": 0}))
    add("worktrees", cmd_worktrees)
    add("launch", cmd_launch, which, restart)
    add("check", cmd_check, which, restart)
    add("drop", cmd_drop, which)
    add("status", cmd_status)
    add("wait", cmd_wait, (["--minutes"], {"type": float, "default": 8}))
    add("judge", cmd_judge, restart)
    add("merge", cmd_merge, restart)
    add("round", cmd_round)
    add("report", cmd_report)
    add("cleanup", cmd_cleanup)
    add("self-check", cmd_self_check)
    add("finish", cmd_finish, (["--what"], {"default": ""}), (["--start"], {"default": ""}))
    add("stop-others", cmd_stop_others)
    add("gallery", cmd_gallery, restart)
    add("evaluator", cmd_evaluator)
    add("assume", cmd_assume, (["text"], {}), (["--not-done"], {"action": "store_true"}))
    j = sub.add_parser("_job")
    for n in ("rundir", "job", "round", "attempt"):
        j.add_argument(n)
    j.set_defaults(fn=cmd_job)
    a = ap.parse_args()
    if not a.cmd:
        say(read(SH).split("\n", 1)[1].split("\nhere=")[0].replace("\n", " "), 2)
    try:
        a.fn(a)
    except RuntimeError as e:
        die(f"{a.cmd}: failed: {e}")


if __name__ == "__main__":
    main()
