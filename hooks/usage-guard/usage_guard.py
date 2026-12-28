#!/usr/bin/env python3
"""usage-guard: refuses the worker agent's expensive launches, one call at a time. Standard library only, no
network, no model.

Hook mode (stdin = Claude Code hook JSON), registered in settings.json:
  PreToolUse Bash|Monitor   refuses > 2 parallel headless `claude` runs, a headless launch without --max-budget-usd /
                            --max-turns, the 31st launch of the day in a project, a launch past the plan, a direct
                            opus/fable `claude -p`, and a command that writes guard state or a guarded file
  PreToolUse Agent          refuses a 4th running subagent, a task already dispatched today, the 31st launch of the
                            day; rewrites subagent_type to `helper` and drops an expensive `model`
                            (report-writer and plan-checker are the exceptions: kept, on opus)
  PreToolUse Edit|Write|NotebookEdit   refuses edits of guard state, the hook, settings.json and worker.md
  PostToolUse Bash|Monitor  raises the count when a command started more headless sessions than were counted
  SessionStart              tells a worker how many of today's launches are already used
  SubagentStart / SubagentStop         keep <project>/live/<agent_id>
The account's real usage outranks the count of 30: with a reading under 10 minutes old (the status line's
~/.cache/claude-guard/usage-reading, else the assistant's ~/.cache/assistant-agent/usage.json; the guard itself makes
no network call) the 30-a-day rule is off, a launch at 80% of the 5-hour window or 90% of the week carries a warning,
and at 95% of either a new Agent or headless launch is refused with the percentage, the window and its reset time.
An allowed launch answers with the count (`usage-guard: 12/30 used today, 18 left`) as additionalContext. A refusal
stops that one call and nothing else: exit 2, the reason on stderr, and a last line that is what passes (a smaller
command that fits) or the `guard allow ...` line the user can type in their own terminal. Nothing asks a Yes/No. A
command that would take over half of what is left is turned back once. When the guard cannot tell whether a command
launches or edits (a script it cannot read, a path it cannot resolve, a text it cannot parse), the command runs.
A call of run-agent.sh (start, book, hand off, list, cancel, dry run) is the chain to the next agent: it counts as no
launch and no rule refuses it, wherever it stands in a command (shellscan.is_run_agent); a `claude` launch beside it
in the same command is counted and refused as ever.
It acts only in a session started as `claude --agent worker` (hook input agent_type == "worker") and in that
session's subagents; every other session exits 0 with no output.

CLI mode: `usage_guard.py cli ...` (installed as `guard`): allow / revoke / status / log / usage.
Test-only arguments (the settings.json command passes none): --now <epoch>, --live <n>, --env K=V, --state <dir>, --guarded <dir>
(counts and log are kept in <dir>; the guarded paths stay the real home's, for replay_bash.py).
State: ~/.cache/claude-guard/{log, sessions/, <project>/{<date>.count, <date>.dispatched, allow, live/, runs/,
confirm/, <date>.usage.json}}.
"""
import json
import os
import re
import sys
import time

HOME = os.path.expanduser("~")
G = os.path.join(HOME, ".cache", "claude-guard")
STATE = G                 # the state folder a worker may not write; G moves with --state, this does not
HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
GUARDED = HERE            # the installed guard's folder; the replay names it with --guarded when it runs from another clone
MAX_HEADLESS, MAX_SUBAGENTS, DAILY = 2, 3, 30
SUGGEST = "--max-budget-usd 0.50 --max-turns 15"
CHEAP_MODELS = ("sonnet", "haiku")
# subagent types a worker may start as they are, with the model each runs on
KEEP = {"report-writer": "opus", "plan-checker": "opus"}
READING_MAX = 600         # seconds a usage reading stays fresh
WARN_AT = (("5-hour", 80), ("weekly", 90))   # percent of each window at which an allowed launch carries a warning
STOP_AT = 95              # percent of either window at which a new launch is refused
STALE_LIVE, STALE_PENDING = 2 * 3600, 90
MARKS = (29, 24)          # counts at which the worker is told how much is left (80% and 95% of the day)
BIG, CONFIRM = 3, 600     # a command of BIG+ launches taking over half the slots left runs only when sent twice in CONFIRM s
NO_CLAUDE = "use checks that start no claude"
GUARD_SUBS = ("allow", "revoke", "recount", "plan")   # the user's commands: a worker never runs them
RULES = ("edits", "cap", "plan", "model", "usage")    # what `guard allow <rule> <minutes> "<reason>"` lifts
R6 = "blocked by usage-guard: guard state is edited by the user only"
R7 = "blocked by usage-guard: a worker does not answer its own prompt (tmux send-keys / paste-buffer to its own pane)"
ONE = "Only this call is refused: go on with the rest."
BY_USER = "The user can allow it from their own terminal:"
ALLOW_2H = "guard allow 2h"
GUARD_FILES = ("usage_guard.py", "shellscan.py", "guard_cli.py")   # a folder holding these is a copy of the guard
HINT = re.compile(r"guard|\.claude|tmux|settings|worker\.md")   # a script text worth a second look for writes
EXEMPT = re.compile(r"\s*(?:(?:python3?\s+)?\S*judge-loop\.py\s+(?:page|status)\b[^;&|]*|(?:bash\s+)?\S*run-agent\.sh\s+--(?:list|parse|next)\b[^;&|]*|(?:ba|z|da|k)?sh\s+-n\s+[^;&|]+)")
NOW = None
LIVE = None


def now():
    return NOW if NOW is not None else time.time()


def et(ts=None):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.fromtimestamp(now() if ts is None else ts, ZoneInfo("America/New_York"))


def today():
    return et().strftime("%Y-%m-%d")


def clock(ts=None):
    return et(ts).strftime("%-I:%M %p")


def project_root(cwd):
    """the git root above cwd (so `cd tests` does not open a second pool), else cwd"""
    d = os.path.abspath(cwd or os.getcwd())
    p = d
    while p not in ("/", HOME) and os.path.dirname(p) != p:
        if os.path.exists(os.path.join(p, ".git")):
            return p
        p = os.path.dirname(p)
    return d


def slug_of(cwd):
    return os.path.basename(project_root(cwd)) or "root"


def pdir(slug):
    d = os.path.join(G, slug)
    os.makedirs(os.path.join(d, "live"), exist_ok=True)
    return d


class Lock:
    def __init__(self, slug):
        self.path = os.path.join(pdir(slug), ".lock")

    def __enter__(self):
        import fcntl
        self.f = open(self.path, "w")
        fcntl.flock(self.f, fcntl.LOCK_EX)

    def __exit__(self, *a):
        self.f.close()


def read_count(slug, day=None):
    try:
        return int(open(os.path.join(pdir(slug), f"{day or today()}.count")).read().strip() or 0)
    except (OSError, ValueError):
        return 0


def add_count(slug, n):
    c = read_count(slug) + n
    with open(os.path.join(pdir(slug), f"{today()}.count"), "w") as f:
        f.write(f"{c}\n")
    return c


def allow_until(slug):
    """epoch the unlock runs to, or None"""
    try:
        exp = float(open(os.path.join(pdir(slug), "allow")).read().split()[0])
    except (OSError, ValueError, IndexError):
        return None
    return exp if exp > now() else None


def rule_until(slug, rule):
    """epoch a per-rule unlock (`guard allow <rule> <minutes> "<reason>"`) runs to, or None"""
    try:
        exp = float(open(os.path.join(pdir(slug), "allow-" + rule)).read().split()[0])
    except (OSError, ValueError, IndexError):
        return None
    return exp if exp > now() else None


def refuse(slug, what, rule, why, count=None, part=None, run=None):
    """a rule the user can lift for a while (`guard allow <rule> <minutes> "<reason>"`): returns when it is lifted, else
    refuses this one call at once. Nothing waits for an answer: the last line is `run`, the smaller command that
    passes, or the line the user types."""
    if rule_until(slug, rule):
        return
    if run:
        block(slug, what, f"blocked by usage-guard: {why}. {ONE} This passes:", count, part, run)
    block(slug, what, f"blocked by usage-guard: {why}. {ONE} {BY_USER}", count, part, f'guard allow {rule} 30 "<why>"')


def _pct(x):
    x = float(x)
    if not 0 <= x <= 1000:
        raise ValueError(x)
    return x


def _epoch(x):
    """a reset time as epoch seconds: a number, an ISO time, or None"""
    if x in (None, "", "-"):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        pass
    from datetime import datetime
    try:
        return datetime.fromisoformat(str(x).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def usage_reading():
    """the account's real usage, when a reading under READING_MAX seconds old is on disk: {"5-hour": (percent, reset
    epoch or None), "weekly": (...), "age": seconds, "from": "status line" | "assistant"}; else None. First the file
    statusline.sh saves on every update (`<5h %> <week %> <5h reset> <week reset> <saved>`, `-` for a missing one),
    then the assistant's cache of the usage endpoint. Nothing is fetched here."""
    t = now()
    try:
        with open(os.path.join(G, "usage-reading"), encoding="utf-8") as f:
            five, week, r5, r7, saved = f.read().split()[:5]
        age = t - float(saved)
        if -60 <= age < READING_MAX:
            return {"5-hour": (_pct(five), _epoch(r5)), "weekly": (_pct(0 if week == "-" else week), _epoch(r7)),
                    "age": max(age, 0), "from": "status line"}
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(HOME, ".cache", "assistant-agent", "usage.json"), encoding="utf-8") as f:
            d = json.load(f)
        age = t - float(d["saved"])
        five, week = d["data"]["five_hour"], d["data"].get("seven_day") or {}
        if -60 <= age < READING_MAX:
            return {"5-hour": (_pct(five["utilization"]), _epoch(five.get("resets_at"))),
                    "weekly": (_pct(week.get("utilization") or 0), _epoch(week.get("resets_at"))),
                    "age": max(age, 0), "from": "assistant"}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


def reset_text(ts):
    """a window's reset time in ET: `7:00 PM ET`, with the day when it is not today"""
    if ts is None:
        return "a time the reading does not give"
    day = "" if et(ts).date() == et().date() else et(ts).strftime("%a %b %-d, ")
    return f"{day}{clock(ts)} ET"


def reading_text(rd):
    return f"5h {rd['5-hour'][0]:.0f}%, week {rd['weekly'][0]:.0f}% ({rd['from']}, {int(rd['age'] // 60)} min ago)"


def usage_stop(slug, what, rd, count, part=None):
    """with a fresh reading at STOP_AT or over: refuse this launch (the user's `guard allow usage` lifts it)"""
    for window in ("5-hour", "weekly"):
        pct, reset = rd[window]
        if pct >= STOP_AT:
            refuse(slug, what, "usage", f"{pct:.0f}% of the {window} usage window is used ({rd['from']} reading, "
                   f"{int(rd['age'] // 60)} min old); no new launch from {STOP_AT}%. It resets at {reset_text(reset)}: do the "
                   f"work in this session and {NO_CLAUDE} until then", count, part)


def usage_note(rd, after):
    """what an allowed launch answers when a fresh reading stands in for the count of 30"""
    note = f"usage-guard: {reading_text(rd)}; {after} launch{'es' if after != 1 else ''} today, the 30-a-day rule is off"
    near = [f"{rd[w][0]:.0f}% of the {w} window (resets {reset_text(rd[w][1])})" for w, at in WARN_AT if rd[w][0] >= at]
    if near:
        note += f". Warning: {' and '.join(near)} is used; new launches are refused from {STOP_AT}%, so start only what the plan needs"
    return note


def plan_path(slug, session):
    return os.path.join(pdir(slug), "plan", _safe(session) + ".json")


def read_plan(root):
    """N of the last `## Launch plan` section's `Total: N` in the project's plans/WORKER_NOTES.md, else None"""
    try:
        text = open(os.path.join(root, "plans", "WORKER_NOTES.md"), errors="ignore").read()
    except OSError:
        return None
    parts = re.split(r"(?m)^## ", text)
    for sec in reversed(parts):
        if sec.startswith("Launch plan"):
            m = re.search(r"(?mi)^\W*Total:\s*(\d+)", sec)
            return int(m.group(1)) if m else None
    return None


def plan_state(slug, session):
    try:
        return json.load(open(plan_path(slug, session)))
    except (OSError, ValueError):
        return None


def plan_add(slug, session, n):
    st = plan_state(slug, session)
    if st is not None:
        st["used"] = st.get("used", 0) + n
        with open(plan_path(slug, session), "w") as f:
            json.dump(st, f)


def log(slug, verdict, count, what, reason, part=None):
    """part: the piece of a long command that launches; shown after the cut so the line says what was counted"""
    os.makedirs(G, exist_ok=True)
    what = " ".join((what or "").split())
    part = " ".join((part or "").split())
    if len(what) > 120:
        what = what[:120] if not part or part[:60] in what[:120] else what[:50] + " … " + part[:120]
    line = f"{et().strftime('%Y-%m-%d %I:%M:%S %p ET')} | {slug} | {verdict} | {count}/{DAILY} | {what} | {reason}\n"
    with open(os.path.join(G, "log"), "a") as f:
        f.write(line)


def block(slug, what, reason, count=None, part=None, run=None):
    """refuse this one call: exit 2, the reason on stderr and, as the last line, the command that passes or the
    line the user types (`run`)"""
    log(slug, "BLOCK", read_count(slug) if count is None else count, what, reason, part)
    sys.stderr.write(reason + "\n" + (run.strip() + "\n" if run else ""))
    sys.exit(2)


# ---- processes ----------------------------------------------------------------------------------------------------
def live_headless():
    """running `claude -p/--print` processes, not counting this hook's own ancestors"""
    if LIVE is not None:
        return LIVE
    mine, n = set(), 0
    if os.path.isdir("/proc/self"):
        p = os.getpid()
        while p > 1:
            mine.add(p)
            try:
                p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
            except (OSError, ValueError, IndexError):
                break
        rows = []
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    rows.append((int(d), open(f"/proc/{d}/cmdline", "rb").read().decode("utf-8", "replace").split("\0")))
                except OSError:
                    pass
    else:
        import subprocess
        out = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True).stdout
        table = {}
        rows = []
        for line in out.splitlines():
            parts = line.split(None, 2)
            if len(parts) == 3 and parts[0].isdigit():
                table[int(parts[0])] = int(parts[1])
                rows.append((int(parts[0]), parts[2].split()))
        p = os.getpid()
        while p > 1 and p in table:
            mine.add(p)
            p = table[p]
    for pid, argv in rows:
        if pid in mine or not argv:
            continue
        k = 0 if os.path.basename(argv[0]) == "claude" else (1 if len(argv) > 1 and os.path.basename(argv[1]) == "claude" and os.path.basename(argv[0]) in ("node", "bun") else None)
        if k is not None and any(a in ("-p", "--print") for a in argv[k + 1:]):
            n += 1
    return n


# ---- protected files ----------------------------------------------------------------------------------------------
_REAL = {}


def _real(p):
    r = _REAL.get(p)
    if r is None:
        r = _REAL[p] = os.path.realpath(os.path.expanduser(p))
    return r


_ROOTS = []


def _roots():
    """the guarded folders and files, resolved once per process"""
    if not _ROOTS:
        _ROOTS.append((tuple(_real(x) for x in (STATE, GUARDED, "~/.claude/hooks")),
                       {_real("~/.claude/settings.json"), _real("~/.claude/settings.local.json"), os.path.join(os.path.dirname(os.path.dirname(GUARDED)), "settings.json"),
                        _real("~/.claude/agents/worker.md"), os.path.join(os.path.dirname(os.path.dirname(GUARDED)), "agents", "worker.md"), _real("~/.local/bin/guard"),
                        os.path.join(HOME, ".local", "bin", "guard")}))
    return _ROOTS[0]


def protected(path, home=None):
    """a file the worker may not change: guard state, the hook, settings, its own agent file. `home`: the scratch
    home the command set for itself; its own `.claude/settings.json` is no guarded file"""
    rp = _real(path)
    dirs, exact = _roots()
    for root in dirs:
        if rp == root or rp.startswith(root + os.sep):
            return True
    if rp in exact:
        return True
    b, parent = os.path.basename(rp), os.path.basename(os.path.dirname(rp))
    if home and os.path.dirname(os.path.dirname(rp)) == _real(home):
        return False
    return b in ("settings.json", "settings.local.json") and parent == ".claude"


def holds_protected(path):
    """a directory that contains protected files (rm -rf ~/.claude)"""
    rp = _real(path)
    return any(r.startswith(rp + os.sep) for r in (_real(STATE), GUARDED, _real("~/.claude/settings.json")))


WRITERS = {"rm", "tee", "dd", "truncate", "chmod", "chown", "touch", "patch", "unlink", "shred", "sponge", "ed", "ex",
           "vi", "vim", "nano", "rmdir", "perl", "ruby", "tar", "unzip"}
DEST_WRITERS = {"cp", "ln", "install", "rsync", "mv"}
INTERP = re.compile(r"^(python[\d.]*|node|bun|deno|bash|sh|zsh)$")
SHELL = re.compile(r"^(bash|sh|zsh)$")
GIT_WRITE = {"checkout", "restore", "reset", "apply", "stash", "rm", "mv", "clean", "update-index", "revert", "am"}
SKIP = {"do", "then", "else", "elif", "if", "!", "while", "until", "nohup", "time", "nice", "setsid", "command", "exec",
        "sudo", "env", "builtin", "export"}
# what a Python or JS text does when it changes a file it was handed (reading one has none of these)
CODE_WRITES = re.compile(
    r"""open\s*\([^)]*,\s*(?:mode\s*=\s*)?[frb]*["'][^"']*[wax+]|(?<!stdout)(?<!stderr)\.write(?:_text|_bytes|lines)?\s*\(|\bdump\s*\("""
    r"""|\b(?:remove|unlink|rename|replace|truncate|rmtree|copy\w*|move|chmod|touch)\s*\(|writeFile|appendFile|createWriteStream"""
    r"""|\b(?:rm|unlink|rename|copyFile|truncate)Sync\s*\(""")
POSITIONAL = re.compile(r"\$\{?[@*1-9]")
UNKNOWN_HOME = ""         # the command set HOME to something that cannot be read here


def _home_value(val, home):
    """the home `HOME=<val>` gives: None for the real one, a path, or UNKNOWN_HOME"""
    if home is None:
        val = val.replace("${HOME}", HOME).replace("$HOME", HOME)
    elif home:
        val = val.replace("${HOME}", home).replace("$HOME", home)
    if not val or "$" in val or "`" in val or "\n" in val:
        return UNKNOWN_HOME
    val = os.path.expanduser(val) if home is None else val
    if not os.path.isabs(val):
        return UNKNOWN_HOME
    return None if _real(val) == _real(HOME) else val


def _steps(result, cwd, home=None):
    """each simple command with the home and the folder in effect: (cmd, words, index of the command word, the
    home its words were expanded with, the home the program it starts sees, its folder or None when a `cd` could
    not be followed). A bare `HOME=x` or `export HOME=x` lasts for the commands after it; `HOME=x prog` is for
    prog alone."""
    here = cwd
    for c in result.cmds:
        words = [w.text for w in c.words]
        own, i = home, 0
        while i < len(words):
            m = re.fullmatch(r"HOME=(.*)", words[i], re.S)
            if m:
                own = _home_value(m.group(1), home)
            elif not (re.fullmatch(r"\w+=.*", words[i], re.S) or words[i] in SKIP):
                break
            i += 1
        if i >= len(words):
            home = own
        yield c, words, i, home, own, here
        if i < len(words) and words[i] == "cd":
            to = [a for a in words[i + 1:] if not a.startswith("-") or a == "-"][:1]
            to = to[0] if to else "~"
            if home is None:
                to = os.path.expanduser(to.replace("${HOME}", HOME).replace("$HOME", HOME))
            elif home and (to == "~" or to.startswith("~/")):
                to = home + to[1:]
            elif home:
                to = to.replace("${HOME}", home).replace("$HOME", home)
            if to == "-" or "$" in to or "`" in to or to.startswith("~") or (here is None and not os.path.isabs(to)):
                here = None
            else:
                here = os.path.normpath(os.path.join(here or "/", to))


def _literals(code):
    """the whole strings of a Python text (of another text: what stands between quotes without a blank)"""
    import ast
    try:
        return [n.value for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                and 0 < len(n.value) <= 300 and not re.search(r"\s", n.value)]
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return [m.group(2) for m in re.finditer(r"""(['"])([^'"\s]{1,300})\1""", code)]


def _code_of(base, args, c, cwd, inline=False):
    """the text an interpreter runs (`-c` text, a heredoc on stdin and, unless `inline`, the head of its script
    file), else None"""
    k = 0
    while k < len(args) and args[k].startswith("-"):
        if args[k] == "-c" or (SHELL.match(base) and not args[k].startswith("--") and "c" in args[k]):
            return args[k + 1] if k + 1 < len(args) else None
        if args[k] == "-":
            return c.heredoc
        k += 1
    if k >= len(args):
        return c.heredoc
    if inline:
        return None
    p = os.path.expanduser(args[k])
    try:
        with open(p if os.path.isabs(p) else os.path.join(cwd, p), "rb") as f:
            raw = f.read(65536)
    except (OSError, ValueError):
        return None
    return None if b"\0" in raw[:1024] else raw.decode("utf-8", "replace")


def tamper(result, cwd, home=None):
    """the protected path a simple command of the analyzed text writes to, else None. `home`: the HOME the text
    runs with when its caller set one (None: the real home)."""
    for c, words, i, seen, _, here in _steps(result, cwd, home):
        base = os.path.basename(words[i]) if i < len(words) else ""
        args = words[i + 1:]

        def path_of(a):
            if seen is None:
                a = a.replace("$HOME", HOME).replace("${HOME}", HOME)
            elif seen:
                a = a.replace("$HOME", seen).replace("${HOME}", seen)
            if "=" in a and not a.startswith(("/", "~", ".")):
                a = a.split("=", 1)[1]
            elif a.startswith("-"):
                return None          # an option, not a file
            if not a or "$" in a or "\n" in a or len(a) > 400:
                return None
            if a.startswith("~") and seen is not None:
                if not seen or (a != "~" and not a.startswith("~/")):
                    return None          # a home that cannot be read here
                a = seen + a[1:]
            a = os.path.expanduser(a)
            if os.path.isabs(a):
                return a
            return os.path.join(here, a) if here else None          # after a `cd` that could not be followed

        for op, t in c.redirs:
            p = path_of(t.text)
            if p and op in (">", ">>", ">|", "&>", "<>") and protected(p, seen):
                return p
        if not (c.redirs or base in WRITERS or base in DEST_WRITERS or base in ("sed", "git") or INTERP.match(base)):
            continue
        if INTERP.match(base) and not SHELL.match(base):
            # a guarded file named in the program's own text (`open('settings.json', 'w')` in a heredoc)
            code = _code_of(base, args, c, here or cwd, inline=True)
            if code and CODE_WRITES.search(code):
                for lit in _literals(code):
                    p = path_of(lit) if not lit.startswith("-") and re.search(r"[/.~]", lit) else None
                    if p and protected(p, seen):
                        return p
        paths = [(k, path_of(a)) for k, a in enumerate(args)]
        hits = [(k, p) for k, p in paths if p and protected(p, seen)]
        held = [p for _, p in paths if p and holds_protected(p)]
        if base in ("rm", "mv", "rmdir") and held:
            return held[0]
        if not hits:
            continue
        hit = hits[0][1]
        if base in WRITERS:
            return hit
        if base in DEST_WRITERS and (base == "mv" or any(k == len(args) - 1 for k, _ in hits)):
            return hit
        if base == "sed" and any(a == "--in-place" or re.fullmatch(r"-[a-zA-Z]*i.*", a) for a in args):
            return hit
        if base == "git" and any(a in GIT_WRITE for a in args[:3]):
            return hit
        if INTERP.match(base):
            files = [k for k, a in enumerate(args) if not a.startswith("-")]
            if any(k != (files[0] if files else -1) for k, _ in hits):
                # a guarded file handed to a program: a write when the program's text writes what it is handed.
                # A text that only reads, or one that cannot be read here, runs.
                code = _code_of(base, args, c, here or cwd)
                if code is not None and (POSITIONAL if SHELL.match(base) else CODE_WRITES).search(code):
                    return hit
    return None


PROGRAM = re.compile(r"\.(py|js|mjs|cjs|ts)$")
PROGRAM_HEAD = re.compile(r"#!\s*\S*(python|node|bun|deno)")


def _program_write(code, cwd, home=None):
    """the guarded file a python or node program's text names, when that text writes; else None"""
    if not CODE_WRITES.search(code):
        return None

    def guarded(line):
        for lit in _literals(line):
            if lit.startswith("-") or re.search(r"[$%{]", lit) or not re.search(r"[/.~]", lit):
                continue          # an option, or a path with a blank still to fill: not one that can be read here
            if lit.startswith("~"):
                if lit != "~" and not lit.startswith("~/"):
                    continue
                lit = (home or HOME) + lit[1:]
            p = lit if os.path.isabs(lit) else os.path.join(cwd, lit)
            if protected(p, home):
                return p
        return None

    # A file that reads the log and writes its findings elsewhere is a reader. The guarded path has to stand in
    # the line that writes, or in a name that line opens, removes or writes through.
    names = {}
    lines = code.splitlines()
    for line in lines:
        p = guarded(line)
        if not p:
            continue
        if CODE_WRITES.search(line):
            return p
        m = re.match(r"\s*(?:(?:const|let|var)\s+)?([A-Za-z_]\w*)\s*=[^=]", line)
        if m:
            names[m.group(1)] = p
    for n, p in names.items():
        use = re.compile(r"(?:\b(?:open|remove|unlink|rename|replace|truncate|rmtree|copy\w*|move|chmod|touch|writeFile\w*"
                         r"|appendFile\w*|createWriteStream|\w+Sync)\s*\(\s*%s\b|\b%s\.(?:write\w*|unlink|touch|rename|replace|open)\s*\()" % (n, n))
        if any(use.search(line) and CODE_WRITES.search(line) for line in lines):
            return p
    return None


def is_guard_copy(path):
    """a file of the guard itself: the live one, or a copy in another clone or worktree. Its text is full of the
    guard's own words and state paths, so it is not read as a script that uses them."""
    rp = _real(path)
    if rp.startswith(GUARDED + os.sep):
        return True
    d = os.path.dirname(rp)
    return all(os.path.isfile(os.path.join(d, f)) for f in GUARD_FILES)


def guard_use(result, cwd, home=None):
    """(reason, what passes) when a simple command runs the user's `guard allow|revoke|recount|plan`, runs the hook
    by hand against the real state, or types into the worker's own pane; else None"""
    for c, words, ci, _, own, _ in _steps(result, cwd, home):
        names = [os.path.basename(w) for w in words]
        for i, n in enumerate(names):
            if n in ("guard", "usage_guard.py"):
                rest = [x for x in words[i + 1:] if not x.startswith("-")]
                rest = rest[1:] if rest and rest[0] == "cli" else rest
                if rest and rest[0] in GUARD_SUBS:
                    return (R6 + f". {ONE} Reading passes (guard status, guard log, guard usage today); the user "
                            "types this one in their own terminal:", " ".join(["guard"] + rest))
                ran = i == ci or (i > ci and INTERP.match(names[ci]) and all(w.startswith("-") for w in words[ci + 1:i]))
                if n == "usage_guard.py" and ran and "cli" not in words[i + 1:] and own is None:
                    # the hook run by hand writes the real log, counts and session marks
                    return (R6 + f": run by hand, the hook writes the real log and counts. {ONE} With a home of "
                            "its own it passes:", 'HOME="$(mktemp -d)" ' + " ".join(_q(w) for w in words[ci:]))
            if n == "tmux":
                a = words[i + 1:]
                if any(x in ("send-keys", "send", "paste-buffer", "pasteb") for x in a) and "-L" not in a and "-S" not in a:
                    t = a[a.index("-t") + 1] if "-t" in a and a.index("-t") + 1 < len(a) else None
                    if t is None or t == os.environ.get("TMUX_PANE") or t.lstrip("%") == (os.environ.get("TMUX_PANE") or "x").lstrip("%"):
                        return (R7 + f". {ONE} Keys to another pane or another server pass:",
                                "tmux -L <server> send-keys -t <pane> <keys>")
    return None


def is_state(path):
    rp = _real(path)
    return rp == _real(STATE) or rp.startswith(_real(STATE) + os.sep)


# ---- what the worker is told --------------------------------------------------------------------------------------
def count_note(before, after, plan=None):
    left = max(DAILY - after, 0)
    if any(before < m <= after for m in MARKS):
        tail = f"; plan used {plan.get('used', 0)} of {plan.get('total')}" if plan else ""
        return f"usage-guard: {after}/{DAILY} used, {left} left today{tail}"
    return f"usage-guard: {after}/{DAILY} used today, {left} left"


def _q(w):
    import shlex
    m = re.fullmatch(r"(\w+)=(.*)", w, re.S)
    if m and not re.fullmatch(r"[\w@%+=:,./-]*", m.group(2)):
        return m.group(1) + '="' + m.group(2).replace('"', '\\"') + '"'
    return w if w.startswith("<") else shlex.quote(w)


def top_text(L):
    return " ".join(_q(w.text) for w in L.top.words) if L is not None and L.top is not None else ""


def biggest(r):
    return max(r.launches, key=lambda L: (L.top is not None, L.total()), default=None)


def smaller(r, jobs, first=None):
    """the command that launches, rewritten to fit: `-j <jobs>`, and with `first` only that many of its scenes.
    None when the launch is not a script call that takes -j."""
    import shellscan
    L = biggest(r)
    if L is None or L.top is None or not L.script:
        return None
    words = [w.text for w in L.top.words]
    k = next((i for i, w in enumerate(words) if not re.fullmatch(r"\w+=.*", w, re.S) and not w.startswith("-")
              and ("/" in w or w.endswith((".sh", ".py")))), None)
    if k is None:
        return None
    jn, rest = shellscan._jobs(words[k + 1:], {})
    if jn is None and not L.takes_j:
        return None
    flags = [a for a in rest if a.startswith("-")]
    names = [a for a in rest if not a.startswith("-")]
    if first is not None:
        names = (names or L.items or [f"<{first} scene name{'s' if first != 1 else ''}>"])[:first]
    return " ".join(_q(w) for w in words[:k + 1] + ["-j", str(jobs)] + flags + names)


def say(note, extra=None):
    out = {"hookEventName": "PreToolUse", "additionalContext": note}
    out.update(extra or {})
    print(json.dumps({"hookSpecificOutput": out}))


# ---- hooks --------------------------------------------------------------------------------------------------------
def bash_hook(data):
    ti = data.get("tool_input") or {}
    cmd = ti.get("command") or ""
    cwd = data.get("cwd") or os.getcwd()
    slug = slug_of(cwd)
    if EXEMPT.fullmatch(cmd):
        return 0          # looks at state or checks syntax: starts no claude
    sys.path.insert(0, HERE)
    import shellscan
    try:
        r = shellscan.analyze(cmd, cwd)
        why = guard_use(r, cwd)
        hit = tamper(r, cwd)
    except Exception:
        return 0          # a command the guard cannot read runs
    for p, t in r.script_texts:          # a script the command runs is checked for what it does, not for what it says
        if hit or why or is_guard_copy(p) or not HINT.search(t):
            continue
        try:
            home = _home_value(r.script_home[p], None) if p in r.script_home else None
            if PROGRAM.search(p) or PROGRAM_HEAD.match(t):
                # a python or node program is not shell text: a quoted `guard allow` or hook call in it runs
                # nothing. It is held to what inline code is held to: a guarded path in a text that writes.
                hit = _program_write(t, cwd, home)
                continue
            rs = shellscan.analyze(t, os.path.dirname(p) or cwd)
            why, hit = guard_use(rs, cwd, home), tamper(rs, cwd, home)
        except Exception:
            why = hit = None
    if why:
        block(slug, cmd, why[0], run=why[1])
    if hit:
        if is_state(hit):
            block(slug, cmd, R6 + f": this command writes {hit}. {ONE} Reading it passes:", run="guard status")
        refuse(slug, cmd, "edits", f"this command writes {hit}, a guarded file")
    if not r.launches:
        return 0
    part = top_text(biggest(r))
    with Lock(slug):
        unlocked = allow_until(slug)
        count = read_count(slug)
        live = live_headless()
        total = r.conc + live
        rd = usage_reading()
        # with a fresh reading the real percentages decide and the count of 30 does not
        left = max(DAILY - count, 0) if rd is None else max(DAILY, r.total * 2 + 1)
        if rd is not None and not unlocked:
            usage_stop(slug, cmd, rd, count, part)
        if total > MAX_HEADLESS and not unlocked:
            extra = f" ({live} already running)" if live else ""
            room = MAX_HEADLESS - live
            fit = smaller(r, max(room, 1))
            if room <= 0:
                tip = f"Wait for {'it' if live == 1 else 'one'} to finish, then run: {fit}" if fit else "Wait for one to finish, then start one launch at a time."
            else:
                tip = f"Run: {fit}" if fit else f"Start at most {room} at a time: one launch per command, or -P {room} / -j {room}."
            block(slug, cmd, f"blocked by usage-guard: {total} parallel headless claude runs (max {MAX_HEADLESS}){extra}. {tip}"
                             + ("" if fit else f" {BY_USER}"), count, part, None if fit else ALLOW_2H)
        if rd is None and count + r.total > DAILY and not unlocked:
            fit = smaller(r, 1, left) if left else None
            tip = ("book a worker for 12:05 AM (mcp__run-agent__run, at 12:05am) if nothing else is buildable; otherwise " + NO_CLAUDE
                   ) if not left else (f"the same script with {left} scene{'s' if left != 1 else ''} fits" if fit else f"start at most {left} more, one at a time")
            refuse(slug, cmd, "cap", f"{count}/{DAILY} headless launches used today for {slug}; this adds {r.total}. {left} left "
                                     f"today: {tip}", count, part, fit)
        if r.missing:
            miss = " and ".join(r.missing)
            if r.in_script:
                where = os.path.relpath(r.in_script, project_root(cwd)) if r.in_script.startswith(project_root(cwd)) else r.in_script
                block(slug, cmd, f"blocked by usage-guard: the headless claude launch in {where} lacks {miss}. Run it with "
                                 f"CLAUDE_GUARD_FLAGS=\"{SUGGEST}\" if the script passes that variable to claude, or edit "
                                 f"the script to pass {SUGGEST}.", count, part, f'CLAUDE_GUARD_FLAGS="{SUGGEST}" {part}' if part else None)
            block(slug, cmd, f"blocked by usage-guard: headless claude launch lacks {miss}. Add {SUGGEST}.", count, part,
                  f"{part} {SUGGEST}" if part else None)
        for L in r.launches:
            words = [w.text for w in L.top.words] if L.top is not None else []
            m = next((words[i + 1] for i, w in enumerate(words[:-1]) if w == "--model"), None) or next(
                (w.split("=", 1)[1] for w in words if w.startswith("--model=")), None)
            if (L.script is None and m and re.match(r"(opus|fable|claude-opus|claude-fable)", m.lower())
                    and not any(a == "report-writer" or a.endswith("=report-writer") for a in words)):
                same = top_text(L).replace(m, "sonnet", 1)
                refuse(slug, cmd, "model", f"this headless claude runs on {m}; the same check on a cheaper model is --model sonnet", count, part, same)
        sess = data.get("session_id") or ""
        pl = plan_state(slug, sess)
        if pl is None:
            if rule_until(slug, "plan"):
                pl = {"total": max(left, 1), "used": 0}
            else:
                total = read_plan(project_root(cwd))
                if total is None:
                    block(slug, cmd, "blocked by usage-guard: no launch plan. Before the first launch append to plans/WORKER_NOTES.md "
                                     "`## Launch plan — <time> ET`, one line per criterion with its launches, then `Total: N`. "
                                     "Then this command passes; or the user lifts the rule from their own terminal:", count, part,
                          'guard allow plan 30 "<why>"')
                if total > left and not unlocked:
                    block(slug, cmd, f"blocked by usage-guard: the launch plan says Total: {total} but {left} are left today. "
                                     f"Plan for at most {left}. {BY_USER}", count, part, 'guard allow plan 30 "<why>"')
                pl = {"total": total, "used": 0}
            os.makedirs(os.path.dirname(plan_path(slug, sess)), exist_ok=True)
            with open(plan_path(slug, sess), "w") as f:
                json.dump(pl, f)
        elif pl.get("used", 0) + r.total > pl.get("total", 0) and not unlocked:
            refuse(slug, cmd, "plan", f"launch plan is {pl.get('total')} and {pl.get('used', 0)} are used; this adds {r.total}", count, part)
        if r.total >= BIG and 2 * r.total > left and not unlocked:
            # a big bite of what is left: turned back once, nothing counted; the same command again within 10 minutes runs
            cdir = os.path.join(pdir(slug), "confirm")
            os.makedirs(cdir, exist_ok=True)
            mark = os.path.join(cdir, digest(cmd))
            try:
                asked = float(open(mark).read().strip())
            except (OSError, ValueError):
                asked = None
            if asked is None or not 0 <= now() - asked <= CONFIRM:
                with open(mark, "w") as f:
                    f.write(f"{now()}\n")
                block(slug, cmd, f"blocked by usage-guard: this takes {r.total} of your {left} left today. Pick fewer "
                                 "scenes, or send the same command again to confirm.", count, part, part or None)
            os.unlink(mark)
        before, count = count, add_count(slug, r.total)
        plan_add(slug, sess, r.total)
        why = f"{r.total} launch{'es' if r.total != 1 else ''}, {r.conc} at once" + (f", unlocked until {clock(unlocked)}" if unlocked else "")
        log(slug, "ALLOW", count, cmd, why, part)
        tid = _safe(data.get("tool_use_id") or "")
        if tid and not ti.get("run_in_background"):
            rdir = os.path.join(pdir(slug), "runs")
            os.makedirs(rdir, exist_ok=True)
            with open(os.path.join(rdir, tid), "w") as f:
                json.dump({"t": now(), "n": r.total, "cmd": part or cmd[:200]}, f)
    say(count_note(before, count, plan_state(slug, sess)) if rd is None else usage_note(rd, count))
    return 0


def headless_started(root, since, own):
    """headless (`claude -p`) session files of this project whose first record is at or after `since`"""
    from datetime import datetime
    base = os.path.join(HOME, ".claude", "projects")
    want = re.sub(r"[^A-Za-z0-9]", "-", root)
    n = 0
    try:
        dirs = [d for d in os.listdir(base) if d == want or d.startswith(want + "-")]
    except OSError:
        return 0
    for d in dirs:
        try:
            entries = list(os.scandir(os.path.join(base, d)))
        except OSError:
            continue
        for e in entries:
            if not e.name.endswith(".jsonl") or e.name[:-6] == own:
                continue
            try:
                if e.stat().st_mtime < since - 1:          # a file's time can trail the clock by a tick
                    continue
                with open(e.path, errors="ignore") as f:
                    head = f.read(16384)
            except OSError:
                continue
            if '"entrypoint":"sdk-cli"' not in head:
                continue
            m = re.search(r'"timestamp":"([^"]+)"', head)
            try:
                first = datetime.fromisoformat(m.group(1).replace("Z", "+00:00")).timestamp() if m else 0
            except ValueError:
                first = 0
            if first >= since - 1:
                n += 1
    return n


def post_hook(data):
    """after an allowed launch command: if it started more headless sessions than were counted, count the rest"""
    cwd = data.get("cwd") or os.getcwd()
    slug, tid = slug_of(cwd), _safe(data.get("tool_use_id") or "")
    path = os.path.join(G, slug, "runs", tid)
    if not tid or not os.path.exists(path):
        return 0
    try:
        rec = json.load(open(path))
        os.unlink(path)
    except (OSError, ValueError):
        return 0
    seen = headless_started(project_root(cwd), rec.get("t", now()), data.get("session_id") or "")
    more = seen - int(rec.get("n", 0))
    if more <= 0:
        return 0
    with Lock(slug):
        before, count = read_count(slug), add_count(slug, more)
        log(slug, "RECOUNT", count, rec.get("cmd") or "", f"counted {rec.get('n')}, started {seen} headless sessions: +{more}")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
          f"usage-guard: that command started {seen} headless sessions, {more} more than counted. " + count_note(before, count)[13:]}}))
    return 0


def save_past_days():
    """SessionStart: `guard usage <day> <project>` for every past day of every project that has a launch count and
    no saved totals (a day is not lost when no worker starts on the day after it), so next month's audit has them
    after the transcripts expire. One detached process runs them one after the other."""
    if NOW is not None and not os.environ.get("GUARD_SAVE_USAGE"):
        return
    day, todo = today(), []
    try:
        slugs = sorted(os.listdir(G))
    except OSError:
        return
    for sl in slugs:
        try:
            names = set(os.listdir(os.path.join(G, sl)))
        except OSError:
            continue
        for name in sorted(names):
            m = re.fullmatch(r"(\d{4}-\d\d-\d\d)\.count", name)
            if not m or m.group(1) >= day or f"{m.group(1)}.usage.json" in names or f"{m.group(1)}.usage.started" in names:
                continue
            open(os.path.join(G, sl, f"{m.group(1)}.usage.started"), "w").close()
            todo += [m.group(1), sl]
    if not todo:
        return
    import subprocess
    each = ("import subprocess, sys\nfor i in range(2, len(sys.argv), 2):\n"
            "    subprocess.run([sys.executable, sys.argv[1], 'cli', 'usage', sys.argv[i], sys.argv[i + 1]],"
            " stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n")
    subprocess.Popen([sys.executable, "-c", each, os.path.join(HERE, "usage_guard.py")] + todo, stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                     env=dict(os.environ, GUARD_SAVE_USAGE="1"))


def session_start(data):
    slug = slug_of(data.get("cwd") or os.getcwd())
    count = read_count(slug)
    save_past_days()
    rd = usage_reading()
    real = "" if rd is None else f"; {reading_text(rd)}: while a reading is fresh the 30-a-day rule is off"
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext":
          f"usage-guard: {count}/{DAILY} launches already used today for {slug}, {max(DAILY - count, 0)} left{real}"}}))
    return 0


def norm(s):
    return " ".join((s or "").lower().split())


def digest(s):
    import hashlib
    return hashlib.sha1(norm(s).encode()).hexdigest()[:16]


def live_agents(slug, session):
    """live subagents of this session: files written by SubagentStart plus launches allowed a moment ago"""
    d, n, t = os.path.join(pdir(slug), "live"), 0, now()
    for name in os.listdir(d):
        p = os.path.join(d, name)
        try:
            age = t - os.path.getmtime(p)
            owner = open(p).read().strip()
        except OSError:
            continue
        if age > (STALE_PENDING if name.startswith("pending-") else STALE_LIVE) or age < -STALE_LIVE:
            if NOW is None:
                try:
                    os.unlink(p)
                except OSError:
                    pass
            continue
        if owner == session:
            n += 1
    return n


def agent_hook(data):
    ti = dict(data.get("tool_input") or {})
    cwd = data.get("cwd") or os.getcwd()
    slug, session = slug_of(cwd), data.get("session_id") or ""
    desc, prompt = ti.get("description") or "", ti.get("prompt") or ""
    what = f"Agent[{ti.get('subagent_type') or 'default'}] {desc or prompt}"
    with Lock(slug):
        unlocked = allow_until(slug)
        count = read_count(slug)
        rd = usage_reading()
        if not unlocked:
            if rd is not None:
                usage_stop(slug, what, rd, count)
            n = live_agents(slug, session)
            if n >= MAX_SUBAGENTS:
                block(slug, what, f"blocked by usage-guard: {n} subagents running (max {MAX_SUBAGENTS}); wait for one to finish. "
                                  f"{ONE} {BY_USER}", count, run=ALLOW_2H)
            dpath = os.path.join(pdir(slug), f"{today()}.dispatched")
            nd, np_, nf = norm(desc), norm(prompt[:200]), digest(prompt)
            try:
                rows = [json.loads(l) for l in open(dpath) if l.strip()]
            except (OSError, ValueError):
                rows = []
            for row in rows:
                # the same description, or the same prompt: its first 200 characters match and so does the rest (prompts
                # built from one template share their opening and differ further down, e.g. in a video id)
                if (nd and row.get("desc") == nd) or (np_ and row.get("prompt") == np_ and row.get("full") == nf):
                    block(slug, what, f"blocked by usage-guard: \"{row.get('shown') or desc}\" was already dispatched today at "
                                      f"{clock(row.get('t'))}; reuse its output. {ONE} {BY_USER}", count, run=ALLOW_2H)
            if rd is None and count + 1 > DAILY:
                refuse(slug, what, "cap", f"{count}/{DAILY} launches used today for {slug}; this adds 1. 0 left today: do the work "
                                          f"in this session and {NO_CLAUDE}, or book a worker for 12:05 AM", count)
        before, count = count, add_count(slug, 1)
        plan_add(slug, session, 1)
        with open(os.path.join(pdir(slug), f"{today()}.dispatched"), "a") as f:
            f.write(json.dumps({"t": now(), "desc": norm(desc), "prompt": norm(prompt[:200]), "full": digest(prompt), "shown": desc or prompt[:60]}) + "\n")
        pend = os.path.join(pdir(slug), "live", f"pending-{data.get('tool_use_id') or int(now() * 1000)}")
        with open(pend, "w") as f:
            f.write(session)
        if NOW is not None:
            os.utime(pend, (NOW, NOW))
        notes, changed = [], False
        st = ti.get("subagent_type") or ""
        model = ti.get("model")
        if st in KEEP:
            # the one type that is not sent to helper: it keeps its own model, passed per call because that is the
            # only thing that outranks the worker's forced subagent model
            notes.append(f"{st} kept on {KEEP[st]}")
            if model != KEEP[st]:
                ti["model"] = KEEP[st]
                changed = True
        elif st != "helper":
            notes.append(f"subagent_type {st or '(default)'} rewritten to helper")
            ti["subagent_type"] = "helper"
            changed = True
        if st not in KEEP:
            # every other subagent gets its model from here, on each call: a per-call model outranks the agent file,
            # so a `helper.md` a project supplies with a bigger model changes nothing
            forced = (os.environ.get("CLAUDE_CODE_SUBAGENT_MODEL") or "").lower()
            forced = forced if forced in CHEAP_MODELS else "sonnet"
            if str(model or "").lower() not in CHEAP_MODELS:
                notes.append(f"model={model} requested, forced {forced}" if model else f"model set to {forced}")
                ti["model"] = forced
                changed = True
        if unlocked:
            notes.append(f"unlocked until {clock(unlocked)}")
        log(slug, "ALLOW", count, what, "; ".join(notes) or "subagent launch")
    say(count_note(before, count, plan_state(slug, session)) if rd is None else usage_note(rd, count), {"permissionDecision": "allow", "permissionDecisionReason": "usage-guard: " + "; ".join(notes),
                                    "updatedInput": ti} if changed else None)
    return 0


def file_hook(data):
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    cwd = data.get("cwd") or os.getcwd()
    if path and protected(path if os.path.isabs(os.path.expanduser(path)) else os.path.join(cwd, path)):
        full = path if os.path.isabs(os.path.expanduser(path)) else os.path.join(cwd, path)
        slug = slug_of(cwd)
        if is_state(full):
            block(slug, f"{data.get('tool_name')} {path}", R6 + f". {ONE} Reading it passes:", run="guard status")
        refuse(slug, f"{data.get('tool_name')} {path}", "edits", f"{path} is a guarded file")
    return 0


def _safe(s):
    return re.sub(r"[^\w.-]", "_", str(s))[:80]


def subagent_start(data):
    session, aid = data.get("session_id") or "", _safe(data.get("agent_id") or "")
    if not aid or not os.path.isdir(G):
        return 0
    import glob
    pend = []
    for p in glob.glob(os.path.join(G, "*", "live", "pending-*")):
        try:
            if open(p).read().strip() == session and now() - os.path.getmtime(p) <= STALE_LIVE:
                pend.append((os.path.getmtime(p), p))
        except OSError:
            pass
    if not pend:
        return 0          # not a subagent the guard allowed for a worker
    _, p = min(pend)
    live = os.path.join(os.path.dirname(p), aid)
    os.replace(p, live)
    os.utime(live, (now(), now()))
    return 0


def subagent_stop(data):
    aid = _safe(data.get("agent_id") or "")
    if aid and os.path.isdir(G):
        import glob
        for p in glob.glob(os.path.join(G, "*", "live", aid)):
            try:
                os.unlink(p)
            except OSError:
                pass
    return 0


def is_worker(data):
    session = _safe(data.get("session_id") or "")
    marker = os.path.join(G, "sessions", session)
    if data.get("agent_type") == "worker":
        if session and not os.path.exists(marker):
            os.makedirs(os.path.dirname(marker), exist_ok=True)
            open(marker, "w").close()
        return True
    # a subagent inside a worker session is the worker's work too
    return bool(session and data.get("agent_id") and os.path.exists(marker))


def hook():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    event = data.get("hook_event_name")
    if event == "SubagentStart":
        return subagent_start(data)
    if event == "SubagentStop":
        return subagent_stop(data)
    if event not in ("PreToolUse", "PostToolUse", "SessionStart") or not is_worker(data):
        return 0
    if event == "SessionStart":
        return session_start(data)
    tool = data.get("tool_name")
    if event == "PostToolUse":
        return post_hook(data) if tool in ("Bash", "Monitor", "Edit", "Write", "NotebookEdit", "MultiEdit") else 0
    if tool in ("Bash", "Monitor"):
        return bash_hook(data)
    if tool == "Agent":
        return agent_hook(data)
    if tool in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        return file_hook(data)
    return 0


def main():
    global NOW, LIVE, G, GUARDED
    argv = sys.argv[1:]
    if argv and argv[0] == "cli":
        sys.path.insert(0, HERE)
        import guard_cli
        return guard_cli.main(argv[1:])
    while argv:
        a = argv.pop(0)
        if a == "--now":
            NOW = float(argv.pop(0))
        elif a == "--live":
            LIVE = int(argv.pop(0))
        elif a == "--env":
            k, _, v = argv.pop(0).partition("=")
            os.environ[k] = v
        elif a == "--state":
            G = argv.pop(0)
        elif a == "--guarded":
            GUARDED = os.path.realpath(argv.pop(0))
    return hook()


if __name__ == "__main__":
    sys.exit(main())
