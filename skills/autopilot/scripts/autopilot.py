#!/usr/bin/env python3
"""autopilot.py: the steps of an unattended run, one subcommand each, one status line each (see autopilot.sh).

A run lives in <project>/plans/auto/<run-id>/: DIRECTIVE.md, criteria.json, state.json, ASSUMED.md, NOTDONE.md,
JUDGE.md, jobs/ (pid, done and wait files), logs/, results/ (check output), checks/ (checker findings), findings/
(what each builder gets in the next round), judge/, report/. Worktrees are outside the project, under
$AUTOPILOT_HOME/wt/<project>-<run-id>/ (default ~/.claude/autopilot), so criteria and checks are never inside one.

Jobs (b<k> a builder, k<k> the checker of builder k, j the judge, m the merge) run detached in their own process
group and are known by their files, so an orchestrator that died loses nothing: `status` reads the files again.
There is no time, round or cost limit on a run. A single check command is stopped after AUTOPILOT_CHECK_TIMEOUT
seconds (default 1800) and counts as failed, so one hung command cannot hold a run for ever.

Env: AUTOPILOT_HOME, AUTOPILOT_CLAUDE (the claude binary; tests use a stand-in), AUTOPILOT_CLAUDE_FLAGS (extra
claude flags), AUTOPILOT_STALL_MIN (15), AUTOPILOT_POLL (5 s), AUTOPILOT_PHONE_SHOT, AUTOPILOT_RESET_IN (tests:
seconds until the usage reset), AUTOPILOT_CHECK_TIMEOUT. Stdlib only; Python 3.8+.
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


def criteria(run):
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
    return items, ""


def crit_hash(items):
    core = [{k: str(c.get(k) or "") for k in ("id", "text", "check", "screen", "serve")} for c in items]
    return hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()


def frozen(run, st):
    """the criteria as fixed at the start; a later edit of anything but `passes` stops the run's commands"""
    items, err = criteria(run)
    if err:
        die(f"refused: {err}")
    if st.get("criteria_sha") and crit_hash(items) != st["criteria_sha"]:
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
            server = subprocess.Popen(["bash", "-c", serve], cwd=cwd, stdin=subprocess.DEVNULL, env=env,
                                      stdout=open(outfile + ".serve", "wb"), stderr=subprocess.STDOUT,
                                      start_new_session=True)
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
        try:
            if check:
                with open(outfile, "wb") as f:
                    p = subprocess.Popen(["bash", "-c", check], cwd=cwd, stdin=subprocess.DEVNULL, stdout=f,
                                         stderr=subprocess.STDOUT, env=env, start_new_session=True)
                    try:
                        r["exit"] = p.wait(timeout=CHECK_TIMEOUT)
                    except subprocess.TimeoutExpired:
                        kill_group(p.pid)
                        r["exit"], r["error"] = 124, f"no end after {int(CHECK_TIMEOUT)} s"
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
              f"- `{q} finish` records your committed work as done; run it last.\n"
              f"- `{q} assume \"<text>\"` records a refused action or a point you settled yourself.\n")
    found = read(os.path.join(run, "findings", f"b{k}.r{rnd - 1}.md")).strip()
    if found:
        prompt += f"\n## Findings on your build from round {rnd - 1}\n\n{found[-12000:]}\n"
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
        prompt = (f"Run {st['run']}: check build b{k}, round {rnd}. This folder is a clean checkout of its commit {sha[:10]}; "
                  f"the builder started from {st['base'][:10]} (`git diff {st['base'][:10]} HEAD` is its whole change).\n\n"
                  f"## Directive\n\n{read(os.path.join(run, 'DIRECTIVE.md')).strip()}\n\n## Criteria and what their commands gave here\n\n"
                  f"{summary}\n\nEnd with one line: `verdict: pass` or `verdict: fail`.\n")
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


def passers(run, st, rnd):
    return [k for k in range(1, st["builders"] + 1)
            if not os.path.exists(jf(run, f"b{k}", rnd, "dropped")) and read(jf(run, f"k{k}", rnd, "done")).strip() == "pass"]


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
    return st


def round_record(run, st, rnd, merge):
    rec = {"round": rnd, "builds": {}, "kept": read(jf(run, "j", rnd, "done")).strip(), "merge": merge}
    for k in range(1, st["builders"] + 1):
        if os.path.exists(jf(run, f"b{k}", rnd, "dropped")):
            rec["builds"][f"b{k}"] = "dropped"
        else:
            rec["builds"][f"b{k}"] = read(jf(run, f"k{k}", rnd, "done")).strip() or "unfinished"
    return rec


def survey(run, st):
    """(parts of the status line, the next steps) from the job files"""
    rnd, n = st["round"], st["builders"]
    if not st.get("base"):
        return ["not started"], ["start"]
    if st.get("merged"):
        nxt = ["report"] if not st.get("reported") else (["cleanup"] if not st.get("cleaned") else ["done"])
        return [f"{st.get('kept')} merged into {st['target']} at {st['merged'][:10]}"], nxt
    if not all(os.path.isdir(wt(st, f"b{k}")) for k in range(1, n + 1)):
        return ["no worktrees yet"], ["worktrees"]
    builds, checks, nxt, settled = [], [], [], True
    for k in range(1, n + 1):
        if os.path.exists(jf(run, f"b{k}", rnd, "dropped")):
            builds.append(f"b{k} dropped")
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
    items, err = criteria(run)
    if err:
        die(f"criteria: invalid: {err}")
    if not read(os.path.join(run, "DIRECTIVE.md")).strip():
        die("criteria: invalid: DIRECTIVE.md is missing or empty")
    not_false = [c["id"] for c in items if c["passes"]]
    if not_false and not load(run).get("base"):
        die(f"criteria: invalid: passes starts false ({', '.join(not_false)})")
    say(f"criteria: {len(items)} ok, each with a check or a screen capture; next: try")


def cmd_try(a):
    run = find_run(a.run)
    st = load(run)
    items, err = criteria(run)
    if err:
        die(f"criteria: invalid: {err}")
    head = git(st["project"], "rev-parse", "HEAD")
    co = checkout(st, "try", head)
    try:
        results = run_checks(run, items, co, "try")
    finally:
        drop_checkout(st, "try")
    bad = [r for r in results if r["error"]]
    st["tried"] = "" if bad else crit_hash(items)
    save(run, st)
    if bad:
        die(f"try: {len(bad)} of {len(results)} checks errored, rewrite them: " + "; ".join(f"{r['id']} ({clip(r['error'], 90)})" for r in bad))
    say(f"try: {len(results)} checks ran without an error ({passed(results)} already pass, {len(results) - passed(results)} fail as the work is not built); next: start")


def cmd_start(a):
    run = find_run(a.run)
    st = load(run)
    if st.get("base"):
        say(f"started: already, {st['builders']} builders from {st['base'][:10]} on {st['target']}; next: worktrees")
    items, err = criteria(run)
    if err:
        die(f"refused: {err}")
    if st.get("tried") != crit_hash(items):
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
              criteria_sha=crit_hash(items), restarts=0, history=[])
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
        if os.path.exists(jf(run, f"b{k}", st["round"], "dropped")):
            out.append(f"b{k}: dropped for this round")
            continue
        out.append(spawn(run, st, f"b{k}", a.restart))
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
        write(os.path.join(run, "JUDGE.md"), f"# Judge, run {st['run']}, round {rnd}\n\nkept: b{ps[0]}\npassed every check: b{ps[0]}\n\n"
              f"## Reason\n\nreason: b{ps[0]} is the only build that passed every check, so no judge compared it.\nkeep: b{ps[0]}\n")
        write(jf(run, "j", rnd, "done"), f"b{ps[0]}")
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
    for k in range(1, st["builders"] + 1):
        own = read(os.path.join(run, "checks", f"b{k}.r{rnd}.md")).strip()
        if os.path.exists(jf(run, f"b{k}", rnd, "dropped")):
            own = f"Your build was dropped from round {rnd} after repeated stalls; finish and run `finish` sooner."
        write(os.path.join(run, "findings", f"b{k}.r{rnd}.md"), "\n\n".join(x for x in (main, own) if x) + "\n")
    st.setdefault("history", []).append(round_record(run, st, rnd, "undone" if main else "none passed"))
    st["round"] = rnd + 1
    save(run, st)
    say(f"round {rnd + 1}: every builder gets its findings from round {rnd} (findings/b<k>.r{rnd}.md); next: launch all")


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
    if sha == st["base"]:
        die(f"{job}: not finished: this branch has no commit of yours yet")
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
    for name in ("main", "try"):
        drop_checkout(st, name)
    shutil.rmtree(wt_root(st), ignore_errors=True)
    st["cleaned"] = True
    save(run, st)
    say(f"cleanup: {n} worktrees removed; branches auto/{st['run']}/b1..b{st['builders']} are kept; next: done")


# ------------------------------------------------------------------------------------------------ the report
PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>RUN {id} - {k} of {n}</title><style>
html,body{{margin:0;padding:0;width:390px;height:844px;overflow:hidden;background:#fff;color:#111;
font:18px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif}}
.bar{{background:#b00020;color:#fff;font-weight:700;font-size:19px;padding:14px 16px}}
h1{{font-size:27px;line-height:1.2;margin:22px 16px 14px}}
p{{margin:0 16px 13px;overflow-wrap:anywhere}}
.ok h1{{color:#0a6b2b}}.bad h1{{color:#b00020}}
</style></head><body class="{cls}"><div class="bar">RUN {id} - {k} of {n}</div><h1>{title}</h1>
{lines}
</body></html>
"""


def screens(run, st):
    """the report as (title, lines, class) screens: a title and 4 to 7 short lines each, verdict first"""
    items, _ = criteria(run)
    rnd = st.get("round", 1)
    target = st.get("target", "main")
    merged = st.get("merged")
    kept = st.get("kept") or read(jf(run, "j", rnd, "done")).strip()
    main = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", f"main.r{rnd}.json"), "[]"))}
    kn = kept[1:] if kept else ""
    clean = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", f"b{kn}.r{rnd}.json"), "[]"))}
    own = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", f"b{kn}.self.json"), "[]"))}
    asm = [l[2:] for l in read(os.path.join(run, "ASSUMED.md")).splitlines() if l.startswith("- ")]
    nd = [l[2:] for l in read(os.path.join(run, "NOTDONE.md")).splitlines() if l.startswith("- ")]
    nd += [f"{c['id']} does not pass on {target}" for c in items if merged and not main.get(c["id"], {}).get("pass")]
    mdone = read(jf(run, "m", rnd, "done")).strip()
    if not merged:
        latest = [json.loads(read(os.path.join(run, "results", f"b{k}.r{rnd}.json"), "[]")) for k in range(1, st["builders"] + 1)]
        won = {r["id"] for res in latest for r in res if r.get("pass")}
        nd += [f"{c['id']} passes in no build of round {rnd}" for c in items if c["id"] not in won]
        nd.insert(0, clip(f"Not merged into {target}: {mdone or 'the run is not over'}", 56))
    end = st.get("finished") or time.time()
    took = span(end - st.get("started", end))   # wall clock, from `start` to the merge (or to now while it runs)
    n_pass = sum(1 for c in items if main.get(c["id"], {}).get("pass"))
    out = []
    out.append(("MERGED" if merged else "NOT MERGED", [
        f"Build {kept} (builder {kn} of {st['builders']}) is on {target}." if merged else f"No build is on {target} yet.",
        f"{n_pass} of {len(items)} criteria pass on {target}.",
        f"{st['builders']} builders, {rnd} round{'s' if rnd != 1 else ''}, {took}.",
        f"Assumed: {len(asm)}. Not done: {len(nd)}.",
        f"Commit {merged[:10]} on {target}." if merged else f"Round {rnd} is the latest.",
        f"Files: plans/auto/{st['run']}/",
    ], "ok" if merged and n_pass == len(items) and not nd else "bad"))
    for c in items:
        m, cl, ow = main.get(c["id"], {}), clean.get(c["id"], {}), own.get(c["id"], {})
        word = lambda r: ("pass" if r.get("pass") else "FAIL") if r else "not run"  # noqa: E731
        lines = [clip(c["text"], 56),
                 clip("Check: " + c["check"], 56) if c.get("check") else clip("Screen: " + c["screen"], 56),
                 f"On {target} after the merge: {word(m)}",
                 f"Clean checkout of {kept or 'the build'}: {word(cl)}",
                 f"The builder's own run: {word(ow)}",
                 clip("Last output: " + ((m or cl).get("tail") or "none"), 56)]
        if c.get("check") and c.get("screen"):
            lines.append(clip("Screen: " + c["screen"], 56))
        out.append((f"{c['id']}: {word(m) if m else word(cl)}", lines, "ok" if (m or cl).get("pass") else "bad"))
    judge = read(os.path.join(run, "JUDGE.md"))
    reasons = [re.sub(r"^\W*reason:\s*", "", l, flags=re.I).strip() for l in judge.splitlines() if re.match(r"(?i)^\W*reason:", l)]
    reasons = [r for r in reasons if r]
    hist = (st.get("history") or [{}])[-1].get("builds", {})
    ps = [b for b, v in sorted(hist.items()) if v == "pass"]
    outs = [f"{b} ({v})" for b, v in sorted(hist.items()) if v != "pass"]
    why = [f"Kept: {kept or 'nothing yet'}",
           f"Passed every check: {', '.join(ps) or 'none'}",
           f"Out: {', '.join(outs) or 'none'}",
           "A judge compared diffs and check output in pairs." if len(ps) > 1 else "One build passed, so no judge compared.",
           ] + [clip(r, 56) for r in reasons[:2]] + ["Full text: JUDGE.md"]
    out.append((f"Why {kept or 'a build'} was kept", why[:7], ""))
    for title, rows, empty in (("Assumed", asm, ["none", "No action was refused.", "No open point was decided for you.", "File: ASSUMED.md (empty)"]),
                               ("Not done", nd, ["none", "Every criterion passes on " + target + ".", "The merge is on " + target + ".", "Nothing waits for you."])):
        if not rows:
            out.append((title, empty, ""))
            continue
        pages = [rows[i:i + 5] for i in range(0, len(rows), 5)]
        for i, page in enumerate(pages):
            lines = [clip(r, 56) for r in page]
            lines += ["What was decided without you." if title == "Assumed" else "What is left for you.",
                      f"File: {'ASSUMED' if title == 'Assumed' else 'NOTDONE'}.md, {len(rows)} in all"]
            while len(lines) < 4:
                lines.append(f"Run {st['run']}")
            out.append((title + (f" ({i + 1} of {len(pages)})" if len(pages) > 1 else ""), lines, "bad" if title == "Not done" else ""))
    waits = len(read(os.path.join(run, "jobs", "limit.log")).splitlines())
    hl = [clip(f"Round {h['round']}: " + ", ".join(f"{b} {v}" for b, v in sorted(h["builds"].items())) + f"; {h['merge']}", 56)
          for h in (st.get("history") or [])[-3:]]
    out.append(("Rounds and time", [f"Rounds: {rnd}", f"Run time: {took}",
                                     f"Started {et(st.get('started'))}, ended {et(end)}",
                                     f"Restarts: {st.get('restarts', 0)}. Usage-limit waits: {waits}."] + hl, ""))
    return out


def cmd_report(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    tool = phone_shot()
    if not tool:
        die("report: phone-shot.sh is not installed, no screens made")
    d = os.path.join(run, "report")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    scr = screens(run, st)
    pngs, text, wrong = [], [], []
    for i, (title, lines, cls) in enumerate(scr, 1):
        page = os.path.join(d, f"{i:02d}.html")
        write(page, PAGE.format(id=html.escape(st["run"]), k=i, n=len(scr), cls=cls, title=html.escape(title),
                                lines="\n".join(f"<p>{html.escape(l)}</p>" for l in lines)))
        base = os.path.join(d, f"{i:02d}")
        r = subprocess.run([tool, base, "html", page], capture_output=True, text=True)
        got = sorted(glob.glob(base + "*.png"))
        if r.returncode != 0 or len(got) != 1:
            die(f"report: no picture of screen {i}: {clip((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else 'nothing printed', 160)}")
        pngs.append(got[0])
        if png_size(got[0]) != "780x1688":
            wrong.append(f"{os.path.basename(got[0])} {png_size(got[0])}")
        text.append(f"## RUN {st['run']} - {i} of {len(scr)}: {title}\n\n" + "\n".join(f"- {l}" for l in lines) + "\n")
    write(os.path.join(d, "screens.txt"), "\n".join(pngs) + "\n")
    write(os.path.join(run, "REPORT.md"), "\n".join(text))
    if st.get("merged"):
        st["reported"] = True
        save(run, st)
    if wrong:
        die(f"report: {len(pngs)} screens, but not 780x1688: {', '.join(wrong)}")
    say(f"report: {len(pngs)} screens of 780x1688, {scr[0][0]} first: {os.path.join(d, '01.png')} to {os.path.basename(pngs[-1])} (list in report/screens.txt); next: read each into the chat, then cleanup")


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
    add("finish", cmd_finish)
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
