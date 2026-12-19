#!/usr/bin/env python3
"""A build-judge-keep-best loop for a project whose plans/PLAN.md has a `## Judged loop` section.

    judge-loop.py check                         judge the anchors in plans/loop/anchors/ (judge mode) or try the
                                                metric and the guard (number mode); a clean check freezes the prompts
    judge-loop.py baseline                      score the kept best (HEAD); the time limit counts from here
    judge-loop.py cand K "<fault>" "<change>"   the working tree is candidate K (1-3) of this round: commit it on
                                                branch loop/r<N>-c<K>, run Capture, return to the kept best
    judge-loop.py round                         score the round's three candidates; keep the lowest if it beats the
                                                kept best and the guard passes, else git stays on the kept best
    judge-loop.py history                       every scored row into plans/loop/history.md, best last
    judge-loop.py status                        the round, the kept best, the time used
    judge-loop.py page                          plans/loop/page.html, a page per round for a person to read

Every subcommand prints one line and keeps its files under the project's plans/loop/. Without the section each
exits 2 with `refused: plans/PLAN.md has no "## Judged loop" section`.

The section's lines: `Mode:` judge or number; `Wanted:` the description a judge is given; `Capture:` a command that
writes the files to be judged into "$LOOP_OUT"; `Guard:` a command that must exit 0 for a candidate to be kept;
`Time limit:` (2h, 90m); optional `References:` (paths, comma separated); for number mode `Metric:` (a command whose
last printed number is the score), `Direction:` lower or higher, `Target:`. Judge mode also takes any number of
`Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines: what a person judged, with their words. `check`
copies each path that is no reference into plans/loop/anchors/ as wrong-person-<n> or ref-person-<n> (n is the
line's place among these lines), and every judge's first turn lists the items with the words.

Judge mode: a set of captured files goes to three fresh headless judges, two at once, each in a neutral folder
(~/.cache/judge-loop/j<k>) so no project file, path or commit message reaches it. A judge is given the description,
the references and the files, and replies OVERALL= and zero or more
FAULT=<wanted> | <shown instead> | <part> | major|minor | <confidence 1-5>. One more fresh session then answers
CONFIRM or REJECT for every claimed major. The score is the count of confirmed majors over the three judges; lower
is better and 0 is a pass once a second judging of the same files and of the anchors agrees.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time

HEADING = "## Judged loop"
KEYS = ("Mode", "Wanted", "Capture", "Guard", "Time limit", "References", "Metric", "Direction", "Target")
JUDGES = 3  # an odd panel; the loop this is copied from converged with three
CANDS = 3  # candidates a round, so one round can tell three changes apart
AT_ONCE = 2  # the usage guard allows two headless sessions at once
STEP_TIMEOUT = 900  # seconds a judge may take for one reply; a judged picture set took under 4 minutes
COMMAND_TIMEOUT = 1800  # seconds a Capture, Guard or Metric command may take
TEXT_LIMIT = 60000  # characters of one text file sent to a judge, about 15,000 tokens
JUDGE_HOME = os.path.join(os.path.expanduser("~"), ".cache", "judge-loop")
# A judge has no tools and no session file, and stops at 6 dollars or 40 turns (the usage guard needs both caps).
CLAUDE = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
          "--model", "opus", "--effort", "medium", "--max-budget-usd", "6", "--max-turns", "40", "--tools", "",
          "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]
IMAGES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
          ".webp": "image/webp"}
COLS = ["round", "cand", "commit", "score", "verdict", "cost", "time", "prompt", "filter", "fault", "change", "dir"]
HERE = os.path.dirname(os.path.abspath(os.path.realpath(__file__)))
TEMPLATES = os.path.join(os.path.dirname(HERE), "prompts")
PERSON = {"Rejected": ("wrong", "rejected"), "Accepted": ("ref", "accepted")}  # line name: anchor kind, word
# What a first turn says above the person's items when the project's prompt copy has no `=== PERSON` section.
# One text per prompt, each equal to that template's section word for word (a test compares them).
_PERSON_HEAD = ("The owner has looked at the examples below and judged each one; the owner's own words about it are "
                "given with it.\nAn example the owner rejected shows what is not wanted, and an example the owner "
                "accepted shows what is wanted.\n")
PERSON_TEXT = {
    "judge": _PERSON_HEAD + "Report a difference where the work itself shows it, because the examples explain the "
                            "description and are not the work being judged.",
    "filter": _PERSON_HEAD + "Confirm a claim where the work itself shows what the claim says, because the examples "
                             "explain the description and are not the work being checked.",
}


class Stop(Exception):
    """One line for the caller and an exit code."""

    def __init__(self, line, code=1):
        super().__init__(line)
        self.line, self.code = line, code


# ---- the project and its section -----------------------------------------------------------------------------

def find_root():
    d = os.getcwd()
    while True:
        if os.path.isfile(os.path.join(d, "plans", "PLAN.md")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return os.getcwd()
        d = up


def read_section(root):
    """The section's lines as {key: value}; the last such heading in the plan counts, so an amendment wins."""
    path = os.path.join(root, "plans", "PLAN.md")
    lines = open(path, encoding="utf-8").read().splitlines() if os.path.isfile(path) else []
    at = [i for i, line in enumerate(lines) if line.strip() == HEADING]
    if not at:
        print(f'refused: plans/PLAN.md has no "{HEADING}" section', file=sys.stderr)
        sys.exit(2)
    sec, cur, person = {}, None, []
    for line in lines[at[-1] + 1:]:
        if re.match(r"#{1,2} ", line):
            break
        m = re.match(r"\s*(?:[-*]\s+)?(?:\*\*)?`?(Rejected|Accepted)`?(?:\*\*)?:`?\s*(.*)$", line)
        if m:
            cur = None
            path, bar, words = m.group(2).partition("|")
            if not bar or not path.strip().strip("`").strip() or not words.strip():
                refuse(f'a "{m.group(1)}:" line is "{m.group(1)}: <path> | <words>"')
            person.append((m.group(1), path.strip().strip("`").strip(), words.strip()))
            continue
        m = re.match(r"\s*(?:[-*]\s+)?(?:\*\*)?`?(" + "|".join(KEYS) + r")`?(?:\*\*)?:\s*(.*)$", line)
        if m:
            cur = m.group(1).lower()
            sec[cur] = m.group(2).strip()
        elif cur and line.strip():
            sec[cur] += "\n" + line.strip()
    for k, v in sec.items():
        if len(v) > 1 and v[0] == v[-1] and v[0] in "`\"" and v.count(v[0]) == 2:
            sec[k] = v[1:-1].strip()
    mode = sec.get("mode", "").lower()
    need = {"judge": ("Wanted", "Capture", "Guard", "Time limit"),
            "number": ("Metric", "Target", "Guard", "Time limit")}
    if mode not in need:
        refuse('the "Mode:" line is "judge" or "number"' if "mode" in sec else 'has no "Mode:" line')
    sec["mode"] = mode
    for key in need[mode]:
        if not sec.get(key.lower()):
            refuse(f'has no "{key}:" line')
    sec["limit"] = seconds(sec["time limit"])
    if not sec["limit"]:
        refuse(f'"Time limit: {sec["time limit"]}" is not a time such as 2h or 90m')
    if mode == "number":
        sec["direction"] = sec.get("direction", "lower").lower()
        if sec["direction"] not in ("lower", "higher"):
            refuse('"Direction:" is "lower" or "higher"')
        try:
            sec["goal"] = float(sec["target"]) * (-1 if sec["direction"] == "higher" else 1)
        except ValueError:
            refuse(f'"Target: {sec["target"]}" is not a number')
    sec["refs"], listed = [], []
    for i, p in enumerate(x.strip().strip("`") for x in re.split(r"[,\n]", sec.get("references", "")) if x.strip()):
        full = p if os.path.isabs(p) else os.path.join(root, p)
        if not os.path.exists(full):
            refuse(f'"References:" names {p}, which is not there')
        listed.append(os.path.realpath(full))
        sec["refs"] += [f for _, files in items_of(full) for _, f in files]
    sec["refs"] = [(f"reference {i}", f) for i, f in enumerate(sec["refs"], 1)]
    # what a person judged: a path listed under References stays a reference, any other becomes an anchor at check
    sec["person"] = []
    for n, (name, p, words) in enumerate(person if mode == "judge" else [], 1):
        full = os.path.realpath(p if os.path.isabs(p) else os.path.join(root, p))
        kind, word = PERSON[name]
        sec["person"].append({"n": n, "kind": kind, "word": word, "path": p, "full": full, "words": words,
                              "listed": full in listed,
                              "refs": [label for label, f in sec["refs"]
                                       if os.path.realpath(f) == full
                                       or os.path.realpath(f).startswith(full + os.sep)] if full in listed else []})
    sec["person_hash"] = text_hash("\n".join("\t".join(x) for x in person)) if sec["person"] else None
    return sec


def refuse(what):
    print(f'refused: the "{HEADING}" section {what}' if not what.startswith('"') and not what.startswith("the ")
          else f'refused: the "{HEADING}" section: {what}', file=sys.stderr)
    sys.exit(2)


def seconds(text):
    units = {"h": 3600, "m": 60, "d": 86400}
    total = 0.0
    for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(d|h|m)", text.lower()):
        total += float(n) * units[u]
    return total


def now_et():
    import datetime
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M %Z")
    except Exception:  # noqa: BLE001 - no time zone data: Eastern standard time by hand
        t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=5)
        return t.strftime("%Y-%m-%d %H:%M EST")


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(path + ".tmp", path)


def num(x):
    """A score as written: 6, -9.5."""
    return f"{x:g}" if isinstance(x, float) else str(x)


class Loop:
    """The project folder, its section and the files under plans/loop/."""

    def __init__(self):
        self.root = find_root()
        self.sec = read_section(self.root)
        self.mode = self.sec["mode"]
        self.dir = os.path.join(self.root, "plans", "loop")
        self.state_path = os.path.join(self.dir, "state.json")
        self.tsv = os.path.join(self.dir, "results.tsv")
        self.prompt = os.path.join(self.dir, "judge_prompt.txt")
        self.filter = os.path.join(self.dir, "filter_prompt.txt")
        self.checked = os.path.join(self.dir, "checked.json")
        self.anchors_dir = os.path.join(self.dir, "anchors")

    def rel(self, path):
        return os.path.relpath(path, self.dir)

    def path(self, rel):
        return os.path.join(self.dir, rel)

    # -- git

    def git(self, *args, check=True):
        r = subprocess.run(["git", *args], cwd=self.root, text=True, capture_output=True)
        if check and r.returncode:
            raise Stop(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[-200:]}")
        return r.stdout.strip() if check else r

    def head(self):
        return self.git("rev-parse", "--short", "HEAD")

    def sh(self, cmd, **env):
        """A command of the section, run from the project folder: (exit code, output)."""
        proc = subprocess.Popen(["bash", "-c", cmd], cwd=self.root, env=dict(os.environ, **env), text=True,
                                errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=True)
        try:
            out, err = proc.communicate(timeout=COMMAND_TIMEOUT)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)  # the whole group: what bash started has to end too
            proc.communicate()
            return 124, f"no end after {COMMAND_TIMEOUT} s"
        return proc.returncode, (out + err).strip()

    # -- the section's commands

    def capture(self, out):
        """Run Capture into the folder `out`; an error text, or None."""
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        if not self.sec.get("capture"):
            return None
        code, text = self.sh(self.sec["capture"], LOOP_OUT=out)
        if code:
            return f"Capture exit {code}: {one_line(text)[-200:]}"
        files = [f for _, fs in items_of(out) for _, f in fs]
        if self.mode == "judge":
            if not files:
                return "Capture wrote no file into $LOOP_OUT"
            for f in files:
                bad = unreadable(f)
                if bad:
                    return bad
        return None

    def metric(self):
        """(score, error): the last number Metric prints, negated when higher is better."""
        code, text = self.sh(self.sec["metric"])
        found = re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text.splitlines()[-1] if text else "")
        if code or not found:
            return None, f"Metric exit {code} printed no number: {one_line(text)[-120:]}"
        v = float(found[-1])
        return (-v if self.sec["direction"] == "higher" else v), None

    def hashes(self):
        if self.mode == "number":
            return {"prompt": "-", "filter": "-"}
        h = {"prompt": file_hash(self.prompt), "filter": file_hash(self.filter)}
        if self.sec["person_hash"]:  # absent without such lines, so a loop started before them reads as unchanged
            h["person"] = self.sec["person_hash"]
        return h

    def need_check(self, who):
        c = load(self.checked)
        if not c or c.get("mode") != self.mode:
            raise Stop(f"{who}: run check first (plans/loop/ has no clean check)")
        h = self.hashes()
        if self.mode == "judge" and {k: c.get(k) for k in ("prompt", "filter")} != {k: h[k] for k in ("prompt", "filter")}:
            raise Stop(f"{who}: the prompts changed since the clean check: run check first, then baseline")
        if self.mode == "judge" and c.get("person") != h.get("person"):
            raise Stop(f"{who}: the Rejected: and Accepted: lines changed since the clean check: run check first, "
                       "then baseline")

    def state(self, who):
        st = load(self.state_path)
        if not st:
            raise Stop(f"{who}: run baseline first")
        return st

    def left(self, st):
        return self.sec["limit"] - (time.time() - st["start"])

    # -- the table

    def rows(self):
        if not os.path.exists(self.tsv):
            return []
        lines = open(self.tsv, encoding="utf-8").read().splitlines()
        return [dict(zip(COLS, line.split("\t"))) for line in lines[1:] if line.strip()]

    def add_row(self, **row):
        os.makedirs(self.dir, exist_ok=True)
        new = not os.path.exists(self.tsv)
        with open(self.tsv, "a", encoding="utf-8") as f:
            if new:
                f.write("\t".join(COLS) + "\n")
            f.write("\t".join(one_line(str(row.get(c, ""))) for c in COLS) + "\n")


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def file_hash(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def text_hash(text):
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def unreadable(path):
    """Why a judge cannot be sent this file, or None: pictures go as pictures, everything else as text."""
    if os.path.splitext(path)[1].lower() in IMAGES:
        return None
    try:
        open(path, encoding="utf-8").read()
    except UnicodeDecodeError:
        return (f"{os.path.basename(path)} is neither a picture ({', '.join(sorted(IMAGES))}) nor text: "
                "a judge cannot read it")
    return None


def items_of(path):
    """What is judged, piece by piece: [(piece name, [(file label, path)])]. A file is one piece; in a folder
    the files at the top are one piece and every subfolder is a piece of its own."""
    if os.path.isfile(path):
        return [("", [(os.path.basename(path), path)])]
    names = sorted(n for n in os.listdir(path) if not n.startswith("."))
    top = [(n, os.path.join(path, n)) for n in names if os.path.isfile(os.path.join(path, n))]
    out = [("", top)] if top else []
    for n in names:
        d = os.path.join(path, n)
        if not os.path.isdir(d):
            continue
        files = []
        for base, dirs, fs in os.walk(d):
            dirs.sort()
            files += [(os.path.relpath(os.path.join(base, f), d), os.path.join(base, f))
                      for f in sorted(fs) if not f.startswith(".")]
        if files:
            out.append((n, files))
    return out


# ---- a judge's messages and replies --------------------------------------------------------------------------

def sections(path):
    """A prompt file's `=== NAME` sections."""
    out, name = {}, None
    for line in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"=== (.+)$", line)
        if m:
            name = m.group(1).strip()
            out[name] = []
        elif name:
            out[name].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def text_block(text):
    return {"type": "text", "text": text}


def file_blocks(files):
    import base64
    out = []
    for label, path in files:
        kind = IMAGES.get(os.path.splitext(path)[1].lower())
        if kind:
            data = base64.b64encode(open(path, "rb").read()).decode()
            out.append(text_block(f"{label}:"))
            out.append({"type": "image", "source": {"type": "base64", "media_type": kind, "data": data}})
        else:
            body = open(path, encoding="utf-8", errors="replace").read()[:TEXT_LIMIT]
            out.append(text_block(f"{label}:\n{body}"))
    return out


def message(content):
    return json.dumps({"type": "user", "message": {"role": "user", "content": content}})


def fields(reply):
    """{KEY: [values]} for the OVERALL, FAULT and CLAIM n lines of a reply."""
    out = {}
    for line in reply.splitlines():
        line = line.strip().lstrip("-*>• ").strip("`*").strip()
        m = re.match(r"(OVERALL|FAULT|CLAIM\s*\d+)\s*[=:]\s*(.*)$", line, re.I)
        if m:
            key = re.sub(r"\s+", " ", m.group(1).upper())
            out.setdefault(key, []).append(m.group(2).strip().strip("`*").strip())
    return out


def parse_item(reply):
    """OVERALL plus zero or more faults; no fault is a valid reply. A text is why the reply cannot be read."""
    got = fields(reply)
    if "OVERALL" not in got or not got["OVERALL"][0]:
        return "the OVERALL line is missing"
    out = []
    for f in got.get("FAULT", []):
        bits = [b.strip() for b in f.split("|")]
        if len(bits) < 5:
            return ("a FAULT line has fewer than five fields (wanted | shown instead | part | major or minor | "
                    f"confidence): {f[:80]!r}")
        sev = re.match(r"[a-z]*", bits[-2].lower().strip("*`[]<> ")).group(0)
        conf = re.search(r"[1-5]", bits[-1])
        if sev not in ("major", "minor"):
            return f"a FAULT line rates {bits[-2]!r}, not major or minor"
        if not conf:
            return f"a FAULT line's confidence is {bits[-1]!r}, not 1 to 5"
        if not bits[-3]:
            return "a FAULT line names no part"
        out.append({"wanted": " | ".join(bits[:-4]), "shown": bits[-4], "part": bits[-3], "sev": sev,
                    "conf": int(conf.group(0))})
    return {"overall": got["OVERALL"][0], "faults": out}


def parse_claims(reply, n):
    got = fields(reply)
    out = []
    for i in range(1, n + 1):
        vals = got.get(f"CLAIM {i}")
        if not vals:
            return f"the CLAIM {i} line is missing"
        m = re.search(r"\b(CONFIRM|REJECT)(ED|S)?\b\W*$", vals[-1], re.I) or \
            re.match(r"\W*(CONFIRM|REJECT)\b", vals[-1], re.I)
        if not m:
            return f"CLAIM {i} does not end in CONFIRM or REJECT"
        out.append({"confirm": m.group(1).upper() == "CONFIRM", "why": vals[-1][:300]})
    return {"claims": out}


class UsageLimit(RuntimeError):
    """The account's usage limit stopped a session: starting it again cannot help."""


def converse(who, cwd, turns, retry, jd, attempt, rec):
    """One session, one conversation: each turn (tag, content, check) is sent after the last is answered, and
    a reply that cannot be read is asked for once more. Returns the records; what the session cost goes on
    rec["cost"], also when it dies."""
    import threading
    os.makedirs(cwd, exist_ok=True)
    os.makedirs(jd, exist_ok=True)
    events = open(os.path.join(jd, f"events-{attempt}.jsonl"), "w", encoding="utf-8")
    err = open(os.path.join(jd, f"stderr-{attempt}.txt"), "w", encoding="utf-8")
    try:
        proc = subprocess.Popen(CLAUDE, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err,
                                text=True, bufsize=1)
    except OSError as e:
        events.close()
        err.close()
        raise RuntimeError(f"claude could not be started: {e}") from e
    recs, cost, timer = [], 0.0, None

    def say(msg, tag):
        nonlocal cost, timer
        timer = threading.Timer(STEP_TIMEOUT, proc.kill)
        timer.start()
        try:
            proc.stdin.write(msg + "\n")
            proc.stdin.flush()
        except OSError as e:
            raise RuntimeError(f"{who} ended before {tag}") from e
        while True:
            line = proc.stdout.readline()
            if not line:
                raise RuntimeError(f"{who} ended before answering {tag}")
            events.write(line)
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(ev, dict) and ev.get("type") == "result":
                timer.cancel()
                cost = ev.get("total_cost_usd") or cost
                if ev.get("is_error"):
                    why = f"{ev.get('terminal_reason') or ev.get('subtype')}: {one_line(ev.get('result') or '')[:120]}"
                    if re.search(r"hit your .*limit|usage limit", ev.get("result") or "", re.I):
                        raise UsageLimit(f"{who} stopped at {tag}: {why}")
                    raise RuntimeError(f"{who} error at {tag}: {why}")
                reply = ev.get("result") or ""
                with open(os.path.join(jd, f"reply-{attempt}-{tag}.txt"), "w", encoding="utf-8") as f:
                    f.write(reply)
                return reply

    try:
        for tag, content, check in turns:
            got = check(say(message(content), tag))
            if isinstance(got, str):
                why = got
                got = check(say(message([text_block(retry.replace("{WHY}", why))]), tag + "-retry"))
                if isinstance(got, str):
                    recs.append({"name": tag, "error": f"{why}; again: {got}"})
                    break
            got["name"] = tag
            recs.append(got)
        proc.stdin.close()
        try:
            proc.wait(timeout=120)
        except subprocess.TimeoutExpired:
            proc.kill()
    finally:
        if timer:
            timer.cancel()
        if proc.poll() is None:
            proc.kill()
        events.close()
        err.close()
        rec["cost"] += cost
    return recs


def launch(who, cwd, turns, retry, jd):
    """A conversation started at most twice: {launches, cost, turns, error}."""
    rec = {"launches": 0, "cost": 0.0, "turns": [], "error": None}
    for attempt in (1, 2):
        rec["launches"] += 1
        try:
            recs = converse(who, cwd, turns, retry, jd, attempt, rec)
        except UsageLimit as e:
            rec["error"] = f"usage limit: {e}"
            return rec
        except Exception as e:  # noqa: BLE001 - a dead session is recorded and started once more
            rec["error"] = f"attempt {attempt}: {e}"
            continue
        rec["turns"] = recs
        bad = [r for r in recs if "error" in r]
        rec["error"] = f"{bad[0]['name']}: {bad[0]['error']}" if bad else None
        if len(recs) != len(turns) and not bad:
            rec["error"] = "fewer replies than turns"
        return rec
    return rec


def opening(texts, wanted, refs, people=()):
    """What every conversation starts with: the description, then the references or the line that there are none,
    then what the person judged (`people`, from person_blocks)."""
    out = [text_block(texts["INTRO"].replace("{WANTED}", wanted))]
    if refs:
        return out + [text_block(texts["REFERENCES"])] + file_blocks(refs) + list(people)
    return out + [text_block(texts["NO REFERENCES"])] + list(people)


def person_anchor(loop, p):
    """The copy of a person's item under plans/loop/anchors/ (a file or a folder), or None."""
    want = f"{p['kind']}-person-{p['n']}"
    if os.path.isdir(loop.anchors_dir):
        for n in sorted(os.listdir(loop.anchors_dir)):
            if n == want or os.path.splitext(n)[0] == want:
                return os.path.join(loop.anchors_dir, n)
    return None


def person_blocks(loop, texts, own=None):
    """The `Rejected:` and `Accepted:` items for a first turn: each with its label, its files and the person's
    words, word for word. `own` is the number of the item being judged itself, which is left out, because a judge
    told the verdict on the set in front of it only repeats it."""
    out = []
    for p in loop.sec["person"]:
        if p["n"] == own and not p["listed"]:
            continue
        label = f"{p['word']} example {p['n']}"
        head = f"{label.capitalize()}. The owner's words about it: \"{p['words']}\""
        if p["listed"]:
            out.append(text_block(f"{head}\nIts files are in the reference material above: {', '.join(p['refs'])}."))
            continue
        at = person_anchor(loop, p)
        files = [(f"{label}{named(name)}: {f}", path) for name, fs in (items_of(at) if at else []) for f, path in fs]
        if at and os.path.isfile(at):  # a file keeps the name the person knew it by, not the anchor's
            files = [(f"{label}: {os.path.basename(p['full'])}", at)]
        out.append(text_block(f"{head}\nIts files follow." if files else head))
        out += file_blocks(files)
    own_text = PERSON_TEXT["filter" if "CLAIMS" in texts else "judge"]  # the second pass's prompt has CLAIMS
    return [text_block(texts.get("PERSON") or own_text)] + out if out else []


def named(name):
    return f", {name}" if name else ""


def judge(j, items, refs, wanted, texts, jd, people=()):
    """Judge j: one turn per piece of the set."""
    turns = []
    for i, (name, files) in enumerate(items, 1):
        text = texts["ITEM"].replace("{I}", str(i)).replace("{K}", str(len(items))).replace("{NAME}", named(name))
        content = (opening(texts, wanted, refs, people) if i == 1 else []) + [text_block(text)] + file_blocks(files)
        turns.append((f"piece-{i}", content, parse_item))
    rec = launch(f"judge {j}", os.path.join(JUDGE_HOME, f"j{j}"), turns, texts["RETRY"], jd)
    rec["judge"] = j
    return rec


def second_pass(recs, items, refs, wanted, texts, out, rng, people=()):
    """One fresh conversation sees every claimed major of the set beside the files and answers CONFIRM or
    REJECT; sets `confirmed` on each major. Returns its record."""
    turns, slots = [], []
    for i, (name, files) in enumerate(items, 1):
        claims = [f for r in recs for t in r["turns"] if t["name"] == f"piece-{i}"
                  for f in t["faults"] if f["sev"] == "major"]
        if not claims:
            continue
        rng.shuffle(claims)  # no claim's place says which judge made it
        lines = "\n".join(f"{n}. {one_line(f['part'])}: {one_line(f['wanted'])} / {one_line(f['shown'])}"
                          for n, f in enumerate(claims, 1))
        text = texts["CLAIMS"].replace("{NAME}", named(name)).replace("{CLAIMS}", lines)
        content = ([] if turns else opening(texts, wanted, refs, people)) + [text_block(text)] + file_blocks(files)
        turns.append((f"piece-{i}", content, lambda r, n=len(claims): parse_claims(r, n)))
        slots.append(claims)
    if not turns:
        return {"launches": 0, "cost": 0.0, "turns": [], "error": None}
    rec = launch("second pass", os.path.join(JUDGE_HOME, "f"), turns, texts["RETRY"], os.path.join(out, "filter"))
    if not rec["error"]:
        for claims, t in zip(slots, rec["turns"]):
            for f, c in zip(claims, t["claims"]):
                f["confirmed"] = c["confirm"]
                f["filter"] = c["why"]
    return rec


def confirmed(rec):
    """[(piece number, fault)] for one judge's confirmed majors."""
    return [(int(t["name"].split("-")[1]), f) for t in rec["turns"] if "faults" in t
            for f in t["faults"] if f["sev"] == "major" and f.get("confirmed")]


def judge_sets(loop, sets, own=None):
    """Three fresh judges and one second pass on each set [(items, out folder)], all from one pool of AT_ONCE.
    Returns one result per set and writes each as result.json; a set judged without error earlier is read back.
    `own` maps a set's place to the number of the person's item that set is (see person_blocks)."""
    own = own or {}
    import random
    from concurrent.futures import ThreadPoolExecutor
    texts, ftexts = sections(loop.prompt), sections(loop.filter)
    wanted, refs, hashes = loop.sec["wanted"], loop.sec["refs"], loop.hashes()
    rng = random.SystemRandom()
    done = {}
    for si, (_, out) in enumerate(sets):
        old = load(os.path.join(out, "result.json"))
        if old and not old["error"] and old["hashes"] == hashes:
            done[si] = old
    tasks = [(si, j) for si in range(len(sets)) if si not in done for j in range(1, JUDGES + 1)]
    with ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
        recs = list(pool.map(lambda t: judge(t[1], sets[t[0]][0], refs, wanted, texts,
                                             os.path.join(sets[t[0]][1], f"judge-{t[1]}"),
                                             person_blocks(loop, texts, own.get(t[0]))), tasks))
        by_set = {si: [r for t, r in zip(tasks, recs) if t[0] == si] for si in range(len(sets)) if si not in done}

        def filt(si):
            if any(r["error"] or not r["turns"] for r in by_set[si]):
                return {"launches": 0, "cost": 0.0, "turns": [], "error": None}
            return second_pass(by_set[si], sets[si][0], refs, wanted, ftexts, sets[si][1], rng,
                               person_blocks(loop, ftexts, own.get(si)))
        filters = dict(zip(by_set, pool.map(filt, by_set)))
    res = []
    for si, (items, out) in enumerate(sets):
        if si in done:
            res.append(dict(done[si], cost=0.0, launches=0, reused=True))
            continue
        rs, fl = by_set[si], filters[si]
        error = next((f"judge {r['judge']}: {r['error']}" for r in rs if r["error"] or not r["turns"]), None)
        error = error or (f"second pass: {fl['error']}" if fl["error"] else None)
        d = {"error": error, "hashes": hashes, "judges": rs, "filter": fl, "pieces": [n for n, _ in items],
             "cost": round(sum(r["cost"] for r in rs) + fl["cost"], 4),
             "launches": sum(r["launches"] for r in rs) + fl["launches"], "time": now_et()}
        if not error:
            d["marks"] = ["FAIL" if confirmed(r) else "PASS" for r in rs]
            d["score"] = sum(len(confirmed(r)) for r in rs)
            d["claimed"] = sum(1 for r in rs for t in r["turns"] for f in t["faults"] if f["sev"] == "major")
        save(os.path.join(out, "result.json"), d)
        res.append(d)
    return res


def fault_lines(d):
    """A judged set's confirmed majors and overall sentences as markdown lines, piece by piece."""
    out = []
    for i, name in enumerate(d["pieces"], 1):
        rows = [(r["judge"], f) for r in d["judges"] for p, f in confirmed(r) if p == i]
        overall = [(r["judge"], t["overall"]) for r in d["judges"] for t in r["turns"] if t["name"] == f"piece-{i}"]
        out.append(f"## {name or 'the result'}: {len(rows)} confirmed major(s)")
        out += [f"- judge {j}, {one_line(f['part'])}: wanted {one_line(f['wanted'])}; shown instead "
                f"{one_line(f['shown'])} (confidence {f['conf']})" for j, f in rows]
        out += [f"- judge {j} on the whole: {one_line(o)}" for j, o in overall]
    return out


# ---- anchors ---------------------------------------------------------------------------------------------------

def anchors(loop):
    """[(name, "wrong" or "ref", items)] from plans/loop/anchors/."""
    out = []
    if os.path.isdir(loop.anchors_dir):
        for n in sorted(os.listdir(loop.anchors_dir)):
            m = re.match(r"(wrong|ref)-", n)
            if m:
                full = os.path.join(loop.anchors_dir, n)
                name = n if os.path.isdir(full) else os.path.splitext(n)[0]
                out.append((name, m.group(1), items_of(full)))
    return out


def own_items(found, shift=0):
    """{place of the set: number of the person's item} for the anchors that are a person's (judge_sets' `own`)."""
    return {i + shift: int(m.group(1)) for i, (name, _, _) in enumerate(found)
            if (m := re.match(r"(?:wrong|ref)-person-(\d+)$", name))}


def copy_person(loop):
    """Put every `Rejected:` and `Accepted:` path that is no reference into plans/loop/anchors/ as
    wrong-person-<n> or ref-person-<n>, and take away such copies of lines that are gone."""
    for p in loop.sec["person"]:
        if not os.path.exists(p["full"]):
            raise Stop(f"check: missing: {p['path']}", 2)
    if os.path.isdir(loop.anchors_dir):
        for n in os.listdir(loop.anchors_dir):
            if re.match(r"(wrong|ref)-person-\d+(\.[^.]*)?$", n):
                full = os.path.join(loop.anchors_dir, n)
                shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
    for p in loop.sec["person"]:
        if p["listed"]:
            continue
        os.makedirs(loop.anchors_dir, exist_ok=True)
        dst = os.path.join(loop.anchors_dir, f"{p['kind']}-person-{p['n']}")
        if os.path.isdir(p["full"]):
            shutil.copytree(p["full"], dst)
        else:
            shutil.copyfile(p["full"], dst + os.path.splitext(p["full"])[1])


def anchor_misses(found, results):
    """Why the judges cannot be trusted on these anchors: one text per anchor judged wrongly."""
    misses = []
    for (name, kind, _), d in zip(found, results):
        if d["error"]:
            misses.append(f"{name} could not be judged ({d['error']})")
        elif kind == "wrong":
            passed = [str(j) for j, m in enumerate(d["marks"], 1) if m == "PASS"]
            if passed:
                misses.append(f"{name} passed by judge {', '.join(passed)}")
        elif d["score"]:
            misses.append(f"{name} has {d['score']} confirmed major{'s' if d['score'] != 1 else ''}")
    return misses


def next_run(folder, prefix):
    names = os.listdir(folder) if os.path.isdir(folder) else []
    return max([int(m.group(1)) for n in names if (m := re.match(rf"{prefix}-(\d+)$", n))], default=0) + 1


# ---- the subcommands -------------------------------------------------------------------------------------------

def cmd_check(loop):
    if loop.mode == "number":
        score, err = loop.metric()
        if err:
            raise Stop(f"check: {err}")
        printed = num(-score if loop.sec["direction"] == "higher" else score)
        code, _ = loop.sh(loop.sec["guard"])
        if code:
            raise Stop(f"check: the metric prints {printed} but Guard exits {code} on the tree as it is")
        save(loop.checked, {"mode": "number", "time": now_et()})
        return f"check: number mode, the metric prints {printed} and Guard exits 0"
    os.makedirs(loop.dir, exist_ok=True)
    for src, dst in (("judge.txt", loop.prompt), ("filter.txt", loop.filter)):
        if not os.path.exists(dst):
            shutil.copyfile(os.path.join(TEMPLATES, src), dst)
    copy_person(loop)
    found = anchors(loop)
    wrong = [a for a in found if a[1] == "wrong"]
    refs = [a for a in found if a[1] == "ref"]
    if not wrong:
        raise Stop("check: no wrong-* anchor in plans/loop/anchors/ (a damaged first attempt and an off-subject item)")
    for name, _, items in found:
        for _, files in items:
            for _, f in files:
                bad = unreadable(f)
                if bad:
                    raise Stop(f"check: anchor {name}: {bad}")
    k = next_run(os.path.join(loop.dir, "check"), "run")
    results = judge_sets(loop, [(items, os.path.join(loop.dir, "check", f"run-{k}", name)) for name, _, items in found],
                         own_items(found))
    cost = sum(d["cost"] for d in results)
    misses = anchor_misses(found, results)
    with open(os.path.join(loop.dir, "check.tsv"), "a", encoding="utf-8") as f:
        for (name, kind, _), d in zip(found, results):
            f.write("\t".join([str(k), name, kind, " ".join(d.get("marks", ["ERROR"])), str(d.get("score", "")),
                               f"{d['cost']:.2f}", d["time"], d["hashes"]["prompt"], d["hashes"]["filter"]]) + "\n")
    if misses:
        if os.path.exists(loop.checked):
            os.remove(loop.checked)
        raise Stop(f"check: missed: {'; '.join(misses)}: tighten plans/loop/judge_prompt.txt "
                   f"(or filter_prompt.txt) and run check again (${cost:.2f})")
    h = loop.hashes()
    save(loop.checked, dict(h, mode="judge", run=k, time=now_et()))
    return (f"check: clean, every judge failed {len(wrong)} wrong anchor{'s' if len(wrong) != 1 else ''}"
            + (f" and confirmed no major on {len(refs)} reference anchor{'s' if len(refs) != 1 else ''}" if refs
               else " (no reference anchor)" if loop.sec["refs"] else "")
            + f"; prompts frozen at {h['prompt']} and {h['filter']} (${cost:.2f})")


def write_faults(loop, st):
    """plans/loop/faults.md: what the judges confirmed on the kept best, which the next candidates work from."""
    d = load(os.path.join(loop.path(st["kept"]["result"]), "result.json"))
    lines = [f"# Confirmed faults of the kept best {st['kept']['sha']} (score {num(st['kept']['score'])})", ""]
    with open(os.path.join(loop.dir, "faults.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines + (fault_lines(d) if d else [])) + "\n")


def log_faults(loop, label, d):
    """Every confirmed major of a judged set as a row of plans/loop/faults.tsv."""
    path = os.path.join(loop.dir, "faults.tsv")
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8") as f:
        if new:
            f.write("set\tpiece\tjudge\tpart\twanted\tshown\tconfidence\n")
        for r in d["judges"]:
            for p, x in confirmed(r):
                f.write("\t".join([label, d["pieces"][p - 1] or "-", str(r["judge"]), one_line(x["part"]),
                                   one_line(x["wanted"]), one_line(x["shown"]), str(x["conf"])]) + "\n")


def passed_line(st):
    p = st["passed"]
    return f"passed: kept best {p['sha']} score {num(p['score'])} at {p['time']}; nothing is left to run"


def stopped_line(st):
    return f"stopped: time limit, kept best {st['kept']['sha']} score {num(st['kept']['score'])}"


def confirm_pass(loop, st):
    """A kept best that scored 0 is judged once more, and the anchors with it. The pass stands only if it scores
    0 again, every judge fails every wrong anchor and no reference anchor has a confirmed major. Returns the
    clause for the caller's line."""
    found = anchors(loop)
    k = next_run(os.path.join(loop.dir, "confirm"), "run")
    base = os.path.join(loop.dir, "confirm", f"run-{k}")
    kept_items = items_of(loop.path(st["kept"]["out"]))
    sets = [(kept_items, os.path.join(base, "kept"))] + [(items, os.path.join(base, name)) for name, _, items in found]
    results = judge_sets(loop, sets, own_items(found, 1))
    kd, ads = results[0], results[1:]
    st["extra_cost"] = round(st.get("extra_cost", 0) + sum(d["cost"] for d in results), 4)
    if kd["error"]:
        st["pending"] = True
        save(loop.state_path, st)
        raise Stop(f"the kept best scored 0 but its second judging failed ({kd['error']}): run round again")
    misses = anchor_misses(found, ads)
    rec = {"run": k, "round": st["round"] - 1, "sha": st["kept"]["sha"], "score": kd["score"], "time": now_et(),
           "cost": round(sum(d["cost"] for d in results), 4), "misses": misses,
           "anchors": [{"name": name, "kind": kind, "marks": d.get("marks", ["ERROR"]), "score": d.get("score")}
                       for (name, kind, _), d in zip(found, ads)]}
    rec["ok"] = kd["score"] == 0 and not misses
    st.setdefault("confirms", []).append(rec)
    st["pending"] = False
    if rec["ok"]:
        st["passed"] = {"sha": st["kept"]["sha"], "score": 0, "time": rec["time"], "round": rec["round"]}
        return f"PASS: {st['kept']['sha']} scored 0 twice and the anchors held"
    if kd["score"]:
        # the second draw found majors: that is the kept best's score now, and its faults are the next to fix
        st["kept"]["score"] = kd["score"]
        st["kept"]["result"] = loop.rel(os.path.join(base, "kept"))
        log_faults(loop, f"confirm-{k}", kd)
        return f"pass not confirmed: the second judging scored {kd['score']}, which is the kept best's score now"
    # the result held but the judges misjudged an anchor: the prompts are not to be trusted until a check passes
    st["pending"] = True
    if os.path.exists(loop.checked):
        os.remove(loop.checked)
    return (f"pass not confirmed: {'; '.join(misses)}: tighten plans/loop/judge_prompt.txt, run check, "
            "then round to judge the kept best again")


def cmd_baseline(loop):
    loop.need_check("baseline")
    st = load(loop.state_path)
    h = loop.hashes()
    if st and st.get("passed"):
        return passed_line(st)
    if st and (loop.mode == "number" or st["kept"]["hashes"] == h):
        raise Stop(f"baseline: the kept best {st['kept']['sha']} is already scored ({num(st['kept']['score'])})")
    if loop.git("rev-parse", "--is-inside-work-tree", check=False).returncode:
        raise Stop("baseline: the project is not a git repository: run git init and commit the first attempt")
    exclude = os.path.join(loop.git("rev-parse", "--absolute-git-dir"), "info", "exclude")
    listed = open(exclude, encoding="utf-8").read() if os.path.exists(exclude) else ""
    if "plans/loop/" not in listed.split():
        os.makedirs(os.path.dirname(exclude), exist_ok=True)
        with open(exclude, "a", encoding="utf-8") as f:
            f.write("plans/loop/\n")
    if loop.git("status", "--porcelain", "--", ".", ":(exclude)plans"):
        raise Stop("baseline: uncommitted changes: commit the kept best first")
    sha, start = loop.head(), time.time()
    rescore = bool(st)
    rel = f"rescore-{next_run(loop.dir, 'rescore')}/kept" if rescore else "round-0/kept"
    out = loop.path(rel)
    err = loop.capture(os.path.join(out, "out"))
    if err:
        raise Stop(f"baseline: {err}")
    cost = 0.0
    if loop.mode == "number":
        score, err = loop.metric()
        if err:
            raise Stop(f"baseline: {err}")
    else:
        [d] = judge_sets(loop, [(items_of(os.path.join(out, "out")), out)])
        if d["error"]:
            raise Stop(f"baseline: not judged: {d['error']}: run baseline again")
        score, cost = d["score"], d["cost"]
        log_faults(loop, "0.kept" if not rescore else rel.split("/")[0], d)
    n = st["round"] - 1 if rescore else 0
    loop.add_row(round=n, cand="kept", commit=sha, score=num(score), verdict="keep", cost=f"{cost:.2f}",
                 time=now_et(), prompt=h["prompt"], filter=h["filter"],
                 fault="the kept best scored again under changed prompts" if rescore else "the first attempt",
                 change="-", dir=rel)
    if not rescore:
        st = {"start": start, "start_et": now_et(), "home": loop.git("rev-parse", "--abbrev-ref", "HEAD"),
              "round": 1, "cands": {}, "mode": loop.mode, "ends": {"0": time.time()}}
    st["kept"] = {"sha": sha, "score": score, "out": f"{rel}/out", "result": rel, "hashes": h}
    st["pending"] = False
    line = f"baseline: {sha} score {num(score)}"
    if loop.mode == "number":
        if score <= loop.sec["goal"]:
            st["passed"] = {"sha": sha, "score": score, "time": now_et(), "round": n}
            line += f"; PASS: the target {loop.sec['target']} is met"
    else:
        if score == 0:
            line += "; " + confirm_pass(loop, st)
        write_faults(loop, st)
        if not st.get("passed"):
            line += "; faults in plans/loop/faults.md"
    save(loop.state_path, st)
    return line


def ready(loop, who):
    """The state for cand and round once the check, the prompts and the kept best's score agree; or the line
    that ends the call (passed, or stopped at the time limit)."""
    st = loop.state(who)
    if st.get("passed"):
        return st, passed_line(st)
    if loop.left(st) <= 0:
        return st, stopped_line(st)
    loop.need_check(who)
    if st["kept"]["hashes"] != loop.hashes():
        raise Stop(f"{who}: the kept best was scored under other prompts: run baseline to score it again")
    return st, None


def cmd_cand(loop, k, fault, change):
    st, end = ready(loop, "cand")
    if end:
        return end
    n = st["round"]
    if st.get("pending"):
        raise Stop("cand: the kept best scored 0 and waits for its second judging: run round")
    if str(k) in st["cands"]:
        raise Stop(f"cand: round {n} already has candidate {k}")
    if loop.git("rev-parse", "--abbrev-ref", "HEAD") != st["home"]:
        raise Stop(f"cand: candidates are built on {st['home']}, from the kept best")
    branch = f"loop/r{n}-c{k}"
    rel = f"round-{n}/cand-{k}"
    score = None
    loop.git("checkout", "-q", "-B", branch)
    try:
        loop.git("add", "-A")
        loop.git("commit", "--allow-empty", "-q", "-m", f"Loop round {n} candidate {k}: {one_line(change)[:200]}")
    except Stop:
        loop.git("checkout", "-q", st["home"])  # without -f: the work that was not committed comes along
        raise
    try:
        sha = loop.head()
        err = loop.capture(os.path.join(loop.path(rel), "out"))
        if not err and loop.mode == "number":
            score, err = loop.metric()
    finally:
        loop.git("checkout", "-q", "-f", st["home"])
    st["cands"][str(k)] = {"sha": sha, "branch": branch, "fault": fault, "change": change, "crash": err,
                           "dir": rel, "score": score}
    save(loop.state_path, st)
    if err:
        return f"round {n} candidate {k}: {sha} on {branch}; CRASH: {err}"
    files = sum(len(fs) for _, fs in items_of(os.path.join(loop.path(rel), "out")))
    return (f"round {n} candidate {k}: {sha} on {branch}; "
            + (f"metric score {num(score)}" if loop.mode == "number" else f"captured {files} file(s) in plans/loop/{rel}/out"))


def cmd_round(loop):
    st, end = ready(loop, "round")
    if end:
        return end
    n, kept = st["round"], st["kept"]
    if st.get("pending") and not st["cands"]:
        clause = confirm_pass(loop, st)
        write_faults(loop, st)
        save(loop.state_path, st)
        return f"round {n - 1}: {clause}"
    ks = sorted(st["cands"], key=int)
    if len(ks) != CANDS:
        raise Stop(f"round: round {n} has {len(ks)} of {CANDS} candidates: build the rest with cand")
    live = [k for k in ks if not st["cands"][k]["crash"]]
    results = {}
    if loop.mode == "judge":
        sets = [(items_of(os.path.join(loop.path(st["cands"][k]["dir"]), "out")), loop.path(st["cands"][k]["dir"]))
                for k in live]
        results = dict(zip(live, judge_sets(loop, sets))) if sets else {}
        bad = [f"candidate {k}: {d['error']}" for k, d in results.items() if d["error"]]
        if bad:
            raise Stop(f"round {n}: not judged: {'; '.join(bad)[:400]}: run round again (judged sets are kept)")
        for k, d in results.items():
            st["cands"][k]["score"] = d["score"]
            if not d.get("reused"):
                log_faults(loop, f"{n}.{k}", d)
    scored = sorted(live, key=lambda k: (st["cands"][k]["score"], int(k)))
    low = scored[0] if scored else None
    best, why = None, f"no candidate beat the kept best {kept['sha']} score {num(kept['score'])}; all discarded"
    if low and st["cands"][low]["score"] < kept["score"]:
        c = st["cands"][low]
        loop.git("checkout", "-q", "-f", c["branch"])
        try:
            code, _ = loop.sh(loop.sec["guard"])
        finally:
            loop.git("checkout", "-q", "-f", st["home"])
        if code:
            why = (f"candidate {low} scored {num(c['score'])}, below the kept best's {num(kept['score'])}, but the "
                   f"guard failed (exit {code}); all discarded, git stays on {kept['sha']}")
        else:
            r = loop.git("merge", "--ff-only", "-q", c["branch"], check=False)
            if r.returncode:
                raise Stop(f"round {n}: could not move {st['home']} to {c['branch']}: {one_line(r.stderr)[-160:]}")
            best = low
    h = loop.hashes()
    for k in ks:
        c, d = st["cands"][k], results.get(k, {})
        loop.add_row(round=n, cand=k, commit=c["sha"], score="crash" if c["crash"] else num(c["score"]),
                     verdict="keep" if k == best else "discard", cost=f"{d.get('cost', 0.0):.2f}",
                     time=d.get("time") or now_et(), prompt=h["prompt"], filter=h["filter"],
                     fault=c["fault"] + (f" [crash: {c['crash']}]" if c["crash"] else ""), change=c["change"],
                     dir=c["dir"])
    line = f"round {n}: {why}"
    if best:
        c = st["cands"][best]
        line = f"round {n}: kept candidate {best} {c['sha']} score {num(c['score'])} (was {num(kept['score'])})"
        st["kept"] = {"sha": c["sha"], "score": c["score"], "out": f"{c['dir']}/out", "result": c["dir"], "hashes": h}
    st["round"], st["cands"] = n + 1, {}
    st.setdefault("ends", {})[str(n)] = time.time()
    save(loop.state_path, st)
    if loop.mode == "number":
        if best and st["kept"]["score"] <= loop.sec["goal"]:
            st["passed"] = {"sha": st["kept"]["sha"], "score": st["kept"]["score"], "time": now_et(), "round": n}
            line += f"; PASS: the target {loop.sec['target']} is met"
    else:
        if best and st["kept"]["score"] == 0:
            try:
                line += "; " + confirm_pass(loop, st)
            except Stop as e:
                raise Stop(f"{line}; {e.line}", e.code) from e
        write_faults(loop, st)
        if not st.get("passed"):
            line += "; faults in plans/loop/faults.md"
    save(loop.state_path, st)
    return line


def cmd_history(loop):
    rows = loop.rows()
    if not rows:
        raise Stop("history: no scored row yet: run baseline")

    def key(r):
        try:
            return float(r["score"])
        except ValueError:
            return float("inf")
    head = "| round.cand | commit | score | verdict | fault worked on | change |\n|---|---|---|---|---|---|"

    def line(r):
        return (f"| {r['round']}.{r['cand']} | {r['commit']} | {r['score']} | {r['verdict']} | "
                f"{r['fault'].replace('|', '/')} | {r['change'].replace('|', '/')} |")
    best = sorted(rows, key=key, reverse=True)[-20:]
    with open(os.path.join(loop.dir, "history.md"), "w", encoding="utf-8") as f:
        f.write(f"# Scored history\n\nLower is better. A change in a discard row did not help: try another.\n\n"
                f"## The {len(best)} best rows, best last\n\n{head}\n" + "\n".join(line(r) for r in best)
                + f"\n\n## Every row, in order\n\n{head}\n" + "\n".join(line(r) for r in rows) + "\n")
    top = best[-1]
    return (f"history: {len(rows)} rows, best {top['round']}.{top['cand']} {top['commit']} score {top['score']}; "
            "plans/loop/history.md")


def cmd_status(loop):
    st = loop.state("status")
    used, limit = (time.time() - st["start"]) / 3600, loop.sec["limit"] / 3600
    if st.get("passed"):
        what = "passed"
    elif loop.left(st) <= 0:
        what = "stopped at the time limit"
    elif st.get("pending"):
        what = "waits for the second judging of a 0"
    else:
        what = "running"
    built = ", ".join(f"{k} {c['sha']}" for k, c in sorted(st["cands"].items())) or "none"
    mine = [p for p in loop.sec["person"] if not p["listed"]]
    return (f"round {st['round']}, {what}; kept best {st['kept']['sha']} score {num(st['kept']['score'])}; "
            f"started {st['start_et']}, {used:.2f} h used of {limit:.2f} h; candidates built: {built}"
            f"; person anchors: {sum(1 for p in mine if p['kind'] == 'wrong')} rejected, "
            f"{sum(1 for p in mine if p['kind'] == 'ref')} accepted")


# ---- the page --------------------------------------------------------------------------------------------------

CSS = """
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#f6f5f1;color:#1c1b19}
main{max-width:1180px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:26px;margin:0 0 4px} h2{font-size:21px;margin:40px 0 8px;padding-top:16px;border-top:2px solid #d9d6cc}
h3{font-size:15px;margin:16px 0 6px;color:#5b584f;text-transform:uppercase;letter-spacing:.04em}
.wanted{background:#fff;border-left:4px solid #2f6f5e;padding:10px 14px;margin:12px 0;white-space:pre-wrap}
.sum{color:#5b584f;margin:0 0 4px}
.pair{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}
.pair>div{flex:1 1 420px;min-width:0;background:#fff;border:1px solid #d9d6cc;border-radius:6px;padding:10px}
img{max-width:100%;height:auto;display:block;margin:6px 0;border:1px solid #e6e3da}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#faf9f5;padding:8px;margin:6px 0;font-size:13px;max-height:420px;overflow:auto}
.name{font-size:13px;color:#5b584f}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:#fff;font-size:14px}
th,td{text-align:left;padding:6px 8px;border:1px solid #d9d6cc;vertical-align:top}
th{background:#eceae2}
.keep{color:#1d6b3f;font-weight:600} .discard{color:#8a3324} .pass{color:#1d6b3f;font-weight:700} .fail{color:#8a3324;font-weight:700}
ul{margin:4px 0 0;padding-left:20px}
@media (prefers-color-scheme:dark){body{background:#191917;color:#e9e6dd}.pair>div,table,.wanted{background:#232320}
th{background:#2d2d29}th,td,.pair>div,img{border-color:#3b3a35}pre{background:#1e1e1b}.sum,.name,h3{color:#a8a497}
h2{border-color:#3b3a35}.keep,.pass{color:#6fcf97}.discard,.fail{color:#f0907c}}
"""


def esc(x):
    import html
    return html.escape(str(x))


def show_files(loop, files):
    """Files as the page shows them: a picture built in as a data: URI, so the page alone still shows it;
    anything else as its text."""
    import base64
    out = []
    for label, path in files:
        out.append(f'<div class="name">{esc(label)}</div>')
        kind = IMAGES.get(os.path.splitext(path)[1].lower())
        if kind:
            try:
                data = base64.b64encode(open(path, "rb").read()).decode()
                out.append(f'<img src="data:{kind};base64,{data}" alt="{esc(label)}">')
            except OSError:
                out.append("<pre>(file is gone)</pre>")
        else:
            try:
                body = open(path, encoding="utf-8", errors="replace").read()[:20000]
            except OSError:
                body = "(file is gone)"
            out.append(f"<pre>{esc(body)}</pre>")
    return "".join(out)


def show_result(loop, rel):
    out = os.path.join(loop.path(rel), "out")
    if not os.path.isdir(out):
        return "<p>(nothing captured)</p>"
    parts = []
    for name, files in items_of(out):
        parts.append((f'<div class="name"><b>{esc(name)}</b></div>' if name else "") + show_files(loop, files))
    return "".join(parts) or "<p>(nothing captured)</p>"


def show_faults(loop, rel):
    d = load(os.path.join(loop.path(rel), "result.json"))
    if not d or d.get("error"):
        return ""
    items = []
    for i, name in enumerate(d["pieces"], 1):
        for r in d["judges"]:
            for p, f in confirmed(r):
                if p == i:
                    items.append(f"<li>{esc(name + ': ' if name else '')}<b>{esc(one_line(f['part']))}</b>, judge "
                                 f"{r['judge']}: wanted {esc(one_line(f['wanted']))}; shown instead "
                                 f"{esc(one_line(f['shown']))}</li>")
    if not items:
        return "<h3>Confirmed faults</h3><p>None: no judge's major was confirmed.</p>"
    return f"<h3>Confirmed faults ({len(items)})</h3><ul>{''.join(items)}</ul>"


def cmd_page(loop):
    st = loop.state("page")
    rows = loop.rows()
    judge_mode = loop.mode == "judge"
    rounds = sorted({int(r["round"]) for r in rows})
    total = sum(float(r["cost"] or 0) for r in rows) + st.get("extra_cost", 0)
    used = (max(st.get("ends", {}).values() or [st["start"]]) - st["start"]) / 3600
    if st.get("passed"):
        state = f'<span class="pass">Passed</span> at {esc(st["passed"]["time"])}'
    elif loop.left(st) <= 0:
        state = '<span class="fail">Stopped at the time limit</span>'
    else:
        state = "Running"
    refs = show_files(loop, loop.sec["refs"]) if loop.sec["refs"] else ""
    out = [f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,"
           f"initial-scale=1'><title>Judged loop</title><style>{CSS}</style><main>",
           "<h1>Judged loop, round by round</h1>",
           f'<p class="sum">{state}. Kept best {esc(st["kept"]["sha"])}, score {esc(num(st["kept"]["score"]))} '
           f'(lower is better{", 0 passes" if judge_mode else ", target " + esc(loop.sec["target"])}). '
           f'{len([n for n in rounds if n > 0])} round(s), {len([r for r in rows if r["cand"] != "kept"])} candidates, '
           f'${total:.2f}, {used:.1f} h of {loop.sec["limit"] / 3600:.1f} h.</p>']
    if loop.sec.get("wanted"):
        out.append(f'<h3>Wanted</h3><div class="wanted">{esc(loop.sec["wanted"])}</div>')
    kept_rel, prev_end = None, st["start"]
    for n in rounds:
        mine = [r for r in rows if int(r["round"]) == n]
        cands = [r for r in mine if r["cand"] != "kept"]
        for r in mine:
            if r["verdict"] == "keep":
                kept_rel, kept_row = r["dir"], r
        cost = sum(float(r["cost"] or 0) for r in mine)
        cost += sum(c["cost"] for c in st.get("confirms", []) if c["round"] == n)
        end = st.get("ends", {}).get(str(n))
        took = f", {max(0, (end - prev_end)) / 60:.0f} min" if end else ""
        prev_end = end or prev_end
        when = mine[-1]["time"]
        if n == 0:
            out.append(f"<h2>Start: the first attempt</h2><p class='sum'>Score {esc(kept_row['score'])}, "
                       f"${cost:.2f}{took}, judged {esc(when)}.</p>")
        else:
            won = next((r for r in cands if r["verdict"] == "keep"), None)
            head = (f"candidate {esc(won['cand'])} kept, score {esc(won['score'])}" if won
                    else f"nothing kept, the best stays at {esc(kept_row['score'])}")
            out.append(f"<h2>Round {n}: {head}</h2><p class='sum'>{len(cands)} candidates, ${cost:.2f}{took}, "
                       f"judged {esc(when)}.</p>")
        left = f"<div><h3>Kept result after this round ({esc(kept_row['commit'])})</h3>{show_result(loop, kept_rel)}</div>"
        right = f"<div><h3>References</h3>{refs}</div>" if refs else ""
        out.append(f'<div class="pair">{left}{right}</div>')
        if judge_mode:
            out.append(show_faults(loop, kept_rel))
        if cands:
            out.append("<h3>Candidates</h3><div class='scroll'><table><tr><th>#</th><th>Commit</th><th>Score</th>"
                       "<th>Verdict</th><th>Fault worked on</th><th>Change</th><th>Cost</th><th>Result</th></tr>")
            for r in cands:
                word = "kept" if r["verdict"] == "keep" else "discarded"
                out.append(f"<tr><td>{esc(r['cand'])}</td><td>{esc(r['commit'])}</td><td>{esc(r['score'])}</td>"
                           f"<td class='{esc(r['verdict'])}'>{word}</td><td>{esc(r['fault'])}</td>"
                           f"<td>{esc(r['change'])}</td><td>${esc(r['cost'])}</td>"
                           f"<td><a href='{esc(r['dir'])}/out/'>files</a></td></tr>")
            out.append("</table></div>")
        for c in st.get("confirms", []):
            if c["round"] != n:
                continue
            verdict = ('<span class="pass">the pass stands</span>' if c["ok"]
                       else '<span class="fail">the pass does not stand</span>')
            out.append(f"<h3>Second judging at the pass, {esc(c['time'])}</h3><p class='sum'>The kept result scored "
                       f"{esc(c['score'])} when judged again; {verdict}. ${c['cost']:.2f}.</p>")
            if c["anchors"]:
                out.append("<div class='scroll'><table><tr><th>Anchor</th><th>Kind</th><th>Judges</th>"
                           "<th>Confirmed majors</th><th>As it should be</th></tr>")
                for a in c["anchors"]:
                    good = (all(m == "FAIL" for m in a["marks"]) if a["kind"] == "wrong" else a["score"] == 0)
                    kind = "known wrong: every judge must fail it" if a["kind"] == "wrong" else "reference: no confirmed major"
                    out.append(f"<tr><td>{esc(a['name'])}</td><td>{kind}</td><td>{esc(' '.join(a['marks']))}</td>"
                               f"<td>{esc(a['score'])}</td><td class='{'pass' if good else 'fail'}'>"
                               f"{'yes' if good else 'no'}</td></tr>")
                out.append("</table></div>")
    out.append("</main></html>")
    with open(os.path.join(loop.dir, "page.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return f"page: plans/loop/page.html, {len([n for n in rounds if n > 0])} round(s), ${total:.2f}"


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    loop = Loop()
    try:
        if args == ["check"]:
            line = cmd_check(loop)
        elif args == ["baseline"]:
            line = cmd_baseline(loop)
        elif args[0] == "cand" and len(args) == 4 and args[1] in [str(k) for k in range(1, CANDS + 1)]:
            line = cmd_cand(loop, int(args[1]), args[2], args[3])
        elif args == ["round"]:
            line = cmd_round(loop)
        elif args == ["history"]:
            line = cmd_history(loop)
        elif args == ["status"]:
            line = cmd_status(loop)
        elif args == ["page"]:
            line = cmd_page(loop)
        else:
            raise Stop('usage: judge-loop.py check | baseline | cand <1-3> "<fault>" "<change>" | round | history | '
                       "status | page", 2)
    except Stop as e:
        print(one_line(e.line))
        return e.code
    except Exception as e:  # noqa: BLE001 - every case ends with a line that says what happened
        print(f"error: {type(e).__name__}: {one_line(str(e))[:300]}")
        return 1
    print(one_line(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
