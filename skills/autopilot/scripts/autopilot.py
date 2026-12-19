#!/usr/bin/env python3
"""autopilot.py: the steps of an unattended run, one subcommand each, one status line each (see autopilot.sh).

A run lives in <project>/plans/auto/<run-id>/: DIRECTIVE.md (with a `## Phase <n>` section per phase), criteria.json
(a `phase` on every criterion), state.json, directions/p<phase>/b<k>.md (builder k's Name: and Direction: for a phase), protected/ (check files
copied over a build before its checks), ASSUMED.md, NOTDONE.md, JUDGE.md, jobs/ (pid, done and wait files), logs/,
results/ (check output), checks/ (what each checker said), findings/ (b<k>.r<n>.json: the findings on a build, and
b<k>.r<n>.md: what builder k gets in the next round), checker-tests/p<phase>/ (tests the checkers wrote), judge/,
gallery/ (the app's real outputs on the kept build), report/. Worktrees are outside the project, under
$AUTOPILOT_HOME/wt/<project>-<run-id>/ (default ~/.claude/autopilot), so criteria and checks are never inside one.

A run goes phase by phase. In a round every builder builds the phase in a new session; when all have finished or
dropped out, each build's checks (phases 1 to p) run in a clean checkout, a checker reviews each build that passes
them, and a build is clean when it has no open finding. No clean build: the next round starts every builder on the
round's best build with its findings. A clean build: it is kept (a judge picks among two or more) and the next phase
starts every builder on it. After the last phase the kept build is branch auto/<run-id>/kept; `merge` runs only after
the report, on the user's yes.

Jobs (b<k> a builder, k<k> the checker of builder k, j the judge, m the merge, g the gallery) run detached in their own process
group and are known by their files, so an orchestrator that died loses nothing: `status` reads the files again.
Caps: every headless session gets `--max-budget-usd` (start --session-usd, default 6) and a phase has at most
start --rounds rounds (default 3); at that cap the run ends capped, unmerged. A single check command is stopped after
AUTOPILOT_CHECK_TIMEOUT seconds (default 1800) and counts as failed, so one hung command cannot hold a run for ever.

Env: AUTOPILOT_HOME, AUTOPILOT_CLAUDE (the claude binary; tests use a stand-in), AUTOPILOT_CLAUDE_FLAGS (extra
claude flags), AUTOPILOT_STALL_MIN (15), AUTOPILOT_POLL (5 s), AUTOPILOT_PHONE_SHOT, AUTOPILOT_RESET_IN (tests:
seconds until the usage reset), AUTOPILOT_CHECK_TIMEOUT, AUTOPILOT_RUN_AGENT (run-agent.sh), AUTOPILOT_PROJECTS (the
folder of interactive session logs, default ~/.claude/projects). Stdlib only; Python 3.8+.
"""
# hashlib, html, shutil and textwrap are imported where they are used: a run starts this file some sixty times, and they
# are a fifth of its start
import argparse
import datetime
import glob
import json
import os
import re
import shlex
import signal
import struct
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.realpath(__file__))
SH = os.path.join(HERE, "autopilot.sh")
START = "import sys; sys.path[0] = sys.argv.pop(1); import autopilot; autopilot.main()"   # as autopilot.sh does
POLL = float(os.environ.get("AUTOPILOT_POLL", "5"))
WAIT = POLL / 5  # the fixed waits below are these seconds at the default poll and shrink with it (tests set 0.1)
CHECK_TIMEOUT = float(os.environ.get("AUTOPILOT_CHECK_TIMEOUT", "1800"))
LIMIT_RE = re.compile(r"usage limit|hit your limit|limit reached|out of (extra )?usage|rate.?limit", re.I)
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
SCREEN_RE = re.compile(r"^(url|html|md|text) \S")
ALLOW_RULE = "Bash(~/.claude/skills/autopilot/scripts/autopilot.sh:*)"
SHORT_MAX, WHAT_WORDS, INPUT_WORDS, SCREENS_MAX, TITLE_WORDS, DIRECTION_WORDS = 60, 25, 40, 16, 8, 150
SESSION_USD, ROUNDS_CAP = 6.0, 3   # the default caps: dollars a headless session, rounds a phase
PARTS = ("directions", "phase seed", "findings send-back", "checker tests", "reseed", "judge", "merge wait", "caps")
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
        if "phase" in c and (not isinstance(c["phase"], int) or isinstance(c["phase"], bool) or c["phase"] < 1):
            return None, f"{cid}: phase is a whole number from 1"
        if strict and "phase" not in c:
            return None, f"{cid} has no phase (the number of the phase that builds it)"
        short = " ".join(str(c.get("short") or "").split())
        if strict and not short:
            return None, f"{cid} has no short (what the report prints for it, {SHORT_MAX} characters at most)"
        if len(short) > SHORT_MAX:
            return None, f"{cid}: short is {len(short)} characters; {SHORT_MAX} at most"
    if sorted({phase_no(c) for c in items}) != list(range(1, n_phases(items) + 1)):
        return None, f"the phases are numbered 1 to {n_phases(items)} with no gap"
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


def phase_no(c):
    p = c.get("phase")
    return p if isinstance(p, int) and not isinstance(p, bool) and p >= 1 else 1


def n_phases(items):
    return max(phase_no(c) for c in items)


def upto(items, p):
    """the criteria of phases 1 to p"""
    return [c for c in items if phase_no(c) <= p]


def directive_parts(run):
    """(the directive above its first `## Phase <n>` heading, {n: that phase's section})"""
    text = read(os.path.join(run, "DIRECTIVE.md"))
    heads = list(re.finditer(r"(?m)^##\s+Phase\s+(\d+)\b.*$", text))
    secs = {}
    for i, h in enumerate(heads):
        secs[int(h.group(1))] = text[h.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)].strip()
    return (text[:heads[0].start()] if heads else text).strip(), secs


def round_rec(st, rnd):
    """what state.json holds on round rnd (rounds are numbered through the whole run): its phase, the commit every
    branch started at, the build that commit came from, the findings carried into it"""
    rs = st.get("rounds") or []
    return rs[rnd - 1] if 0 < rnd <= len(rs) else {"phase": 1, "seed": st.get("base", ""), "from": "", "carried": []}


def phase_of(st, rnd):
    return int(round_rec(st, rnd).get("phase") or 1)


def phase_round(st, rnd):
    """the number of round rnd inside its phase"""
    return sum(1 for r in (st.get("rounds") or [])[:rnd] if r.get("phase") == phase_of(st, rnd)) or 1


def direction(run, p, k):
    """builder k's direction for phase p, from directions/p<p>/b<k>.md: {"name", "direction", "text"} (the text is
    the two opening lines and at most DIRECTION_WORDS words after them); {} when the file is missing or does not open
    with a `Name:` and a `Direction:` line"""
    lines = read(os.path.join(run, "directions", f"p{p}", f"b{k}.md")).strip().splitlines()
    m1 = re.match(r"Name:\s*(\S.*)$", lines[0]) if lines else None
    m2 = re.match(r"Direction:\s*(\S.*)$", lines[1]) if len(lines) > 1 else None
    if not m1 or not m2:
        return {}
    name, way = " ".join(m1.group(1).split()), " ".join(m2.group(1).split())
    rest = "\n".join(lines[2:]).strip()
    if len(rest.split()) > DIRECTION_WORDS:
        rest = " ".join(rest.split()[:DIRECTION_WORDS])
    return {"name": name, "direction": way, "text": f"Name: {name}\nDirection: {way}" + (f"\n\n{rest}" if rest else "")}


STOP_WORDS = set("""a an the and or but nor of to in on at by for with from into onto as is are was were be been being it its
this that these those each every any all both either one two three than then so such no not only own same other
others more most less least very can will would should could may might must do does did done has have had
which who whom whose what when where while how there here their them they he she his her you your we our us
i me my if else also just about over under up down out off again once way""".split())
TOO_ALIKE = 0.5   # the share of words two directions may have in common, names taken out, before they count as one plan


def plan_words(text, names):
    """the words that carry a direction's plan: lower case, a plural's s dropped, without numbers, the builders'
    names and the small words every sentence has"""
    out = []
    for w in re.findall(r"[a-z0-9]+", str(text).lower()):
        if w.isdigit() or w in STOP_WORDS or w in names:
            continue
        out.append(w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w)
    return out


def directions_wrong(run, p, n):
    """'' when each of the n builders has a direction file for phase p and the directions differ in substance: no two
    `Name:` or `Direction:` lines are equal, no two `Direction:` lines differ only in the builders' names (or
    numbers), and no two directions share TOO_ALIKE of their words once the names are taken out; else what is
    wrong, in words the direction session can act on"""
    got = {k: direction(run, p, k) for k in range(1, n + 1)}
    for k in got:
        if not got[k]:
            return f"directions/p{p}/b{k}.md is missing, or its first two lines are not `Name: ...` and `Direction: ...`"
    for field in ("name", "direction"):
        for i in got:
            for j in got:
                if i < j and same(got[i][field], got[j][field]):
                    return f"b{i}.md and b{j}.md have the same `{field.capitalize()}:` line ({clip(got[i][field], 80)}); every builder needs its own"
    names = {w for d in got.values() for w in re.findall(r"[a-z0-9]+", d["name"].lower())}
    for i in got:
        for j in got:
            if i < j and plan_words(got[i]["direction"], names) == plan_words(got[j]["direction"], names):
                return (f"the `Direction:` lines of b{i}.md and b{j}.md differ only in their names ({clip(got[i]['direction'], 80)}); "
                        f"each builder needs a different plan, not a different label")
    plans = {k: set(plan_words(d["text"].split("\n", 1)[1], names)) for k, d in got.items()}
    for i in got:
        for j in got:
            both = plans[i] | plans[j]
            if i < j and both and len(plans[i] & plans[j]) / len(both) >= TOO_ALIKE:
                return (f"b{i}.md and b{j}.md share {round(100 * len(plans[i] & plans[j]) / len(both))}% of their words once the names "
                        f"are taken out; each builder needs a plan of its own: where it begins, what it builds that the others do not")
    return ""


def origin(st, k, rnd):
    """the builder whose direction build k of round rnd follows: its own in a phase's first round; after a restart
    inside the phase every build goes on from one version, so it follows the direction that version was built by"""
    while phase_round(st, rnd) > 1 and round_rec(st, rnd).get("from"):
        k, rnd = int(round_rec(st, rnd)["from"][1:]), rnd - 1
    return k


def stopped_phase(run, st):
    """the phase in which the run stopped because the direction session twice wrote directions that were not
    different (0: it did not)"""
    if st.get("stopped"):
        return int(st["stopped"])
    rnd = st.get("round", 1)
    return phase_of(st, rnd) if os.path.exists(jf(run, "d", rnd, "failed")) else 0


def caps(st):
    c = st.get("caps") or {}
    return float(c.get("session") or SESSION_USD), int(c.get("rounds") or ROUNDS_CAP)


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
    import hashlib
    core = []
    for c in items:
        d = {k: str(c.get(k) or "") for k in ("id", "text", "check", "screen", "serve")}
        if c.get("short"):
            d["short"] = str(c["short"])
        if c.get("model"):
            d["model"] = "true"
        if "phase" in c:
            d["phase"] = str(c["phase"])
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


def pictures(base):
    """phone-shot.sh's pictures for the output name `base`, in order: <base>.png, or <base>-p1.png and so on"""
    of_base = re.compile(re.escape(base) + r"(-p\d+)?\.png")
    return sorted((p for p in glob.glob(glob.escape(base) + "*.png") if of_base.fullmatch(p)), key=natural)


def png_size(path):
    try:
        with open(path, "rb") as f:
            b = f.read(24)
        return "%dx%d" % struct.unpack(">II", b[16:24])
    except (OSError, struct.error):
        return "unreadable"


def kill_group(pid, child=None, wait=3.0):
    """end a process group, with SIGKILL when SIGTERM has not done it in `wait` seconds; `child` is the group's
    first process when this program started it: until it is polled a dead one still counts as alive"""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pid, sig)
        except OSError:
            return
        end = time.time() + wait
        while time.time() < end:
            if child:
                child.poll()
            try:
                os.killpg(pid, 0)
            except OSError:
                return
            time.sleep(0.1)


def start_server(serve, screen, cwd, env, logfile):
    """start a criterion's or gallery item's `serve` command and wait until its url answers, with an error page too (30 s at most)"""
    import urllib.error   # here, because it takes 40 ms of every other call
    import urllib.request
    server = subprocess.Popen(["bash", "-c", serve], cwd=cwd, stdin=subprocess.DEVNULL, env=env,
                              stdout=open(logfile, "wb"), stderr=subprocess.STDOUT, start_new_session=True)
    url = screen.split(" ", 1)[1] if screen.startswith("url ") else ""
    end = time.time() + 30
    while url and time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2).close()
            break
        except urllib.error.HTTPError:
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
            kill_group(p.pid, p)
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
                    for old in pictures(base):
                        os.remove(old)
                    s = subprocess.run([tool, base, kind, *shlex.split(src)], cwd=cwd, capture_output=True, text=True)
                    r["screens"] = pictures(base)
                    if s.returncode != 0 or not r["screens"]:
                        r["pass"] = False
                        r["screen_error"] = clip((s.stdout + s.stderr).strip().splitlines()[-1] if (s.stdout + s.stderr).strip() else "no picture", 200)
        finally:
            if server:
                kill_group(server.pid, server)
        r["seconds"] = round(time.time() - t0, 1)
        r["output"] = outfile if check else ""
        results.append(r)
    write(os.path.join(out_dir, f"{label}.json"), json.dumps(results, indent=1) + "\n")
    return results


def copy_protected(run, cwd):
    """copy <run>/protected/ (check files the director wrote) over cwd; the number of files copied"""
    import shutil
    src = os.path.join(run, "protected")
    n = sum(len(files) for _, _, files in os.walk(src))
    if n:
        shutil.copytree(src, cwd, dirs_exist_ok=True)
    return n


def behaviour(path):
    """what a checker's test file says it tests: its first comment line, else its file name in words"""
    for line in read(path).splitlines()[:5]:
        if line.startswith("# ") and line[2:].strip():
            return " ".join(line[2:].split())
    return " ".join(re.split(r"[-_]+", os.path.splitext(os.path.basename(path))[0]))


def checker_tests(run, before):
    """[(name, path)] of the tests the checkers wrote (checker-tests/p<phase>/*.sh) before the time `before`"""
    root = os.path.join(run, "checker-tests")
    out = []
    for path in sorted(glob.glob(os.path.join(root, "p*", "*.sh")), key=natural):
        try:
            if os.path.getmtime(path) < before:
                out.append((os.path.relpath(path, root), path))
        except OSError:
            pass
    return out


def run_tests(run, tests, cwd, label):
    """run each checker test with bash from the top of cwd; results go to results/<label>.tests.json"""
    if not tests:
        return []
    out_dir, root = os.path.join(run, "results"), os.path.join(run, "checker-tests")
    os.makedirs(out_dir, exist_ok=True)
    env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
    results = []
    for i, (name, path) in enumerate(tests, 1):
        outfile = os.path.join(out_dir, f"{label}.t{i}.txt")
        code, err = run_command(f"bash {shlex.quote(path)}", cwd, env, outfile)
        lines = [l for l in read(outfile).splitlines() if l.strip()]
        results.append({"test": name, "behaviour": behaviour(path), "pass": code == 0, "exit": code,
                        "tail": (err or (clip(lines[-1], 160) if lines else "")).replace(path, "the test").replace(root, "")})
    write(os.path.join(out_dir, f"{label}.tests.json"), json.dumps(results, indent=1) + "\n")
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
    import shutil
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
        p = subprocess.Popen([sys.executable, "-c", START, HERE, "_job", run, job, str(rnd), str(attempt)], stdin=subprocess.DEVNULL,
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
    """one headless claude, under the session's cost cap; at the usage limit wait for the reset and start it again.
    Returns (the result text, the result event); (None, {}) when claude did not start."""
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
        extra = shlex.split(os.environ.get("AUTOPILOT_CLAUDE_FLAGS", ""))
        cap = [] if "--max-budget-usd" in extra else ["--max-budget-usd", f"{caps(st)[0]:g}"]
        cmd = [os.environ.get("AUTOPILOT_CLAUDE") or "claude", "-p", text, "--agent", agent, *HEADLESS, *cap, *extra]
        write(jf(run, job, rnd, "cap"), cmd[cmd.index("--max-budget-usd") + 1] if "--max-budget-usd" in cmd else "")
        env = dict(os.environ, AUTOPILOT_RUN_DIR=run, AUTOPILOT_JOB=job, AUTOPILOT_ROUND=str(rnd), AUTOPILOT_SH=SH,
                   AUTOPILOT_PHASE=str(phase_of(st, rnd)))
        start = os.path.getsize(log)
        note(f"{job}: claude --agent {agent} starts in {cwd}")
        try:
            with open(log, "ab") as f:
                rc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
        except OSError as e:
            note(f"{job}: claude did not start: {e}")
            return None, {}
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
        return said, result


def at_cost_cap(result):
    return "budget" in str(result.get("subtype") or "")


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
    p, total = phase_of(st, rnd), n_phases(items)
    rec = round_rec(st, rnd)
    head, secs = directive_parts(run)
    start = f"build {rec['from']}'s commit" if rec.get("from") else "commit"
    if st.get("directions"):
        lead = ""
        if phase_round(st, rnd) > 1 and rec.get("from"):
            lead = (f"This round goes on from {rec['from']}'s build, so every builder now follows the direction that build "
                    f"was made by, and settles what is open on it:\n\n")
        way = f"## Your direction\n\n{lead}{direction(run, p, origin(st, k, rnd)).get('text') or 'none given'}"
    else:   # a run started before directions: the one approach line its director wrote for this builder
        way = f"## Your approach\n\n{read(os.path.join(run, 'approaches', f'b{k}.md')).strip() or 'none given'}"
    prompt = (f"Run {st['run']}, builder b{k} of {st['builders']}, phase {p} of {total}, round {phase_round(st, rnd)}. This folder is "
              f"your worktree, on branch {branch(st, k)}, started from {start} {str(rec.get('seed') or st['base'])[:10]}.\n\n"
              f"## Directive\n\n{head}\n\n{secs.get(p) or f'## Phase {p}'}\n\n"
              f"{way}\n\n"
              f"## Criteria of phases 1 to {p}\n\nEach is decided by its check, run from the top of this folder in a clean checkout.\n\n"
              f"{crit_list(upto(items, p), q)}\n\n"
              f"## Commands\n\n- `{q} self-check` runs every check here and prints which fail.\n"
              f"- `{q} finish --what \"<what you built, {WHAT_WORDS} words at most>\" --start \"<the command that starts it>\"` "
              f"records your committed work as done; run it last. The user reads both first, and the checker fails a build where either is untrue.\n"
              f"- `{q} assume \"<text>\"` records a refused action or a point you settled yourself; add `--not-done` for a part of the directive you left unbuilt.\n")
    found = read(os.path.join(run, "findings", f"b{k}.r{rnd - 1}.md")).strip() if phase_round(st, rnd) > 1 else ""
    if found:
        prompt += f"\n## Findings from round {phase_round(st, rnd) - 1}\n\n{found[:12000]}\n"
    if attempt > 1:
        prompt += "\nYou were started again after a stall or a crash: read `git status` and `git log` first, then go on.\n"
    _, result = run_claude(run, st, f"b{k}", rnd, "builder", prompt, wt(st, f"b{k}"), log)
    if at_cost_cap(result) and not os.path.exists(jf(run, f"b{k}", rnd, "done")):
        note(f"b{k}: the session ended at its cost cap of ${caps(st)[0]:g} before finish; out of this round")
        write(jf(run, f"b{k}", rnd, "dropped"), "cost cap")


def job_directions(run, st, items, rnd, log):
    """one session writes a direction per builder for the phase that starts; equal directions start it once more,
    and a second set that is not different stops the run"""
    p, n = phase_of(st, rnd), st["builders"]
    rec = round_rec(st, rnd)
    seed = str(rec.get("seed") or st["base"])
    head, secs = directive_parts(run)
    d = os.path.join(run, "directions", f"p{p}")
    os.makedirs(d, exist_ok=True)
    with Beat(log):
        co = checkout(st, "dir", seed)
    held = f"the version kept in phase {p - 1}" if p > 1 else "the commit the run started from"
    prompt = (f"Run {st['run']}, phase {p} of {st.get('phases') or p}: write one direction for each of the {n} builder{'s' if n != 1 else ''} "
              f"(b1 to b{n}) of this phase, as {d}/b<k>.md. This folder is a clean checkout of {held}, {seed[:10]}.\n\n"
              f"## Directive\n\n{head}\n\n{secs.get(p) or f'## Phase {p}'}\n\n"
              f"## Criteria of phase {p}\n\n{crit_list([c for c in items if phase_no(c) == p], SH)}\n")
    wrong = ""
    for attempt in (1, 2):
        if wrong:
            note(f"d: the directions were not accepted ({wrong}); the session starts once more")
        said, result = run_claude(run, st, "d", rnd, "direction-setter",
                                  prompt + (f"\n## Your first directions were not accepted\n\n{wrong}. Write every file again.\n" if wrong else ""),
                                  co, log)
        if not result:   # claude did not start, or was killed before its result: the job reads as exited and is restarted
            break
        wrong = directions_wrong(run, p, n)
        if not wrong:
            write(jf(run, "d", rnd, "done"), f"{n} directions")
            break
    else:
        note(f"d: the directions were not accepted a second time ({wrong}); the run stops")
        write(jf(run, "d", rnd, "failed"), wrong)
    drop_checkout(st, "dir")


def finding_of(line, kind):
    """a checker's line as a finding: its title (`<title> | <detail>`; without one, its first words) and the detail"""
    line = " ".join(str(line).split())
    title = titled(line)
    if title:
        return {"title": title, "detail": line.partition(" | ")[2].strip(), "kind": kind}
    return {"title": " ".join(line.split()[:TITLE_WORDS]), "detail": line, "kind": kind, "untitled": True}


def same(a, b):
    norm = lambda t: re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip()  # noqa: E731
    return norm(a) == norm(b)


def findings(run, k, rnd):
    """the findings on build k of round rnd: {"carried": [... with state open, fixed or left], "new": [...]}"""
    try:
        f = json.loads(read(os.path.join(run, "findings", f"b{k}.r{rnd}.json"), ""))
    except ValueError:
        f = {}
    return {"carried": list(f.get("carried") or []), "new": list(f.get("new") or [])} if isinstance(f, dict) else {"carried": [], "new": []}


def open_findings(f):
    return [x for x in f["carried"] if x.get("state") == "open"] + f["new"]


def job_checker(run, st, items, k, rnd, log):
    sha = read(jf(run, f"b{k}", rnd, "done")).strip().split()[0]
    rec = round_rec(st, rnd)
    p = phase_of(st, rnd)
    items = upto(items, p)
    with Beat(log):
        co = checkout(st, f"c{k}", sha)
        n = copy_protected(run, co)
        note(f"k{k}: checks of b{k} at {sha[:10]} in a clean checkout {co}" + (f", {n} protected file{'s' if n != 1 else ''} copied over it" if n else ""))
        results = run_checks(run, items, co, f"b{k}.r{rnd}")
        tests = run_tests(run, checker_tests(run, float(rec.get("at") or 0)), co, f"b{k}.r{rnd}")
    summary = results_md(items, results)
    head = f"# Check of b{k}, phase {p}, round {phase_round(st, rnd)}, commit {sha[:10]}\n\n## Commands, run in a clean checkout\n\n{summary}\n"
    carried = [dict(c, state="open", reason="") for c in rec.get("carried") or []]
    new = []
    for t in tests:   # a test a checker wrote that fails here is a finding, named by the behaviour it tests
        hit = [c for c in carried if c.get("kind") == "test" and same(c["title"], t["behaviour"])]
        if hit:
            hit[0]["state"] = "open" if not t["pass"] else "fixed"
        elif not t["pass"]:
            new.append({"title": t["behaviour"], "kind": "test",
                        "detail": f"a test the checker wrote for this behaviour fails here (exit {t['exit']}): {t['tail'] or 'no output'}"})
    if tests:
        bad = [t["behaviour"] for t in tests if not t["pass"]]
        head += f"\n## The checkers' tests\n\n{len(tests) - len(bad)} of {len(tests)} pass" + "".join(f"\n- FAIL: {b}" for b in bad) + "\n"
    out = os.path.join(run, "checks", f"b{k}.r{rnd}.md")
    said = ""
    if passed(results) < len(results):
        # a failed command decides it; the checker session is kept for builds whose commands all pass
        write(out, head + f"\nverdict: fail ({failing(results)})\n")
        verdict = "fail"
    else:
        what = build_says(run, k, rnd)
        back = "".join(f"carried: {c['title']} | {c['detail']}\n" for c in carried if c.get("kind") != "test")
        prompt = (f"Run {st['run']}: check build b{k}, phase {p} of {st.get('phases') or p}, round {phase_round(st, rnd)}. This folder is a clean "
                  f"checkout of its commit {sha[:10]}; the run started from {st['base'][:10]} (`git diff {st['base'][:10]} HEAD` is the whole "
                  f"change) and this round from {str(rec.get('seed') or st['base'])[:10]}.\n\n"
                  f"## Directive\n\n{read(os.path.join(run, 'DIRECTIVE.md')).strip()}\n\n## Criteria of phases 1 to {p} and what their commands gave here\n\n"
                  f"{summary}\n\n## What the builder says it built\n\n- What: {what.get('what') or 'not given'}\n"
                  f"- Start command: `{what.get('start') or 'not given'}`\n\n"
                  f"## Your tests\n\nWrite them to {os.path.join(run, 'checker-tests', f'p{p}')}/ (this phase is p{p}).\n")
        if back:
            prompt += (f"\n## Findings sent back to the builder\n\n{back}\n## The build's ANSWERS.md\n\n"
                       f"{read(os.path.join(co, 'ANSWERS.md')).strip()[:6000] or 'none'}\n")
        said, result = run_claude(run, st, f"k{k}", rnd, "checker", prompt, co, log)
        m = re.findall(r"(?mi)^\W*verdict:\s*(pass|fail)\b", said or "")
        if not m and at_cost_cap(result):
            m, said = ["fail"], (said or "") + f"\nfinding: Checker stopped at the cost cap | the checker's session ended at ${caps(st)[0]:g} before a verdict\nverdict: fail"
        if not m:
            note(f"k{k}: the checker gave no verdict line")
            drop_checkout(st, f"c{k}")
            return
        verdict = m[-1].lower()
        write(out, head + f"\n## Checker\n\n{said.strip()}\n")
        for word in ("finding", "note"):
            new += [finding_of(l, word) for l in checker_lines(run, k, rnd, word)]
        for word in ("fixed", "left", "open"):   # the checker's word on each finding that went back
            for line in checker_lines(run, k, rnd, word):
                title, _, reason = line.partition(" | ")
                for c in carried:
                    if c.get("kind") != "test" and same(c["title"], title) and (word != "left" or reason.strip()):
                        c["state"], c["reason"] = word, " ".join(reason.split())
        if verdict == "fail" and not new and not [c for c in carried if c["state"] == "open"]:
            reason = " ".join((said or "").split()) or "the checker failed the build and gave no reason"
            new.append(finding_of(reason, "finding"))
    drop_checkout(st, f"c{k}")
    f = {"carried": carried, "new": new}
    write(os.path.join(run, "findings", f"b{k}.r{rnd}.json"), json.dumps(f, indent=1) + "\n")
    n_open = len(open_findings(f))
    write(jf(run, f"k{k}", rnd, "done"), "fail" if verdict == "fail" else f"open {n_open}" if n_open else "pass")


def out_of_round(run, k, rnd):
    """"dropped" (after stalls, or a session that ended at its cost cap) or "" for a build still in the round"""
    return "dropped" if os.path.exists(jf(run, f"b{k}", rnd, "dropped")) else ""


def clean_builds(run, st, rnd):
    """the builds of the round that passed every check and their checker and have no open finding"""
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
    """the checker's lines on build k that start with `<word>:` (finding, note, fixed, left, open), without the label"""
    text = read(os.path.join(run, "checks", f"b{k}.r{rnd}.md")).split("\n## Checker\n", 1)
    out = []
    for line in (text[1] if len(text) == 2 else "").splitlines():
        m = re.match(rf"(?i)^\W*{word}:\s*(.+)$", line)
        if m:
            out.append(m.group(1).strip())
    return out


def keep_only(run, st, rnd, k):
    text = (f"# Judge, run {st['run']}, phase {phase_of(st, rnd)}\n\nkept: b{k}\nclean builds: b{k}\n\n"
            f"## Reason\n\nreason: b{k} is the only clean build of the round, so no judge compared it.\nkeep: b{k}\n")
    write(os.path.join(run, "JUDGE.md"), text)
    write(os.path.join(run, "judge", f"r{rnd}", "JUDGE.md"), text)   # JUDGE.md is the last phase's; the report reads each phase's
    write(jf(run, "j", rnd, "done"), f"b{k}")


def job_judge(run, st, items, rnd, log):
    import shutil
    ps = clean_builds(run, st, rnd)
    p = phase_of(st, rnd)
    d = os.path.join(run, "judge", f"r{rnd}")
    os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(run, "DIRECTIVE.md"), os.path.join(d, "DIRECTIVE.md"))
    write(os.path.join(d, "criteria.md"), crit_list(upto(items, p), SH) + "\n")
    for k in ps:
        sha = read(jf(run, f"b{k}", rnd, "done")).strip().split()[0]
        write(os.path.join(d, f"b{k}.diff"), git(st["project"], "diff", st["base"], sha) + "\n")
        write(os.path.join(d, f"b{k}.stat"), git(st["project"], "diff", "--stat", st["base"], sha) + "\n")
        shutil.copy(os.path.join(run, "checks", f"b{k}.r{rnd}.md"), os.path.join(d, f"b{k}.checks.md"))
        if st.get("directions"):
            write(os.path.join(d, f"b{k}.direction.md"), (direction(run, p, origin(st, k, rnd)).get("text") or "none given") + "\n")
        else:
            write(os.path.join(d, f"b{k}.approach.md"), read(os.path.join(run, "approaches", f"b{k}.md")).strip() + "\n")
    names = ", ".join(f"b{k}" for k in ps)
    prompt = (f"Run {st['run']}, phase {p} of {st.get('phases') or p}: {len(ps)} builds are clean (every check of phases 1 to {p} passes "
              f"and no finding is open): {names}. This folder holds DIRECTIVE.md, criteria.md and, per build, b<k>.diff (its whole "
              f"change), b<k>.stat, b<k>.checks.md (check output and what the checker said) and "
              f"{'b<k>.direction.md (the direction it was built by)' if st.get('directions') else 'b<k>.approach.md'}. The build you keep "
              f"is the one every builder starts the next phase from.\n")
    said, _ = run_claude(run, st, "j", rnd, "judge", prompt, d, log)
    m = re.findall(r"(?mi)^\W*keep:\s*b(\d+)\b", said or "")
    if not m or int(m[-1]) not in ps:
        note("j: the judge named no build that is clean")
        return
    keep = int(m[-1])
    text = (f"# Judge, run {st['run']}, phase {p}\n\nkept: b{keep}\nclean builds: {names}\n\n"
            f"## The judge's comparison\n\n{said.strip()}\n")
    write(os.path.join(run, "JUDGE.md"), text)
    write(os.path.join(d, "JUDGE.md"), text)
    write(jf(run, "j", rnd, "done"), f"b{keep}")


def job_merge(run, st, items, rnd, log):
    """the user's yes: merge the kept build into the target branch, run every check there, undo the merge when one fails"""
    proj, target = st["project"], st["target"]
    keep, sha = st["kept"], st["kept_sha"]
    done = jf(run, "m", rnd, "done")
    cur = git(proj, "branch", "--show-current")
    if cur != target:
        return write(done, f"blocked the project is on branch {cur or 'none'}, not {target}")
    changed = dirty(proj)
    if changed:
        return write(done, f"blocked {target} has {len(changed)} uncommitted change(s): {clip(changed[0], 60)}")
    before = git(proj, "rev-parse", "HEAD")
    r = subprocess.run(["git", "merge", "--no-ff", "-m", f"autopilot {st['run']}: merge {keep} (the kept build)", sha],
                       cwd=proj, capture_output=True, text=True)
    if r.returncode != 0:
        git(proj, "merge", "--abort", check=False)
        write(os.path.join(run, "results", f"main.r{rnd}.md"), f"`git merge` of {keep} into {target} at {before[:10]} stopped:\n\n```\n{(r.stdout + r.stderr).strip()}\n```\n")
        return write(done, f"undone the merge of {keep} into {target} had conflicts")
    after = git(proj, "rev-parse", "HEAD")
    note(f"m: merged {keep} into {target} at {after[:10]}; checks on {target}")
    with Beat(log):
        co = checkout(st, "main", after)
        copy_protected(run, co)
        results = run_checks(run, items, co, f"main.r{rnd}")
        drop_checkout(st, "main")
    if passed(results) == len(results):
        return write(done, f"ok {after} {before}")
    if git(proj, "rev-parse", "HEAD") == after and not [l for l in dirty(proj) if not l.startswith("??")]:
        git(proj, "reset", "--hard", before)
        undone = f"the merge was undone ({target} is back at {before[:10]})"
    else:
        undone = f"{target} moved after the merge, so the merge commit {after[:10]} is still there"
    write(os.path.join(run, "results", f"main.r{rnd}.md"), f"After the merge of {keep} into {target} these checks failed on {target}; {undone}.\n\n{results_md(items, results)}\n")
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
    import html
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
    """capture each gallery item on the kept build: its `run` command (if any), then a picture of its `screen`"""
    import shutil
    d = os.path.join(run, "gallery")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    tool = phone_shot()
    env = dict(os.environ, AUTOPILOT_RUN_DIR=run)
    recs = []
    with Beat(log):
        co = checkout(st, "gal", st["kept_sha"])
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
                    rec["pictures"] = pictures(base)
                    if s.returncode != 0 or not rec["pictures"]:
                        rec["error"] = "no picture of this output could be taken"
                        note(f"g: item {i}: {(s.stdout + s.stderr).strip()[-300:]}")
            finally:
                if server:
                    kill_group(server.pid, server)
            recs.append(rec)
        drop_checkout(st, "gal")
    write_gallery(run, st, recs)
    good = sum(1 for r in recs if r["pictures"])
    write(jf(run, "g", rnd, "done"), f"{good} of {len(recs)} captured")


# ------------------------------------------------------------------------------------------------ cost and time
def log_cost(path):
    """what one job log says the session cost: its `result` lines (one per start; a job stopped at the usage limit
    has several), or, for a session killed before its result, the usage of each message once"""
    out = {"size": os.path.getsize(path), "dollars": 0.0, "seconds": 0.0, "turns": 0, "tokens": 0, "model": "", "results": 0}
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
    out["results"] = results
    out["dollars"], out["seconds"] = round(out["dollars"], 4), round(out["seconds"], 1)
    return out


def ledger(run, st):
    """fold the logs of ended headless jobs into st["jobs"]; True when something changed. A log is read again only
    when its size changed."""
    jobs, changed = st.setdefault("jobs", {}), False
    for path in glob.glob(os.path.join(run, "logs", "*.log")):
        m = re.match(r"(.+)\.r(\d+)\.a\d+\.log$", os.path.basename(path))
        if not m:
            continue
        name = os.path.basename(path)[:-4]
        try:
            if jobs.get(name, {}).get("size") == os.path.getsize(path) and "results" in jobs[name]:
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


def all_costs(run, st):
    """what every file in logs/ cost, by log name: the ledger's entry when the log has not changed, else read now"""
    known, out = st.get("jobs") or {}, {}
    for path in glob.glob(os.path.join(run, "logs", "*.log")):
        name = os.path.basename(path)[:-4]
        try:
            j = known.get(name) or {}
            out[name] = j if j.get("size") == os.path.getsize(path) and "results" in j else log_cost(path)
        except OSError:
            continue
    return out


def dollars_of(jobs):
    """the dollars of every session: a session with a result line cost what the line says; one that ended without
    (killed, or crashed) is priced from its tokens at the dollars a token of the run's sessions on the same model
    (of all its sessions when none ran on that model)"""
    jobs = list(jobs)
    priced = [j for j in jobs if j.get("results") and j.get("tokens")]

    def rate(model):
        same_model = [j for j in priced if j.get("model") == model] or priced
        tokens = sum(j["tokens"] for j in same_model)
        return sum(j["dollars"] for j in same_model) / tokens if tokens else 0.0
    return sum(j["dollars"] if j.get("results") else j.get("tokens", 0) * rate(j.get("model")) for j in jobs)


def figures(run, st):
    """the run's cost and time: dollars and tokens of every file in logs/, asking (created to start), waiting (start
    to the first launch, plus waits for the usage reset), working (first launch to the kept build, less those
    waits), the whole run, builder sessions started. The run a report compares with goes through this same code."""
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
    jobs = all_costs(run, st).values()
    return {"run": st.get("run", ""), "dollars": round(dollars_of(jobs), 2),
            "tokens": sum(j["tokens"] for j in jobs) + interactive_tokens(st, created, now),
            "asking_s": int(max(0, started - created)), "waiting_s": int(max(0, launched - started) + waits),
            "working_s": int(max(0, finished - launched - waits)), "wall_s": int(max(0, finished - created)),
            "started": len(glob.glob(os.path.join(run, "jobs", "b*.r*.pid"))),
            "kept": 1 if st.get("kept_sha") or st.get("merged") else 0}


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
        elif job == "d":
            job_directions(run, st, items, rnd, log)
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
        st["merged_at"] = os.path.getmtime(jf(run, "m", rnd, "done"))
        mark_passes(run, os.path.join(run, "results", f"main.r{rnd}.json"))
        save(run, st)
    failed = jf(run, "d", rnd, "failed")
    if os.path.exists(failed) and not st.get("stopped"):
        st["stopped"], st["finished"] = phase_of(st, rnd), os.path.getmtime(failed)
        save(run, st)
    if ledger(run, st):
        save(run, st)
    return st


def mark_passes(run, results_file):
    """write into criteria.json which criteria pass, from one results file"""
    got = {r["id"]: r["pass"] for r in json.loads(read(results_file, "[]"))}
    raw = json.loads(read(os.path.join(run, "criteria.json")))
    for c in (raw["criteria"] if isinstance(raw, dict) else raw):
        c["passes"] = bool(got.get(c["id"]))
    write(os.path.join(run, "criteria.json"), json.dumps(raw, indent=1) + "\n")


def survey(run, st):
    """(parts of the status line, the next steps) from the job files"""
    rnd, n = st["round"], st["builders"]
    if not st.get("base"):
        return ["not started"], ["start"]
    if st.get("kept_sha") or st.get("capped") or stopped_phase(run, st):
        if stopped_phase(run, st):
            parts = [f"stopped: directions, phase {stopped_phase(run, st)}", "nothing is merged"]
        elif st.get("capped"):
            parts = [f"capped: round cap, phase {st['capped']}", "nothing is merged"]
        elif st.get("merged"):
            parts = [f"{st['kept']} merged into {st['target']} at {st['merged'][:10]}"]
        else:
            ms, md = job_state(run, st, "m", rnd)
            parts = [f"{st['kept']} kept as branch {kept_branch(st)} at {st['kept_sha'][:10]}",
                     "merge: " + ("waiting for the yes" if ms == "idle" else md if ms == "done" else ms + (f" ({md})" if md else ""))]
        gs, gd = job_state(run, st, "g", rnd)
        if st.get("kept_sha") and gallery_items(run) and gs != "done" and not st.get("reported"):
            parts.append(f"gallery: {gs}" + (f" ({gd})" if gd else ""))
            return parts, ["gallery" if gs == "idle" else "gallery --restart" if gs in ("exited", "stalled") else "wait"]
        if not st.get("reported"):
            return parts, ["report"]
        if not st.get("cleaned"):
            return parts, ["cleanup"]
        return parts, ["done" if st.get("evaluator") else "evaluator"]
    if not all(os.path.isdir(wt(st, f"b{k}")) for k in range(1, n + 1)):
        return ["no worktrees yet"], ["worktrees"]
    if directions_due(run, st):   # a phase starts with one session that writes every builder its own direction
        ds, dd = job_state(run, st, "d", rnd)
        return ([f"directions: {'none yet' if ds == 'idle' else ds}" + (f" ({dd})" if dd else "")],
                ["directions" if ds == "idle" else "directions --restart" if ds in ("exited", "stalled") else "wait"])
    builds, nxt, built, done = [], [], [], True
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
        if s == "done":
            built.append(k)
        else:
            done = False
    checks, settled = [], done
    if done:   # the checks start when every builder of the round has finished or dropped out: nobody is cut short
        for k in built:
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
        if not clean_builds(run, st, rnd):
            nxt.append("round")
        else:
            keep = read(jf(run, "j", rnd, "done")).strip()
            js, jd = job_state(run, st, "j", rnd)
            if not keep:
                parts.append(f"judge: {js}" + (f" ({jd})" if jd else ""))
                nxt.append("judge" if js == "idle" else "judge --restart" if js in ("exited", "stalled") else "wait")
            else:
                parts.append(f"kept: {keep}")
                nxt.append("phase")
    if not nxt:
        nxt = ["wait"]
    if "wait" in nxt and len(nxt) > 1:
        nxt.remove("wait")
    return parts, nxt


def directions_due(run, st):
    """True in a phase's first round until its directions are written (never in a run started with approaches)"""
    rnd = st.get("round", 1)
    return bool(st.get("directions")) and phase_round(st, rnd) == 1 and not os.path.exists(jf(run, "d", rnd, "done"))


def kept_branch(st):
    return f"auto/{st['run']}/kept"


def status_line(run, st):
    st = absorb(run, st)
    parts, nxt = survey(run, st)
    limit = float(read(os.path.join(run, "jobs", "limit"), "0").strip() or 0)
    if limit > time.time():
        parts.append(f"usage limit until {et(limit)}")
    rnd = st.get("round", 1)
    head = f"run {st['run']} phase {phase_of(st, rnd)} of {st.get('phases') or 1} round {phase_round(st, rnd)}"
    return head + " | " + " | ".join(parts) + " | next: " + "; ".join(nxt), (parts, nxt)


def assumed(run, who, text, not_done=False):
    name = "NOTDONE.md" if not_done else "ASSUMED.md"
    path = os.path.join(run, name)
    n = len([l for l in read(path).splitlines() if l.startswith("- ")]) + 1
    append(path, f"- [{et()}] {who}: {' '.join(text.split())}\n")
    return n


# ------------------------------------------------------------------------------------------------ subcommands
def cmd_init(a):
    import shutil
    proj = project_root(os.getcwd())
    if not git_ok(proj, "rev-parse", "HEAD"):
        die("refused: this repository has no commit yet; make one first")
    info = os.path.join(proj, ".git", "info", "exclude")
    if os.path.isdir(os.path.join(proj, ".git")) and "plans/auto/" not in read(info):
        append(info, "plans/auto/\n")
    changed = dirty(proj)
    if changed:
        die(f"refused: the tree has {len(changed)} uncommitted change(s), first {clip(changed[0], 60)}; commit or stash them, then start again")
    src, raw = "", None
    if a.from_run:   # the directive, criteria and gallery items of an earlier run; this run is compared with it
        src = os.path.abspath(a.from_run)
        old, err = criteria(src)
        if err or not read(os.path.join(src, "DIRECTIVE.md")).strip():
            die(f"refused: {src} is not a run folder with a directive and criteria ({err or 'DIRECTIVE.md is missing or empty'})")
        raw = json.loads(read(os.path.join(src, "criteria.json")))
        for c in (raw["criteria"] if isinstance(raw, dict) else raw):
            c["passes"] = False
    rid = time.strftime("%m%d") + "-" + os.urandom(2).hex()
    run = os.path.join(proj, "plans", "auto", rid)
    os.makedirs(run)
    st = {"run": rid, "project": proj, "created": time.time(), "round": 1, "builders": 3}
    if not src:
        save(run, st)
        say(f"run {rid}: created {run}; write DIRECTIVE.md and criteria.json there, then validate")
    shutil.copy(os.path.join(src, "DIRECTIVE.md"), os.path.join(run, "DIRECTIVE.md"))
    write(os.path.join(run, "criteria.json"), json.dumps(raw, indent=1) + "\n")
    if os.path.isdir(os.path.join(src, "protected")):
        shutil.copytree(os.path.join(src, "protected"), os.path.join(run, "protected"))
    st["against"] = src
    save(run, st)
    g = len(gallery_items(run))
    say(f"run {rid}: created {run} from {src}: its directive, {len(old)} criteria and {g} gallery item{'s' if g != 1 else ''}; "
        f"give every criterion a phase and the directive a section per phase, then validate")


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
    secs = directive_parts(run)[1]
    missing = [p for p in range(1, n_phases(items) + 1) if p not in secs]
    if missing:
        die(f"criteria: invalid: DIRECTIVE.md has no `## Phase {missing[0]}` section (one per phase: what that phase builds)")
    n = n_phases(items)
    say(f"criteria: {len(items)} ok in {n} phase{'s' if n != 1 else ''}, each with a short line and a check or a screen capture; "
        f"gallery: {len(gallery_items(run))} item(s); next: try")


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
    if a.session_usd <= 0 or a.rounds < 1:
        die("refused: the caps are a dollar amount over 0 a session and 1 or more rounds a phase")
    proj = st["project"]
    changed = dirty(proj)
    if changed:
        die(f"refused: the tree has {len(changed)} uncommitted change(s), first {clip(changed[0], 60)}")
    target = git(proj, "branch", "--show-current")
    if not target:
        die("refused: the project is on no branch (detached HEAD)")
    base, n = git(proj, "rev-parse", "HEAD"), n_phases(items)
    st.update(builders=a.builders, base=base, target=target, started=time.time(), phases=n, round=1,
              caps={"session": float(a.session_usd), "rounds": int(a.rounds)},
              rounds=[{"phase": 1, "seed": base, "from": "", "at": time.time(), "carried": []}],
              criteria_sha=crit_hash(items, gallery_items(run)), restarts=0, directions=True)
    if a.stall_min:
        st["stall_min"] = a.stall_min
    save(run, st)
    say(f"started: run {st['run']}, {a.builders} builder{'s' if a.builders != 1 else ''} from {st['base'][:10]} on {target}, "
        f"{n} phase{'s' if n != 1 else ''}, caps ${a.session_usd:g} a session and {a.rounds} round{'s' if a.rounds != 1 else ''} a phase; "
        f"next: hand over to the orchestrator")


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
    say(f"worktrees: {st['builders']} under {wt_root(st)} ({made} made now), branches auto/{st['run']}/b1..b{st['builders']}; next: {'directions' if directions_due(run, st) else 'launch all'}")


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
    if stopped_phase(run, st):
        die(f"refused: the run stopped in phase {stopped_phase(run, st)} (directions); next: {'; '.join(survey(run, st)[1])}")
    if directions_due(run, st):
        die(f"refused: the builders of phase {phase_of(st, st['round'])} have no directions yet; next: {'; '.join(survey(run, st)[1])}")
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


def cmd_directions(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    frozen(run, st)
    if not st.get("base"):
        die("refused: the run is not started")
    rnd = st["round"]
    p, n = phase_of(st, rnd), st["builders"]
    if stopped_phase(run, st):
        die(f"refused: the run stopped in phase {stopped_phase(run, st)}: the directions were twice not different; next: {'; '.join(survey(run, st)[1])}")
    if not directions_due(run, st):
        why = ("this run was started with approaches" if not st.get("directions") else
               f"phase {p} has its directions (directions/p{p}/)" if phase_round(st, rnd) == 1 else
               f"directions are written at the start of a phase, and phase {p} is in round {phase_round(st, rnd)}")
        say(f"directions: nothing to write, {why}; next: {'; '.join(survey(run, st)[1])}")
    say("directions: " + spawn(run, st, "d", a.restart).replace("d:", f"one session writes a direction for each of the {n} builder{'s' if n != 1 else ''} of phase {p}:"))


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
    frozen(run, st)
    rnd = st["round"]
    _, nxt = survey(run, st)
    keep = read(jf(run, "j", rnd, "done")).strip()
    if keep:
        say(f"judge: already kept {keep}; reason in JUDGE.md; next: phase")
    if not any(x.startswith("judge") for x in nxt) and job_state(run, st, "j", rnd)[0] == "idle":
        die(f"refused: not ready for the judge; next: {'; '.join(nxt)}")
    ps = clean_builds(run, st, rnd)
    if len(ps) == 1:
        keep_only(run, st, rnd, ps[0])
        say(f"judge: b{ps[0]} is the only clean build of the round; kept without a judge; next: phase")
    say("judge: " + spawn(run, st, "j", a.restart).replace("j:", f"comparing {', '.join('b%d' % k for k in ps)}:"))


def cmd_merge(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    frozen(run, st)
    rnd = st["round"]
    if st.get("stopped"):
        die(f"refused: no build is kept; the run stopped in phase {st['stopped']} because the directions were twice not different")
    if st.get("merged"):
        say(f"merge: already done, {st['kept']} is on {st['target']} at {st['merged'][:10]}")
    if not st.get("kept_sha"):
        die("refused: no build is kept; " + (f"the run stopped at the round cap in phase {st['capped']}" if st.get("capped") else "the run is not over"))
    if not st.get("reported"):
        die("refused: the merge waits for the user's yes, which the evaluator asks for after the report; next: " + "; ".join(survey(run, st)[1]))
    done = read(jf(run, "m", rnd, "done")).strip()
    if done and a.restart:   # blocked or undone: the user asked again
        os.remove(jf(run, "m", rnd, "done"))
        os.remove(jf(run, "m", rnd, "pid"))
    elif done:
        say(f"merge: {done}; add --restart to try it again")
    say("merge: " + spawn(run, st, "m", a.restart and not done).replace("m:", f"{st['kept']} into {st['target']}, then the checks on {st['target']}:"))


def reset_branches(st, sha):
    """put every builder's branch and worktree on one commit"""
    for k in range(1, st["builders"] + 1):
        path = wt(st, f"b{k}")
        if os.path.isdir(path):
            git(path, "reset", "--hard", sha)
            git(path, "clean", "-fd")
        else:
            git(st["project"], "branch", "-f", branch(st, k), sha)


def cmd_round(a):
    run = find_run(a.run)
    st = load(run)
    items = frozen(run, st)
    rnd = st["round"]
    p, pr = phase_of(st, rnd), phase_round(st, rnd)
    _, nxt = survey(run, st)
    if "round" not in nxt:
        die(f"refused: round {pr} of phase {p} is not over or has a clean build; next: {'; '.join(nxt)}")
    if pr >= caps(st)[1]:
        st["capped"], st["finished"] = p, time.time()
        save(run, st)
        say(f"round: capped, phase {p} had {pr} round{'s' if pr != 1 else ''} (the cap) and no clean build; the run ends, nothing is merged; next: report")
    n = st["builders"]
    best = best_build(run, st, rnd)
    rec = round_rec(st, rnd)
    sha, found, carried, aside, why = rec.get("seed") or st["base"], [], [], [], ""
    if best:
        # no clean build: every builder goes on, in a new session, from the round's best build, each with another
        # of its findings first, so the next round does not repeat three times what the best one already did
        sha = read(jf(run, f"b{best}", rnd, "done")).strip().split()[0]
        res = json.loads(read(os.path.join(run, "results", f"b{best}.r{rnd}.json"), "[]"))
        text = {c["id"]: c for c in items}
        found = [f"{r['id']} fails | {r.get('screen_error') or 'exit ' + str(r.get('exit'))}: {text.get(r['id'], {}).get('text', '')}"
                 for r in res if not r["pass"]]
        carried = [{"title": f["title"], "detail": f.get("detail", ""), "kind": f.get("kind", "finding")}
                   for f in open_findings(findings(run, best, rnd))]
        found += [f"{f['title']} | {f['detail']}" for f in carried]
        for k in range(1, n + 1):
            if k != best:
                aside += [f"- b{k}: {f['title']}" for f in open_findings(findings(run, k, rnd))]
        why = f"; every branch starts at b{best}'s commit {sha[:10]} (most checks passed, then fewest open findings, then the lowest number)"
    reset_branches(st, sha)
    for k in range(1, n + 1):
        if not best:
            text = f"No build of round {pr} was finished and checked. Your branch is where the round started."
        else:
            first = (k - 1) % len(found) + 1 if found else 0
            text = (f"No build of round {pr} was clean. Your branch now holds build b{best}, the round's best (`git log` shows its "
                    f"commits). What is open on it:\n\n" + "\n".join(f"{i}. {f}" for i, f in enumerate(found, 1)) +
                    (f"\n\nBegin with number {first}, then settle the others; the other builders begin with another one." if first else "") +
                    ("\n\n## Open on the builds set aside (do not bring these in)\n\n" + "\n".join(aside) if aside else "") +
                    f"\n\n## The check commands on b{best}\n\n" +
                    read(os.path.join(run, "checks", f"b{best}.r{rnd}.md")).split("\n## Checker\n")[0].split("\n## The checkers' tests\n")[0].strip())
        if out_of_round(run, k, rnd):
            text = f"Your own build was dropped from round {pr} (stalls, or the session's cost cap); finish and run `finish` sooner.\n\n" + text
        write(os.path.join(run, "findings", f"b{k}.r{rnd}.md"), text + "\n")
    st["rounds"] = (st.get("rounds") or [])[:rnd] + [{"phase": p, "seed": sha, "from": f"b{best}" if best else "", "at": time.time(), "carried": carried}]
    st["round"] = rnd + 1
    save(run, st)
    say(f"round {pr + 1} of phase {p}: every builder is a new session with the findings of round {pr} (findings/b<k>.r{rnd}.md){why}; next: launch all")


def cmd_phase(a):
    run = find_run(a.run)
    st = load(run)
    frozen(run, st)
    rnd = st["round"]
    p, total = phase_of(st, rnd), st.get("phases") or 1
    if st.get("kept_sha"):
        say(f"phase: already done, {st['kept']} is kept as branch {kept_branch(st)}; next: {'; '.join(survey(run, st)[1])}")
    keep = read(jf(run, "j", rnd, "done")).strip()
    if not keep or st.get("capped"):
        die(f"refused: phase {p} has no kept build yet; next: {'; '.join(survey(run, st)[1])}")
    sha = read(jf(run, keep, rnd, "done")).strip().split()[0]
    if p < total:
        # the next phase: every builder is a new session on the kept build; nobody is cut and the count stays
        reset_branches(st, sha)
        st["rounds"] = (st.get("rounds") or [])[:rnd] + [{"phase": p + 1, "seed": sha, "from": keep, "at": time.time(), "carried": []}]
        st["round"] = rnd + 1
        save(run, st)
        say(f"phase {p + 1} of {total}: every branch starts at {keep}'s commit {sha[:10]}, the build kept in phase {p}, each builder a new session; next: {'directions' if st.get('directions') else 'launch all'}")
    git(st["project"], "branch", "-f", kept_branch(st), sha)
    st.update(kept=keep, kept_sha=sha, finished=time.time())
    mark_passes(run, os.path.join(run, "results", f"{keep}.r{rnd}.json"))
    save(run, st)
    say(f"phase {p} of {total} was the last: {keep} is kept as branch {kept_branch(st)} at {sha[:10]}; nothing is merged; "
        f"next: {'gallery' if gallery_items(run) else 'report'}")


def best_build(run, st, rnd):
    """the round's best build: the most checks passed in its clean checkout, then the fewest open findings, then the
    lowest number; 0 when no build of the round was checked"""
    ranked = []
    for k in range(1, st["builders"] + 1):
        if out_of_round(run, k, rnd) or not os.path.exists(jf(run, f"b{k}", rnd, "done")):
            continue
        try:
            r = json.loads(read(os.path.join(run, "results", f"b{k}.r{rnd}.json"), ""))
        except ValueError:
            continue
        ranked.append((-passed(r), len(open_findings(findings(run, k, rnd))), k))
    return min(ranked)[2] if ranked else 0


def cmd_self_check(a):
    run = find_run(a.run)
    st = load(run)
    job = os.environ.get("AUTOPILOT_JOB") or "b?"
    top = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if os.path.realpath(top) == os.path.realpath(st["project"]):
        die("refused: self-check runs inside a builder's worktree, not in the project")
    rnd = int(os.environ.get("AUTOPILOT_ROUND") or st["round"])
    copy_protected(run, top)
    results = run_checks(run, upto(frozen(run, st), phase_of(st, rnd)), top, f"{job}.self")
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
    if sha in (st["base"], round_rec(st, rnd).get("seed")):
        die(f"{job}: not finished: this branch has no commit of yours yet")
    what, start = " ".join((a.what or "").split()), " ".join((a.start or "").split())
    if not what or not start:
        die(f"{job}: not finished: add --what \"<what you built, {WHAT_WORDS} words at most>\" and --start \"<the command that starts it>\"")
    if len(what.split()) > WHAT_WORDS:
        die(f"{job}: not finished: --what is {len(what.split())} words; {WHAT_WORDS} at most")
    write(jf(run, job, rnd, "what.json"), json.dumps({"what": what, "start": start}) + "\n")
    # the files this build changed since the round's start: the report says which only one builder's version had
    write(os.path.join(run, "results", f"{job}.r{rnd}.files.txt"),
          git(top, "diff", "--name-only", str(round_rec(st, rnd).get("seed") or st["base"]), sha, check=False) + "\n")
    write(jf(run, job, rnd, "done"), sha)
    say(f"{job}: finished at {sha[:10]}; a fresh checker takes it from here, so end your turn")


def cmd_assume(a):
    run = find_run(a.run)
    who = os.environ.get("AUTOPILOT_JOB") or "orchestrator"
    n = assumed(run, who, a.text, a.not_done)
    say(f"{'not done' if a.not_done else 'assumed'}: #{n} recorded in {'NOTDONE.md' if a.not_done else 'ASSUMED.md'}")


def cmd_cleanup(a):
    import shutil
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
    for job in ("g", "d"):
        kill_job(run, job, st["round"])
    for name in ("main", "try", "gal", "dir"):
        drop_checkout(st, name)
    shutil.rmtree(wt_root(st), ignore_errors=True)
    st["cleaned"] = True
    save(run, st)
    say(f"cleanup: {n} worktrees removed; branches auto/{st['run']}/b1..b{st['builders']} are kept" +
        (f", and {kept_branch(st)}" if st.get("kept_sha") else "") + "; next: evaluator")


def cmd_gallery(a):
    run = find_run(a.run)
    st = absorb(run, load(run))
    if not st.get("kept_sha"):
        die("refused: no build is kept yet; the gallery shows the kept build")
    if not gallery_items(run):
        say("gallery: this run has no gallery items; the report shows its screen captures; next: report")
    say("gallery: " + spawn(run, st, "g", a.restart).replace("g:", f"{len(gallery_items(run))} item(s) on the kept build {st['kept']}:"))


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
p.ans b{{color:#1f3a5f}}
.ok h1{{color:#0a6b2b}}.bad h1{{color:#b00020}}
.pic{{margin-top:6px;border-top:2px solid #1f3a5f;overflow:hidden}}
.pic img{{display:block;width:100%}}
.pic+p{{margin-top:10px}}
</style></head><body class="{cls}"><div class="bar">{name} - {k} of {n}</div><h1>{title}</h1>
{lines}
</body></html>
"""
PIC_TOP, MORE_H = 8, 98   # css px over a screen's picture (margin and rule), and of the sentence under it


# How tall PAGE draws a thing, in css px, never under what a browser gives it: the characters per row are fewer than
# fit, so a screen filled by these numbers is at most one phone screen. cmd_report checks the picture that comes back.
def rows(text, per):
    import textwrap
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
    import textwrap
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
        text = re.split(r"(?m)^#+\s", text[m.end():], maxsplit=1)[0]
        b = re.search(r"(?ms)^\s*[-*]\s+(.*?)(?=^\s*[-*]\s|\Z)", text)
        text = b.group(1) if b else text
    q = re.search(r'["“]([^"”]+)["”]', " ".join(text.split()))
    return q.group(1).strip() if q else ""


def titled(line):
    """the title a checker's line opens with (the words before ` | `, TITLE_WORDS at most), or ''"""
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


ORDINALS = ("first", "second", "third", "fourth", "fifth")


def cap(text):
    return text[:1].upper() + text[1:]


def sentence(text):
    """text as one line that ends like a sentence"""
    text = " ".join(str(text).split())
    return text if text[-1:] in ".!?" else text + "."


def plural(n, one, many=""):
    return f"{n} {one if n == 1 else many or one + 's'}"


def listing(words):
    words = list(words)
    return " and ".join([", ".join(words[:-1]), words[-1]] if len(words) > 1 else words)


def phase_rounds(st, p):
    """the rounds of phase p, as round numbers"""
    return [g for g, r in enumerate(st.get("rounds") or [], 1) if int(r.get("phase") or 1) == p]


def namer(run, st):
    """name(p, k): what the report calls builder k of phase p, "the <Name> builder" after its direction's `Name:`
    line; "the first builder" in a run without directions, or in a phase whose names are not all different"""
    names = {}

    def name(p, k):
        if p not in names:
            got = [direction(run, p, j).get("name", "") for j in range(1, st["builders"] + 1)]
            plain = all(got) and len({g.lower() for g in got}) == len(got) and not any(re.search(r"\b[bkc][0-9]+\b", g) for g in got)
            names[p] = got if plain else []
        if names[p] and 1 <= k <= len(names[p]):
            return f"the {names[p][k - 1]} builder"
        return f"the {ORDINALS[k - 1] if 1 <= k <= len(ORDINALS) else 'number %d' % k} builder"
    return name


def scrubber(run, st, items, name=None):
    """a function that takes builder, checker and criterion ids and the worktree paths out of a line for the user:
    a criterion id becomes its short title, a builder id the builder's name in phase p (the last phase when none is
    given), and anything else shaped like an id is spelled out"""
    short = {c["id"]: " ".join(str(c.get("short") or "").split()) for c in items}
    ids = sorted(short, key=len, reverse=True)
    name = name or namer(run, st)
    last = phase_of(st, st.get("round", 1)) if st.get("rounds") else 1

    def scrub(text, p=0):
        text = " ".join(str(text).split()).replace("…", "...")
        for path in (wt_root(st), os.path.dirname(wt_root(st))):
            text = re.sub(re.escape(path) + r"/?\S*", "the build folder", text)
        text = re.sub(r"\S*/wt/\S*", "the build folder", text)
        for cid in ids:
            text = re.sub(rf"(?<![\w/.-]){re.escape(cid)}(?![\w/-])", f'"{short[cid]}"' if short[cid] else "a criterion", text)
        def who(m, what):   # a name that opens a sentence starts with a capital
            said = f"{name(p or last, int(m.group(1)))}'s {what}"
            return cap(said) if re.search(r'(^|[.!?]["\']?\s)$', m.string[:m.start()]) else said
        text = re.sub(r"(?<![\w/.-])b([1-9])(?![\w/-])", lambda m: who(m, "version"), text)
        text = re.sub(r"(?<![\w/.-])k([1-9])(?![\w/-])", lambda m: who(m, "checker"), text)
        return re.sub(r"\b([bkc])([0-9]+)\b", lambda m: {"b": "builder ", "k": "checker ", "c": "check "}[m.group(1)] + m.group(2), text)
    return scrub


def money(d):
    return f"${d:,.2f}"


def count(n):
    return f"{n / 1e6:.2f} million" if n >= 1e6 else f"{int(n):,}"


def report_gallery(run, st, items, rnd, label):
    """the gallery items as records; for a run without gallery items, the first 4 screen captures of its checks
    (`label` names whose: the kept build's, or main's after the merge)"""
    import shutil
    try:
        recs = json.loads(read(os.path.join(run, "gallery", "gallery.json"), ""))
        if isinstance(recs, list) and recs:
            return recs
    except ValueError:
        pass
    if gallery_items(run):
        return [{"title": " ".join(str(g["title"]).split()), "input": " ".join(str(g["input"]).split()), "pictures": [],
                 "error": "the gallery was not captured"} for g in gallery_items(run)] if st.get("kept_sha") else []
    recs = []
    d = os.path.join(run, "gallery")
    for c in items:
        pics = pictures(os.path.join(run, "results", f"{label}.r{rnd}.{c['id']}"))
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


def lead_of(run, st, g):
    """the build that speaks for round g: the kept one, else the round's best (0: none was checked)"""
    keep = read(jf(run, "j", g, "done")).strip()
    return int(keep[1:]) if keep else best_build(run, st, g)


def run_lines(run, st, name):
    """the run screen's sentences on what each part of the system did: the phases, the findings, the judge, the
    merge, and the parts this run did not exercise"""
    rs = st.get("rounds") or []
    out, found, fixed, left = [], 0, 0, 0
    for p in sorted({int(r.get("phase") or 1) for r in rs}):
        idx = phase_rounds(st, p)
        best, aside = lead_of(run, st, idx[-1]), []
        for k in range(1, st["builders"] + 1):
            if k == best:
                continue
            try:
                r = json.loads(read(os.path.join(run, "results", f"b{k}.r{idx[-1]}.json"), ""))
                aside.append(f"{name(p, k)}'s ({passed(r)} of {len(r)} checks)")
            except ValueError:
                aside.append(f"{name(p, k)}'s ({out_of_round(run, k, idx[-1]) or 'not checked'})")
        out.append(f"Phase {p} took {plural(len(idx), 'round')}"
                   + (f", and {name(p, best)}'s version came out best." if best else ", and no version was checked."))
        if aside:
            out.append(f"In phase {p} the other versions were set aside: {listing(aside)}.")
        out += [f"Round {i} of phase {p} went on from {name(p, int(rs[g - 1]['from'][1:]))}'s version."
                for i, g in enumerate(idx, 1) if i > 1 and rs[g - 1].get("from")]
    for g in range(1, len(rs) + 1):   # along the builds each round went on from
        k = lead_of(run, st, g)
        f = findings(run, k, g) if k else {"carried": [], "new": []}
        found += len(f["new"])
        fixed += sum(1 for c in f["carried"] if c.get("state") == "fixed")
        left += sum(1 for c in f["carried"] if c.get("state") == "left")
    judged = len(glob.glob(os.path.join(run, "jobs", "j.r*.pid")))
    still = max(0, found - fixed - left)
    out.append(f"On the versions kept, the checkers found {plural(found, 'problem')}: {fixed} fixed, {left} left with the builder's reason, {still} still open.")
    out.append(f"The judge compared versions {plural(judged, 'time')}." if judged else "No judge ran, because no round had two versions to compare.")
    mdone = read(jf(run, "m", st.get("round", 1), "done")).strip()
    target = st.get("target", "main")
    if st.get("merged"):
        out.append(f"The kept version is merged, and {target} is at {st['merged'][:10]}.")
    elif st.get("kept_sha"):
        out.append("The merge was undone because a check failed after it." if mdone.startswith("undone") else "The merge waits for your yes.")
    else:
        out.append("Nothing was merged.")
    fired = {"directions": bool(glob.glob(os.path.join(run, "jobs", "d.r*.pid"))),
             "phase seed": any(int(r.get("phase") or 1) > 1 for r in rs),
             "findings send-back": any(r.get("carried") for r in rs),
             "checker tests": bool(glob.glob(os.path.join(run, "results", "b*.r*.tests.json"))),
             "reseed": any(r.get("from") and int(r.get("phase") or 1) == int(rs[g - 1].get("phase") or 1) for g, r in enumerate(rs[1:], 1)),
             "judge": judged > 0,
             "merge wait": bool(st.get("kept_sha")) and (not st.get("merged") or bool(st.get("waited"))),
             "caps": any(read(f).strip() for f in glob.glob(os.path.join(run, "jobs", "*.cap"))) or bool(st.get("capped"))}
    idle = [x for x in PARTS if not fired[x]]
    out.append(f"This run did not exercise these parts of the system: {', '.join(idle)}." if idle else "This run exercised every part of the system.")
    return out


def built_files(run, st, k, rnd):
    """the files build k of round rnd changed since the round's start (recorded by `finish`; else asked of git)"""
    path = os.path.join(run, "results", f"b{k}.r{rnd}.files.txt")
    if os.path.exists(path):
        return [l for l in read(path).splitlines() if l.strip()]
    done = read(jf(run, f"b{k}", rnd, "done")).split()
    seed = str(round_rec(st, rnd).get("seed") or st.get("base") or "")
    return [l for l in git(st["project"], "diff", "--name-only", seed, done[0], check=False).splitlines() if l.strip()] if done and seed else []


CODE_EXT = set("py js mjs cjs ts tsx jsx sh bash rb go rs java kt c h cc cpp hpp cs php pl lua swift html htm css scss vue svelte sql".split())


def compiled(path):
    """a file a run of the code writes by itself (bytecode, a cache), left out of what a version is said to have"""
    return "__pycache__/" in path or path.endswith((".pyc", ".pyo", ".class", ".o"))


def code_lines(run, st, k, rnd, files):
    """[(path, lines)] of build k's code files among files, read at the build's commit in round rnd"""
    done = read(jf(run, f"b{k}", rnd, "done")).split()
    if not done:
        return []
    held = set(git(st["project"], "ls-tree", "-r", "--name-only", done[0], check=False).splitlines())
    out = []
    for f in files:
        if f in held and "." in os.path.basename(f) and f.rsplit(".", 1)[-1].lower() in CODE_EXT:
            out.append((f, len(git(st["project"], "show", f"{done[0]}:{f}", check=False).splitlines())))
    return out


def by_folder(files):
    """files with three or more in one folder shown as that folder and its count, in first-seen order"""
    count = {}
    for f in files:
        d = os.path.dirname(f)
        count[d] = count.get(d, 0) + 1
    out, seen = [], set()
    for f in files:
        d = os.path.dirname(f)
        if d and count[d] >= 3:
            if d not in seen:
                seen.add(d)
                out.append(f"{d}/ ({count[d]} files)")
        else:
            out.append(f)
    return out


def code_shape(name, p, k, code):
    """the sentence that tells build k apart by its count of code files or of lines when no file and no finding is
    only its own; "" when its counts are matched by another build's"""
    files = {j: len(c) for j, c in code.items()}
    lines = {j: sum(n for _, n in c) for j, c in code.items()}
    def alone(d, pick):
        return d[k] == pick(d.values()) and list(d.values()).count(d[k]) == 1
    others = [f"{name(p, j)}'s{' had' if i == 0 else ''} {plural(files[j], 'code file')} with {plural(lines[j], 'line')}"
              for i, j in enumerate(j for j in code if j != k)]
    rest = f"; {listing(others)}" if others else ""
    who = f"Only {name(p, k)}'s first version"
    if alone(files, min) and files[k] == 1:
        path, n = code[k][0]
        return f"{who} kept all its code in one file, {path} with {plural(n, 'line')}{rest}."
    if alone(files, min) and files[k] == 0:
        return f"{who} changed no code file{rest}."
    if alone(files, min):
        return f"{who} had as few as {plural(files[k], 'code file')}, with {plural(lines[k], 'line')}{rest}."
    if alone(files, max):
        return f"{who} had as many as {plural(files[k], 'code file')}, with {plural(lines[k], 'line')}{rest}."
    if alone(lines, min):
        return f"{who} had as few as {plural(lines[k], 'line')} of code{rest}."
    if alone(lines, max):
        return f"{who} had as many as {plural(lines[k], 'line')} of code{rest}."
    return ""


def judge_reason(run, st, p, rnd):
    """(whether a judge compared, the judge's reason lines as one text) for the version kept in round rnd of phase p"""
    text = read(os.path.join(run, "judge", f"r{rnd}", "JUDGE.md"))
    if not text and phase_of(st, st.get("round", 1)) == p:   # a run from before each phase's copy was kept
        text = read(os.path.join(run, "JUDGE.md"))
    reasons = [" ".join(r.split()) for r in re.findall(r"(?m)^reason:\s*(\S.*)$", text)]
    return "## The judge's comparison" in text, " ".join(sentence(r) for r in reasons)


def direction_screen(run, st, p, name, scrub):
    """one phase's "Directions tried": (the Answer, the sentences, the sources). Each builder's direction, the
    version kept with the judge's reason in its words, and per builder what only it had: the problems only its
    checker raised and the files only its first-round version changed."""
    idx = phase_rounds(st, p)
    first, last, n = idx[0], idx[-1], st["builders"]
    keep = read(jf(run, "j", last, "done")).strip()
    src = [f"directions/p{p}/b1.md to b{n}.md"]
    if keep:
        answer = f"{cap(name(p, int(keep[1:])))}'s version was kept in phase {p}."
    elif stopped_phase(run, st) == p:
        answer = f"No version was kept in phase {p}, because the directions written for its builders were twice not different."
    elif st.get("capped") == p:
        answer = f"No version was kept in phase {p}, because the run stopped at its round limit."
    else:
        answer = f"No version is kept in phase {p} yet."
    lines = []
    for k in range(1, n + 1):
        d = direction(run, p, k)
        lines.append(f"{cap(name(p, k))} had this direction: {sentence(scrub(d['direction'], p))}" if d else f"{cap(name(p, k))} had no direction.")
    if keep:
        compared, why = judge_reason(run, st, p, last)
        src.append(f"judge/r{last}/JUDGE.md")
        if len(idx) > 1:
            lines.append(f"The version was kept in round {len(idx)} of the phase.")
        if compared and why:
            lines.append(f'The judge kept {name(p, int(keep[1:]))}\'s version and said: "{scrub(why, p)}"')
        elif compared:
            lines.append(f"The judge kept {name(p, int(keep[1:]))}'s version and wrote no reason.")
        else:
            lines.append("It was the only version with no failed check and no open problem, so no judge compared it.")
    raised = {k: [x for x in findings(run, k, first)["new"]] for k in range(1, n + 1)}
    files = {k: [f for f in built_files(run, st, k, first) if not compiled(f)] for k in range(1, n + 1)}
    code = {k: code_lines(run, st, k, first, files[k]) for k in range(1, n + 1)}
    src += [f"findings/b<k>.r{first}.json", f"results/b<k>.r{first}.files.txt"]
    for k in range(1, n + 1):
        others = [x.get("title") or "" for j in raised if j != k for x in raised[j] if not x.get("untitled")]
        own = [x["title"] for x in raised[k] if not x.get("untitled") and not any(same(x["title"], o) for o in others)]
        blank = sum(1 for x in raised[k] if x.get("untitled"))
        only = [f for f in files[k] if not any(f in files[j] for j in files if j != k)]
        if own or blank:
            what = [f'"{scrub(t, p)}"' for t in own] + ([plural(blank, "problem") + " without a title"] if blank else [])
            lines.append(f"Only {name(p, k)}'s checker raised {listing(what)}.")
        if only:
            grouped = by_folder(only)
            shown = [scrub(f, p) for f in grouped[:4]] + ([f"{len(grouped) - 4} more"] if len(grouped) > 4 else [])
            lines.append(f"Only {name(p, k)}'s first version changed {listing(shown)}.")
        shape = "" if own or blank or only else code_shape(name, p, k, code)
        if shape:
            lines.append(scrub(shape, p))
        elif not own and not blank and not only:
            lines.append(f"{cap(name(p, k))}'s version had nothing only it had.")
    src.append("names: " + ", ".join(f"{name(p, k)} is b{k}" for k in range(1, n + 1)))
    return answer, lines, src


def ans_h(answer):
    """css px of a screen's Answer line (bold label, so fewer characters a row than a plain line)"""
    return 13 + 25 * rows("Answer: " + answer, 29)


def screens(run, st, against=""):
    """the report as screens, each a dict: title, answer (the one sentence a screen opens with, made from the run's
    data), lines (full sentences), after (sentences under the picture), cls, pic, show (css px of the picture) and
    src (the files behind it and the builders' ids, for the comment under the screen's text; no id is shown). The
    screens: the app; one per gallery item (the real output as far as whole lines fit); "Directions tried" per
    phase; the checks by their short titles; the open notes by title; the run's numbers and what each part of the
    system did. SCREENS_MAX screens, each at most one phone screen."""
    items, _ = criteria(run)
    for c in items:   # the report names a check by its short title and has no other name for it
        if not " ".join(str(c.get("short") or "").split()):
            die(f"report: {c['id']} has no short in criteria.json (the title the report prints for a check, {SHORT_MAX} characters at most)")
    asked = idea(run)
    if not asked:
        die("report: DIRECTIVE.md quotes none of the user's words (the first bullet under `## The user's words`, in double quotes)")
    rnd = st.get("round", 1)
    rs = st.get("rounds") or []
    target = st.get("target", "main")
    merged, has_kept = st.get("merged"), bool(st.get("kept_sha") or st.get("merged"))
    kept = st.get("kept") or read(jf(run, "j", rnd, "done")).strip()
    name = namer(run, st)
    scrub = scrubber(run, st, items, name)
    top = bar_h(os.path.basename(st["project"]))
    last_p = phase_of(st, rnd) if rs else 1
    kn = int(kept[1:]) if kept else best_build(run, st, rnd)   # nothing kept: the build that came closest speaks for the run
    res_file = f"main.r{rnd}.json" if merged else f"b{kn}.r{rnd}.json"
    res = {r["id"]: r for r in json.loads(read(os.path.join(run, "results", res_file), "[]"))}
    ok = lambda c: bool(res.get(c["id"], {}).get("pass"))  # noqa: E731
    n_pass = sum(1 for c in items if ok(c))
    gal = report_gallery(run, st, items, rnd, "main" if merged else f"b{kn}")
    no_pic = sum(1 for g in gal if not g["pictures"])
    stopped, capped = stopped_phase(run, st), st.get("capped")
    which = "kept version" if has_kept else "version that came closest"
    names = ("names: " + ", ".join(f"{name(last_p, k)} is b{k}" for k in range(1, st.get("builders", 0) + 1))) if rs else ""
    out = []

    def add(title, answer, lines, cls="", src=(), tail=(), room=0, more=None):
        """the lines as screens of one title, each opening with the same Answer"""
        t = top + ans_h(answer)
        got = fit(title, list(lines), room, more, t, tail) if room else pages(title, list(lines) + list(tail), t)
        return [{"title": tt, "answer": answer, "lines": ll, "after": [], "cls": cls, "pic": "", "show": 0, "src": list(src)} for tt, ll in got]

    # what is open on that build, and what its checker left with the builder's reason: the titles
    titles, lefts, untitled, not_done = [], [], 0, 0
    f = findings(run, kn, rnd) if kn else {"carried": [], "new": []}
    for x in open_findings(f):
        if x.get("untitled"):
            untitled += 1
        else:
            titles.append(f'"{scrub(x["title"])}" is an open {"note" if x.get("kind") == "note" else "finding"} of the checker.')
    lefts = [f'The builder left "{scrub(c["title"])}" as it is and gave its reason.' for c in f["carried"] if c.get("state") == "left"]
    for line in read(os.path.join(run, "NOTDONE.md")).splitlines():
        m = re.match(r"- \[[^\]]*\] (\S+): (.*)$", line)
        not_done += bool(m and m.group(1) in ("orchestrator", f"b{kn}"))
    counts = ([f"Without a title: {plural(untitled, 'open problem')}."] if untitled else []) \
        + ([f"NOTDONE.md has {plural(not_done, 'line')} on what was not done."] if not_done else [])
    n_open = len(titles) + untitled

    # 1: what was asked for, the start command and where the app stands
    start = " ".join(str((build_says(run, kn, rnd) if kn else {}).get("start") or "").split())
    first = [f'You asked for this: "{asked}".']
    checks_say = f"all {len(items)} checks pass" if n_pass == len(items) else f"{n_pass} of {len(items)} checks pass"
    if has_kept:
        if not start:
            die(f"report: the kept build recorded no start command ({os.path.relpath(jf(run, f'b{kn}', rnd, 'what.json'), run)}: "
                '{"what": ..., "start": ...})')
        mdone = read(jf(run, "m", rnd, "done")).strip()
        if merged:
            answer = f"The app is built and on {target}, and {checks_say}."
        elif mdone.startswith("undone"):
            answer = f"The app is built but not on {target}: the merge was undone because a check failed after it."
        else:
            answer = f"The app is built and waits for your yes to go on {target}; {checks_say}."
        first += [f'The command that starts it is "{start}".']
    else:
        if stopped:
            answer = f"No version was kept: the run stopped in phase {stopped} because its builders' directions were twice not different."
        elif capped:
            answer = f"No version was kept: the run stopped at its round limit in phase {capped}."
        else:
            answer = f"No version passed every check with nothing open, so nothing is on {target}."
        first += ([f'The command that starts the version that came closest is "{start}".'] if start else [])
        if kn:
            first.append(f"On the version that came closest, {checks_say}.")
    if no_pic:
        first.append(f"No picture could be taken of {plural(no_pic, 'output')}.")
    clean = has_kept and n_pass == len(items) and not no_pic and not titles and not counts
    out += add("The app", answer, first, "ok" if clean else "bad", ["DIRECTIVE.md", f"results/{res_file}", "state.json"])

    # one screen per gallery item: its title, the sentence naming its input, then the real output down to the last
    # whole line that fits
    for n, g in enumerate(gal, 1):
        title = scrub(g["title"])
        given = " ".join(str(g.get("input") or "").split())
        quoted = f'Given "{given}", ' if given and given != "not recorded" else ""
        scr = {"title": title, "lines": [], "after": [], "cls": "", "pic": "", "show": 0, "src": [f"gallery item {n}, gallery/index.html"]}
        if not g["pictures"]:
            scr["answer"] = f"{quoted}the app's output could not be captured." if quoted else "The app's output could not be captured, and no input was recorded for it."
            out.append(scr)
            continue
        scr["answer"] = f"{quoted}the app produced this." if quoted else "The app produced this; no input was recorded for it."
        room = SCREEN_H - top - title_h(title) - ans_h(scr["answer"]) - PIC_TOP
        show, more = output_fit(g["pictures"], room)
        scr.update(pic=g["pictures"][0], show=show, after=[f"The output goes on below this screen; gallery item {n} has all of it."] if more else [])
        out.append(scr)

    # the directions each phase tried, for a run whose builders had them
    if st.get("directions") and rs:
        phases = sorted({int(r.get("phase") or 1) for r in rs})
        for p in phases:
            answer, lines, src = direction_screen(run, st, p, name, scrub)
            out += add("Directions tried" + (f", phase {p}" if len(phases) > 1 or (st.get("phases") or 1) > 1 else ""), answer, lines, "", src)

    # the run: cost and time beside the run it is compared with (that run's folder goes through the same figures();
    # without one, the project's baseline.json), then what each part of the system did
    fig = figures(run, st)
    base = {}
    if against and os.path.isfile(os.path.join(against, "state.json")):
        base = figures(against, load(against))
    else:
        try:
            base = json.loads(read(os.path.join(os.path.dirname(run), "baseline.json"), "{}"))
        except ValueError:
            base = {}
    was = lambda key, fmt: f" (the earlier run: {fmt(base[key])})" if isinstance(base.get(key), (int, float)) else ""  # noqa: E731
    n_ph = len({int(r.get("phase") or 1) for r in rs})
    if stopped:
        answer = f"The run stopped in phase {stopped} because the directions written for its builders were twice not different, and it kept no version."
    elif capped:
        answer = f"The run stopped at its round limit in phase {capped} and kept no version."
    else:
        answer = f"The run took {span(fig['wall_s'])} and cost {money(fig['dollars'])} over {plural(n_ph, 'phase')} and {plural(len(rs), 'round')}."
    # the Answer holds the cost and the whole time; they stand again below only beside an earlier run's
    said = not stopped and not capped
    the_run = ([f"It cost {money(fig['dollars'])}{was('dollars', money)}."] if was("dollars", money) or not said else []) \
        + [f"It used {count(fig['tokens'])} tokens{was('tokens', count)}.",
           f"Asking you took {span(fig['asking_s'])}{was('asking_s', span)}.",
           f"Waiting for the first builder took {span(fig['waiting_s'])}{was('waiting_s', span)}.",
           f"The work took {span(fig['working_s'])}{was('working_s', span)}."] \
        + ([f"The whole run took {span(fig['wall_s'])}{was('wall_s', span)}."] if was("wall_s", span) or not said else [])
    if st.get("created") and st.get("finished"):
        the_run.append(f"It began at {et(st['created'])} and ended at {et(st['finished'])}.")
    the_run.append(f"The run started {plural(fig['started'], 'builder session')} and kept {plural(fig['kept'], 'version')}.")
    the_run += run_lines(run, st, name) if rs else []
    the_run.append("The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls.")
    last = add("The run", answer, the_run, "", ["logs/", "state.json"] + ([names] if names else []))

    bad = [c for c in items if not ok(c)]
    if not kn:   # no version was checked: there is no check to list
        answer = "No check ran, because no version was built and checked."
    elif bad:
        shorts = [scrub(c["short"]) for c in bad]
        answer = f"{len(bad)} of {len(items)} checks failed: {', '.join(shorts[:3])}" + (f" and {len(bad) - 3} more." if len(bad) > 3 else ".")
    else:
        answer = f"All {len(items)} checks passed."
    checked = [] if not kn else [f'"{scrub(c["short"])}" failed.' for c in bad] + [f'"{scrub(c["short"])}" passed.' for c in items if ok(c)]
    left = SCREENS_MAX - len(out) - len(last)   # screens for the checks and the open notes
    checks = add("What was checked", answer, checked, "bad" if bad else "", [f"results/{res_file}", "criteria.json"],
                 room=max(1, left - 1), more=lambda n: f"The other {plural(n, 'check is', 'checks are')} in criteria.json.")
    if n_open:
        answer = f"{plural(n_open, 'problem is', 'problems are')} still open on the {which}."
    else:
        answer = "No problems are open."
    notes = add("Open notes", answer, titles + lefts, "bad" if titles or counts else "", [f"findings/b{kn}.r{rnd}.json", "NOTDONE.md"] + ([names] if names else []),
                tail=counts, room=max(1, left - len(checks)), more=lambda n: f"The findings file has {n} more.")
    return out + checks + notes + last, fig


def hide(text):
    """text that cannot end the comment it is written into"""
    return text.replace("-->", "->")


def cmd_report(a):
    import html, shutil
    run = find_run(a.run)
    st = absorb(run, load(run))
    tool = phone_shot()
    if not tool:
        die("report: phone-shot.sh is not installed, no screens made")
    if a.against:
        if not os.path.isfile(os.path.join(a.against, "state.json")):
            die(f"report: {a.against} is not a run folder (no state.json)")
        st["against"] = os.path.abspath(a.against)
    scr, fig = screens(run, st, st.get("against") or "")
    over = st.get("kept_sha") or st.get("capped") or st.get("merged") or st.get("stopped")
    if over and not st.get("reported_at"):
        legacy = os.path.join(run, "REPORT.md")   # a run reported before this field: its first report's time
        st["reported_at"] = os.path.getmtime(legacy) if os.path.exists(legacy) and st.get("reported") else time.time()
    d = os.path.join(run, "report")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    name = os.path.basename(st["project"])
    pngs, text, wrong = [], [], []
    for i, sc in enumerate(scr, 1):
        title, lines, pic, show = sc["title"], sc["lines"], sc["pic"], sc["show"]
        page = os.path.join(d, f"{i:02d}.html")
        body = f'<p class="ans"><b>Answer:</b> {html.escape(sc["answer"])}</p>' + "".join(f"\n<p>{html.escape(l)}</p>" for l in lines)
        if pic:   # the sentence saying the output goes on stands under the output
            body += f'\n<div class="pic" style="height:{show:g}px"><img src="../gallery/{html.escape(os.path.basename(pic))}" alt="output"></div>'
        body += "".join(f"\n<p>{html.escape(l)}</p>" for l in sc["after"])
        write(page, PAGE.format(name=html.escape(name), k=i, n=len(scr), cls=sc["cls"], title=html.escape(title), lines=body))
        base = os.path.join(d, f"{i:02d}")
        r = subprocess.run([tool, base, "html", page], capture_output=True, text=True)
        got = pictures(base)
        if r.returncode != 0 or not got:
            die(f"report: no picture of screen {i}: {' '.join((r.stdout + r.stderr).split())[-300:] or 'nothing printed'}")
        if os.path.exists(base + ".cuts.json"):
            os.remove(base + ".cuts.json")
        pngs.append(got[0])
        w, _, h = png_size(got[0]).partition("x")
        if len(got) != 1 or w != "780" or not h.isdigit() or int(h) > 2 * SCREEN_H:
            wrong.append(f"{os.path.basename(got[0])} {png_size(got[0])}" + (f" in {len(got)} parts" if len(got) != 1 else ""))
        # shown, a screen is its picture alone, starting a phone part of its own; its title, Answer and sentences are
        # text in a comment, and the files behind them and the builders' ids in a second comment
        text.append(f"<!-- part -->\n<!-- {i} of {len(scr)}: {hide(title)}\n**Answer:** {hide(sc['answer'])}\n"
                    + "".join(f"- {hide(l)}\n" for l in lines + sc["after"])
                    + f"-->\n<!-- src: {hide('; '.join(sc['src']))} -->\n![screen {i}](report/{i:02d}.png)\n")
    write(os.path.join(d, "screens.txt"), "\n".join(pngs) + "\n")
    write(os.path.join(run, "REPORT.md"), f"<!-- {hide(name)}: each screen is a picture; its title, Answer and sentences are the comment over it, "
          f"then a comment with the files behind it and the builders' ids (docs/report-style.md) -->\n\n"
          + "\n".join(text))
    st["figures"] = fig
    if over:
        st["reported"] = True
        if not st.get("merged") and st.get("kept_sha"):
            st["waited"] = True   # the report went out with the merge still waiting for the user's yes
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
    add("init", cmd_init, (["--from"], {"dest": "from_run", "default": ""}))
    add("validate", cmd_validate)
    add("try", cmd_try)
    add("start", cmd_start, (["--builders"], {"type": int, "default": 3}), (["--stall-min"], {"type": float, "default": 0}),
        (["--session-usd"], {"type": float, "default": SESSION_USD}), (["--rounds"], {"type": int, "default": ROUNDS_CAP}))
    add("worktrees", cmd_worktrees)
    add("launch", cmd_launch, which, restart)
    add("directions", cmd_directions, restart)
    add("check", cmd_check, which, restart)
    add("drop", cmd_drop, which)
    add("status", cmd_status)
    add("wait", cmd_wait, (["--minutes"], {"type": float, "default": 8}))
    add("judge", cmd_judge, restart)
    add("merge", cmd_merge, restart)
    add("round", cmd_round)
    add("phase", cmd_phase)
    add("report", cmd_report, (["--against"], {"default": ""}))
    add("cleanup", cmd_cleanup)
    add("self-check", cmd_self_check)
    add("finish", cmd_finish, (["--what"], {"default": ""}), (["--start"], {"default": ""}))
    add("gallery", cmd_gallery, restart)
    add("evaluator", cmd_evaluator)
    add("assume", cmd_assume, (["text"], {}), (["--not-done"], {"action": "store_true"}))
    j = sub.add_parser("_job")
    for n in ("rundir", "job", "round", "attempt"):
        j.add_argument(n)
    j.set_defaults(fn=cmd_job)
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-") and sys.argv[1] not in sub.choices:
        die(f"unknown subcommand: {sys.argv[1]}")
    a = ap.parse_args()
    if not a.cmd:
        say(read(SH).split("\n", 1)[1].split("\nhere=")[0].replace("\n", " "), 2)
    try:
        a.fn(a)
    except RuntimeError as e:
        die(f"{a.cmd}: failed: {e}")


if __name__ == "__main__":
    main()
