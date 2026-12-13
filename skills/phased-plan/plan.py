#!/usr/bin/env python3
"""plan.py: the mechanical side of a phased plans/PLAN.md, for the planner, worker and evaluator. Stdlib only.

  plan.py check [--plan P]                    the plan's shape: sections, done-checks, requirement numbers and,
                                              with ## Phases, every requirement in one phase, every done-check
                                              served, a checkpoint per phase, research files that exist and each
                                              phase's brief at most 900 words without the Ask. One `FAIL <rule>:
                                              <what>` line per problem, then `plan check: PASS (...)` (exit 0) or
                                              `plan check: FAIL <n>` (exit 1).
  plan.py status [--plan P] [--log L]         one line per phase (to build, passed or failed at <time> ET),
                                              then `next: ...`: the phase to build, a fix, the evaluator for a
                                              phase look or the end, the planner for research that waited or a
                                              replan, or `done`. A plan that fails check: its FAIL lines, exit 1.
  plan.py brief <n> [--plan P] [--log L]      what a worker reads for phase <n>: the whole Ask, What to build,
                                              Done when, Facts, that phase, its requirements and criteria,
                                              Constraints, Amendments, and one line per other phase.
  plan.py record <n> passed|failed <evidence...> [--note TEXT] [--plan P] [--log L]
                                              appends `## Phase <n> (<name>) checkpoint: <result> — <time> ET`,
                                              the evidence, indented, and `note: TEXT` to the log; the next
                                              phase's brief shows the note. Only the phase in hand (or
                                              one already built) can be recorded; otherwise exit 1.

P defaults to plans/PLAN.md; L to CHECKPOINTS.md beside P. Exit 2: no plan, no such phase, bad arguments.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

REQUIRED = ["Ask", "What to build", "Done when", "Facts", "Requirements", "Constraints", "Acceptance criteria"]
SHARED = ["What to build", "Done when", "Facts", "Constraints"]  # every phase brief carries these (and the Ask)
WORD_CAP = 900
REQ_CAP = 40
MAX_PHASES = 8
FIELDS = ["serves", "requirements", "ends with", "checkpoint", "research", "stop for a look"]
TAG = re.compile(r'^\([a-z]+,\s*"[^"]*"\)\s*')
LIST = re.compile(r"^(?:done-checks?\s+)?R?\d+(?:\s*[-–]\s*R?\d+)?(?:\s*(?:,|and)\s*R?\d+(?:\s*[-–]\s*R?\d+)?)*\.?$", re.I)
RANGE = re.compile(r"R?(\d+)(?:\s*[-–]\s*R?(\d+))?")


class Usage(Exception):
    """A usage error: printed, exit 2."""


def utf8_stdio():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", newline="\n")
        except (AttributeError, ValueError):
            pass


def now_et():
    """The time in US Eastern, `YYYY-MM-DD HH:MM ET`. Without tz data (Windows Python), the US daylight-saving rule."""
    utc = dt.datetime.now(dt.timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        t = utc.astimezone(ZoneInfo("America/New_York"))
    except Exception:  # no tz database: second Sunday of March 2:00 to first Sunday of November 2:00 local
        y = utc.year
        mar = dt.datetime(y, 3, 8 + (6 - dt.date(y, 3, 8).weekday()) % 7, 7, tzinfo=dt.timezone.utc)
        nov = dt.datetime(y, 11, 1 + (6 - dt.date(y, 11, 1).weekday()) % 7, 6, tzinfo=dt.timezone.utc)
        t = utc + dt.timedelta(hours=-4 if mar <= utc < nov else -5)
    return t.strftime("%Y-%m-%d %H:%M") + " ET"


def numbers(text):
    """Every number a list like `1-4, 7`, `R1–R3` or `done-check 1, 2` names, in order."""
    out = []
    for a, b in RANGE.findall(text):
        a = int(a)
        b = int(b) if b else a
        out.extend(range(a, b + 1) if b >= a else [a, b])
    return out


def words(text):
    return len(text.split())


class Plan:
    """A PLAN.md cut into its sections, requirements, done-checks, phases and acceptance lines."""

    def __init__(self, path):
        self.path = Path(path)
        self.shown = str(path)
        if not self.path.is_file():
            raise Usage(f"no plan at {self.shown}")
        self.text = self.path.read_text(encoding="utf-8")
        self.title = ""
        self.sections = {}   # name -> body text
        self.order = []
        name, body = None, []
        for line in self.text.splitlines():
            if line.startswith("# ") and not self.title and name is None:
                self.title = line
                continue
            m = re.match(r"^## (.+?)\s*$", line)
            if m:
                if name is not None:
                    self._add(name, body)
                name, body = m.group(1), []
                continue
            if name is not None:
                body.append(line)
        if name is not None:
            self._add(name, body)
        self._parse_done()
        self._parse_requirements()
        self._parse_phases()
        self._parse_acceptance()

    def _add(self, heading, body):
        key = re.split(r"[:(]", heading, maxsplit=1)[0].strip()
        self.sections[key] = "\n".join(body).strip("\n")
        self.order.append(key)

    def sec(self, name):
        return self.sections.get(name, "")

    def _parse_done(self):
        self.done = [int(n) for n in re.findall(r"^(\d+)\.\s", self.sec("Done when"), re.M)]

    def _parse_requirements(self):
        """self.reqs: number -> (text, group header line); self.req_numbers keeps duplicates in order."""
        self.reqs, self.req_numbers, self.groups = {}, [], {}
        self.req_also, self.req_stray = [], []   # "also, built after the above" lines; lines that fit no pattern
        group, cur = None, None
        for line in self.sec("Requirements").splitlines():
            if re.match(r"^\s*also, built after the above\b", line, re.I):
                self.req_also.append(line.strip()); cur = None
                continue
            if re.match(r"^\s*Parts from:", line):
                continue
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = int(m.group(1))
                self.req_numbers.append(cur)
                self.reqs.setdefault(cur, [m.group(2), group])
                continue
            if re.match(r"^[A-Z]\.\s", line):
                group, cur = line, None
                s = re.search(r"serves done-checks?\s+([\d,\s\-–and]+)", line)
                self.groups[group] = numbers(s.group(1)) if s else []
                continue
            if cur is not None and line.startswith((" ", "\t")) and line.strip():
                self.reqs[cur][0] += " " + line.strip()  # a wrapped requirement
                continue
            if line.strip():
                self.req_stray.append(line.strip())
            cur = None

    def _parse_phases(self):
        """self.phases: list of dicts in file order (n, name, fields, block text); self.phases_intro."""
        self.phases, self.has_phases = [], "Phases" in self.sections
        cur, intro = None, []
        self.odd_headings = []
        for line in self.sec("Phases").splitlines():
            m = re.match(r"^### Phase (\d+):\s*(.+?)\s*$", line)
            if line.startswith("### ") and not m:
                self.odd_headings.append(line.strip())
            if m:
                cur = {"n": int(m.group(1)), "name": m.group(2), "fields": {}, "lines": [line], "last": None}
                self.phases.append(cur)
                continue
            if cur is None:
                intro.append(line)
                continue
            cur["lines"].append(line)
            f = re.match(r"^- ([A-Za-z][A-Za-z ]*?):\s*(.*)$", line)
            if f and f.group(1).lower() in FIELDS:
                cur["last"] = f.group(1).lower()
                cur["fields"][cur["last"]] = f.group(2).strip()
            elif cur["last"] and line.startswith((" ", "\t")) and line.strip():
                cur["fields"][cur["last"]] += " " + line.strip()
        self.phases_intro = "\n".join(intro).strip()
        for p in self.phases:
            p["block"] = "\n".join(p["lines"]).strip()
            p["reqs"] = numbers(p["fields"].get("requirements", ""))
            p["serves"] = numbers(p["fields"].get("serves", ""))
            p["look"] = p["fields"].get("stop for a look", "no").strip().lower().rstrip(".") == "yes"
            m = re.match(r"^after phase (\d+)\b[:.]?\s*(.*)$", p["fields"].get("research", ""), re.I)
            p["waits"] = int(m.group(1)) if m else None

    def _parse_acceptance(self):
        """self.criteria: (line, requirement numbers, done-check numbers) per checkbox line."""
        self.criteria = []
        for line in self.sec("Acceptance criteria").splitlines():
            if not re.match(r"^\s*- \[[ xX]\]", line):
                continue
            body = line.split(":", 1)[0] if ":" in line else line
            reqs = []
            for m in re.finditer(r"\bR(\d+)(?:\s*[-–]\s*R?(\d+))?", body):
                a = int(m.group(1))
                b = int(m.group(2)) if m.group(2) else a
                reqs.extend(range(a, b + 1))
            dones = [int(n) for n in re.findall(r"\bDone (\d+)", body)]
            self.criteria.append((line, reqs, dones))

    def phase(self, n):
        for p in self.phases:
            if p["n"] == n:
                return p
        if not self.has_phases:
            raise Usage(f"one piece: {self.shown} has no ## Phases")
        raise Usage(f"no phase {n} in {self.shown}")

    def root(self):
        """The project folder: the plan sits in <root>/plans/."""
        return self.path.resolve().parent.parent

    def phase_criteria(self, p):
        out = []
        for line, reqs, dones in self.criteria:
            if (reqs and set(reqs) & set(p["reqs"])) or (not reqs and set(dones) & set(p["serves"])):
                out.append(line)
        return out

    def phase_amendments(self, p):
        """The Amendments entries that name one of phase p's requirements or done-checks, or name none (they apply to
        every phase). An entry is a top-level `- ` line with the lines indented under it."""
        entries, cur = [], None
        for line in self.sec("Amendments").splitlines():
            if line.startswith("- "):
                cur = [line]
                entries.append(cur)
            elif cur is not None and line.strip():
                cur.append(line)
        out = []
        for e in entries:
            text = "\n".join(e)
            reqs = set()
            for m in re.finditer(r"\bR(\d+)(?:\s*[-–]\s*R?(\d+))?", text):
                a = int(m.group(1))
                reqs.update(range(a, (int(m.group(2)) if m.group(2) else a) + 1))
            dones = {int(n) for n in re.findall(r"\bDone (\d+)", text)}
            if (not reqs and not dones) or reqs & set(p["reqs"]) or dones & set(p["serves"]):
                out.append(text)
        return out

    def phase_req_lines(self, p):
        out, last_group = [], None
        for n in p["reqs"]:
            if n not in self.reqs:
                continue
            text, group = self.reqs[n]
            if group and group != last_group:
                out.append(group)
                last_group = group
            out.append(f"{n}. {text}")
        return out

    def one_piece_words(self):
        return words(self.title) + sum(words(b) for k, b in self.sections.items() if k not in ("Ask", "Amendments"))

    def brief_words(self, p):
        """The words a worker reads for phase p that the planner wrote, the Ask left out (as the planner's cap leaves
        it out). Amendments are left out too: the evaluator adds them mid-build, and a plan they push over the cap
        must still build."""
        n = sum(words(self.sec(s)) for s in SHARED) + words(p["block"]) + words(self.phases_intro or "")
        n += sum(words(l) for l in self.phase_req_lines(p)) + sum(words(l) for l in self.phase_criteria(p))
        return n


# ---- check --------------------------------------------------------------------------------------------------

def problems(plan):
    """Every rule the plan breaks, one `<rule>: <what>` string each."""
    bad = []
    for s in REQUIRED:
        if s not in plan.sections:
            bad.append(f"sections: no ## {s}")
    if "Done when" in plan.sections and not 3 <= len(plan.done) <= 5:
        bad.append(f"done when: {len(plan.done)} checks; write 3 to 5")
    seen = set()
    for n in plan.req_numbers:
        if n in seen:
            bad.append(f"requirements: R{n} is numbered twice")
        seen.add(n)
    for n, (text, _) in sorted(plan.reqs.items()):
        w = words(TAG.sub("", text))   # the (user, "<label>") tag in front is not counted
        if w > REQ_CAP:
            bad.append(f"requirements: R{n} is {w} words without its tag; at most {REQ_CAP}")
    for line, reqs, dones in plan.criteria:
        for n in sorted(set(reqs)):
            if n not in plan.reqs:
                bad.append(f"acceptance: a criterion names R{n}, which is not under ## Requirements")
        for n in sorted(set(dones)):
            if n not in plan.done:
                bad.append(f"acceptance: a criterion names done-check {n}, which is not under ## Done when")
    if plan.has_phases:
        bad.extend(check_phases(plan))
    elif plan.one_piece_words() > WORD_CAP:
        bad.append(f"words: {plan.one_piece_words()} words without the Ask; at most {WORD_CAP}")
    return bad


def check(plan):
    bad = problems(plan)
    if plan.has_phases and plan.phases:
        biggest = max(plan.brief_words(p) for p in plan.phases)
        summary = f"{len(plan.phases)} phases, {len(plan.reqs)} requirements, largest brief {biggest} words without the Ask"
    else:
        summary = f"one piece, {len(plan.reqs)} requirements, {plan.one_piece_words()} words without the Ask"
    for b in bad:
        print(f"FAIL {b}")
    if bad:
        print(f"plan check: FAIL {len(bad)}")
        return 1
    print(f"plan check: PASS ({summary})")
    return 0


def check_phases(plan):
    bad = []
    ps = plan.phases
    if not ps:
        return ["phases: ## Phases holds no `### Phase <n>: <name>` heading"]
    if len(ps) == 1:
        bad.append("phases: one phase; a one-phase plan is a one-piece plan, so drop ## Phases")
    if len(ps) > MAX_PHASES:
        bad.append(f"phases: {len(ps)} phases; at most {MAX_PHASES}")
    for h in plan.odd_headings:
        bad.append(f"phases: \"{h}\" is not a phase heading; write `### Phase <n>: <name>`")
    got = [p["n"] for p in ps]
    want = list(range(1, len(ps) + 1))
    if got != want:
        bad.append(f"phases: numbered {', '.join(map(str, got))}; they must run {', '.join(map(str, want))}")
    for line in plan.req_also:
        bad.append(f"requirements: \"{line[:60]}\" has no requirement number, so no phase builds it; number its items "
                   f"into the phase they belong to")
    for line in plan.req_stray:
        bad.append(f"requirements: \"{line[:60]}\" is not a requirement, group or wrapped line; indent a requirement's "
                   f"second line, or number it")
    for g, ds in plan.groups.items():
        if not ds:
            bad.append(f"requirements: group \"{g[:60]}\" names no done-check; end it with serves done-check <n>")
    for line, reqs, dones in plan.criteria:
        if not reqs and not dones:
            bad.append(f"acceptance: \"{line.strip()[:60]}\" names no R<n> or Done <n>, so no phase's brief shows it")
    owner = {}
    for p in ps:
        n = p["n"]
        for field, label in (("serves", "Serves"), ("requirements", "Requirements"), ("ends with", "Ends with"),
                             ("checkpoint", "Checkpoint")):
            if not p["fields"].get(field):
                bad.append(f"phase {n}: no {label} line")
        for field, label, example in (("requirements", "Requirements", "1-4, 7"), ("serves", "Serves", "done-check 1, 2")):
            v = p["fields"].get(field, "")
            if v and not LIST.match(v.strip()):
                bad.append(f"phase {n}: {label} is \"{v}\"; write numbers and ranges, like {example}")
        need = sorted({d for r in p["reqs"] if r in plan.reqs for d in plan.groups.get(plan.reqs[r][1], [])})
        for d in need:
            if d not in p["serves"]:
                groups = sorted({plan.reqs[r][1][:2].rstrip(".") for r in p["reqs"] if r in plan.reqs and plan.reqs[r][1]
                                 and d in plan.groups.get(plan.reqs[r][1], [])})
                bad.append(f"serves: phase {n} builds requirements from group {', '.join(groups)}, which serves done-check "
                           f"{d}; add it to the phase's Serves line, or correct the group's serves line")
        for r in p["reqs"]:
            if r not in plan.reqs:
                bad.append(f"requirements: phase {n} names R{r}, which is not under ## Requirements")
            elif r in owner and owner[r] != n:
                bad.append(f"requirements: R{r} is in phases {owner[r]} and {n}")
            else:
                owner[r] = n
        for d in p["serves"]:
            if d not in plan.done:
                bad.append(f"serves: phase {n} names done-check {d}, which is not under ## Done when")
        look = p["fields"].get("stop for a look")
        if look is not None and look.strip().lower().rstrip(".") not in ("yes", "no"):
            bad.append(f"phase {n}: Stop for a look is \"{look}\"; write yes or no")
        if p["look"] and p is ps[-1]:
            bad.append(f"phase {n}: the last phase is looked at by the final evaluation; drop its Stop for a look")
        bad.extend(check_research(plan, p))
        w = plan.brief_words(p)
        if w > WORD_CAP:
            bad.append(f"brief: phase {n} is {w} words without the Ask; at most {WORD_CAP}")
    for r in sorted(plan.reqs):
        if r not in owner:
            bad.append(f"requirements: R{r} is in no phase")
    served = {d for p in ps for d in p["serves"]}
    for d in plan.done:
        if d not in served:
            bad.append(f"serves: done-check {d} is served by no phase")
    return bad


def check_research(plan, p):
    value = p["fields"].get("research")
    if not value:
        return []
    n = p["n"]
    has_file = "plans/research/" in value
    if p["waits"] is not None and has_file:
        return [f"research: phase {n} names a file and \"after phase\"; write one: the file, or what waits"]
    if re.search(r"after phase", value, re.I) and p["waits"] is None:
        return [f"research: phase {n}: write \"after phase <k>: <question>\" at the start of the line"]
    if p["waits"] is not None:
        if p["waits"] >= n:
            return [f"research: phase {n} waits on phase {p['waits']}; research can only wait on an earlier phase"]
        return []
    m = re.search(r"(plans/research/[^\s\"'`]+\.md)", value)
    if not m:
        return [f"research: phase {n}: write a plans/research/<file>.md path, or \"after phase <k>: <question>\""]
    rel = m.group(1)
    f = plan.root() / rel
    if not f.is_file():
        return [f"research: phase {n} names {rel}, which does not exist"]
    heads = re.findall(r"\"(#+ [^\"]+)\"", value)
    if not heads and "#" in value:
        return [f"research: phase {n}: put the heading in quotes, like {rel} \"## <heading>\""]
    lines = {l.strip() for l in f.read_text(encoding="utf-8").splitlines()}
    return [f"research: phase {n} names heading \"{h}\", which {rel} does not have"
            for h in heads if h.strip() not in lines]


# ---- the checkpoint log: status and record ---------------------------------------------------------------------
# plans/CHECKPOINTS.md is written only by `record`, so a worker that rewrites WORKER_NOTES.md cannot lose a record.
# A record carries the phase's number and name: after a replan renumbers or renames an unbuilt phase, the old
# phase's records no longer count for the new one.

RECORD = re.compile(r"^## Phase (\d+) \((.*)\) checkpoint: (passed|failed) — (\d{4}-\d\d-\d\d \d\d:\d\d) ET\s*$")
STAMP = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d")


def read_log(log):
    """Every record in file order: dicts with n, name, result, when (no ET) and the first line of evidence."""
    out = []
    if not log.is_file():
        return out
    for line in log.read_text(encoding="utf-8").splitlines():
        m = RECORD.match(line)
        if m:
            out.append({"n": int(m.group(1)), "name": m.group(2), "result": m.group(3), "when": m.group(4),
                        "why": "", "note": "", "eval": ""})
        elif out and line.startswith("    note: "):
            out[-1]["note"] = line[len("    note: "):].strip()
        elif out and line.startswith("    answers evaluation: "):
            out[-1]["eval"] = line[len("    answers evaluation: "):].strip()
        elif out and line.strip() and not out[-1]["why"]:
            out[-1]["why"] = line.strip()
    for i, r in enumerate(out):
        r["i"] = i
    return out


def of(p, log):
    """The records of phase p as it is now named."""
    return [r for r in log if r["n"] == p["n"] and same_name(r["name"], p["name"])]


def same_name(a, b):
    """a phase's name as recorded and as the plan has it now: case and spacing do not disown a built phase"""
    return " ".join(a.split()).casefold() == " ".join(b.split()).casefold()


def last(p, log):
    rs = of(p, log)
    return rs[-1] if rs else None


def passed(p, log):
    r = last(p, log)
    return r is not None and r["result"] == "passed"


def plain(line):
    """A line with Markdown emphasis and a list dash taken off, so `**Verdict:** ship` reads as `Verdict: ship`."""
    return re.sub(r"^[-*+]\s+", "", line.replace("**", "").replace("__", "").strip())


def read_eval(plan):
    """(verdict, phase or None, checkpoint time or None) from the EVAL.md beside the plan; None when it has no
    verdict. A Phase line makes it a phase look; without one it is the final evaluation."""
    f = plan.path.parent / "EVAL.md"
    if not f.is_file():
        return None
    verdict, phase, when = None, None, None
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            break   # the header block ends at the first section: a `Phase:` quoted under Fix next or User said is not one
        line = plain(line)
        m = re.match(r"^Verdict:\s*(.+?)\s*$", line, re.I)
        if m and verdict is None:
            verdict = m.group(1).lower()
        m = re.match(r"^Phase:\s*(\d+)\b(.*)$", line, re.I)
        if m and phase is None:
            phase = int(m.group(1))
            s = STAMP.search(m.group(2))
            when = s.group(0) if s else None
    if verdict is None:
        return None
    return verdict, phase, when


def eval_on_phone(plan):
    """the look was on the phone path (the evaluator's `phone path` line), so a look again after a fix stays there"""
    f = plan.path.parent / "EVAL.md"
    return f.is_file() and any(plain(l).strip().lower() == "phone path"
                               for l in f.read_text(encoding="utf-8").splitlines())


def look_step(plan, p, log, ev):
    """The next step while phase p's look is not settled, or None once its look said continue."""
    if ev is None or ev[1] != p["n"]:
        return f'evaluator "phase {p["n"]}"'
    verdict, _, when = ev
    # the newest record of that minute made before this EVAL.md: two records can share a minute, and the look saw the
    # newer; one made after the EVAL.md (it carries its id) is a fix, never the record looked at
    cur = eval_id(plan)
    looked = next((r for r in reversed(of(p, log))
                   if r["result"] == "passed" and r["when"] == when and r["eval"] != cur), None)
    if looked is None:
        return f'evaluator "phase {p["n"]}"'   # the look named a checkpoint this phase never recorded
    if verdict.startswith(("continue", "ship")):
        return None
    if verdict.startswith("replan"):
        return 'planner "Replan based on plans/EVAL.md"'
    if any(r["result"] == "passed" and r["eval"] == cur for r in of(p, log)):
        # fixed and recorded again since the look: look again, where the user looked last time
        if eval_on_phone(plan):
            return f'evaluator "phase {p["n"]} phone"'
        return f'evaluator "phase {p["n"]}"'
    return f"phase {p['n']}: fix what plans/EVAL.md lists, then record its checkpoint again"


FINAL_FIX = "fix: what plans/EVAL.md lists, then record the phase each fix belongs to"


def eval_id(plan):
    """A short fingerprint of plans/EVAL.md (a look or the final evaluation), so a record can say which evaluation it
    came after: file contents survive a clone, a copy or a checkout, where file times do not, and a record's minute
    cannot tell a fix made in the minute of the look from a record the look saw."""
    import hashlib
    f = plan.path.parent / "EVAL.md"
    if read_eval(plan) is None:
        return ""
    return hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def next_step(plan, log):
    ev = read_eval(plan)
    if ev is not None and ev[1] is None and ev[0].startswith("replan"):
        # a final-style replan, wherever the build stands: the planner archives EVAL.md when it replans, so one still
        # here has not been acted on, and building the old next phase would build what the user asked to change
        return 'planner "Replan based on plans/EVAL.md"'
    final_rerun = ev is not None and ev[1] is None and ev[0].startswith("rerun")
    for p in plan.phases:
        if not passed(p, log):
            if final_rerun and any(r["result"] == "passed" for r in of(p, log)) and all(
                    any(r["result"] == "passed" for r in of(q, log)) for q in plan.phases):
                return FINAL_FIX   # a final evaluation's fix that ended on a blocker: its list is still the work
            if p["waits"] is not None and not any(r["result"] == "passed" for r in of(p, log)):
                return f'planner "phase {p["n"]}"'
            if p["look"] and ev is not None and ev[1] == p["n"] and not ev[0].startswith(("continue", "ship")) \
                    and any(r["result"] == "passed" and r["when"] == ev[2] for r in of(p, log)):
                # a fix after the look ended on a blocker: the look's list is still the work, so the next session
                # must still be told to read plans/EVAL.md
                if ev[0].startswith("replan"):
                    return 'planner "Replan based on plans/EVAL.md"'
                return f"phase {p['n']}: fix what plans/EVAL.md lists, then record its checkpoint again"
            return f"phase {p['n']}"
        later = plan.phases[plan.phases.index(p) + 1:]
        if p["look"] and later and not any(r["result"] == "passed" for q in later for r in of(q, log)):
            # once a later phase has passed, this look was settled: record refuses a phase while a look waits
            step = look_step(plan, p, log, ev)
            if step:
                return step
    if ev is not None and ev[1] is None:   # a final evaluation, after every phase passed
        if ev[0].startswith("ship"):
            return "done: plans/EVAL.md says ship"
        if ev[0].startswith("replan"):
            return 'planner "Replan based on plans/EVAL.md"'
        if ev[0].startswith("rerun") and not (log and log[-1]["result"] == "passed" and log[-1]["eval"] == eval_id(plan)):
            # the final evaluation's list is the work until a fix is recorded after it; then it is looked at again
            return FINAL_FIX
    return 'evaluator "."'


def state_line(p, log):
    r = last(p, log)
    state = "to build" if r is None else f"{r['result']} {r['when']} ET"
    if r is not None and r["result"] == "failed" and r["why"]:
        state += f": {r['why'][:100]}"
    if p["waits"] is not None:
        state += f" (research waits on phase {p['waits']})"
    if p["look"]:
        state += " (stop for a look)"
    return f"phase {p['n']} {p['name']}: {state}"


def status(plan, log_path):
    if not plan.has_phases:
        print(f"one piece: {plan.shown} has no ## Phases")
        return 0
    bad = problems(plan)
    if bad:
        for b in bad:
            print(f"FAIL {b}")
        print(f"status: {plan.shown} fails plan.py check, so nothing is built from it")
        print('next: planner "Fix plans/PLAN.md so plan.py check passes"')
        return 1
    log = read_log(log_path)
    for p in plan.phases:
        print(state_line(p, log))
    step = next_step(plan, log)
    m = re.match(r"phase (\d+)(?:$|:)", step)
    r = last(plan.phase(int(m.group(1))), log) if m else None
    if r is not None and r["result"] == "failed":
        # a session that ended on a blocker: the next one is the user's to start, or fresh workers would retry it unseen
        print(f"blocked: phase {m.group(1)}'s last checkpoint failed; its next worker starts when the user starts it")
    print(f"next: {step}")
    return 0


def record(plan, log_path, n, result, evidence, note=""):
    p = plan.phase(n)
    if result not in ("passed", "failed"):
        raise Usage(f"the result is passed or failed, not {result}")
    evidence = evidence.strip()
    if not evidence:
        raise Usage("record needs the evidence: what the checkpoint ran and printed")
    if problems(plan):
        print(f"not recorded: {plan.shown} fails plan.py check")
        return 1
    log = read_log(log_path)
    built = any(r["result"] == "passed" for r in of(p, log))
    step = next_step(plan, log)
    mine = (f"phase {n}", f"phase {n}: ", f'evaluator "phase {n}"')
    if not built and not (step == f"phase {n}" or step.startswith(mine[1])):
        # a phase is built in its turn: after every earlier phase passed and every earlier look said continue
        print(f"not recorded: phase {n} is not the phase in hand; plan.py status says next: {step}")
        return 1
    head = f"## Phase {p['n']} ({p['name']}) checkpoint: {result} — {now_et()}"
    # an evidence line that reads like a field this file uses (`note: 2 skipped` in a test's output) is kept as quoted
    # text, so it is never taken for the hand-over note or for the evaluation a fix answers
    body = "\n".join("    " + ("> " + l.rstrip() if l.startswith(("note:", "answers evaluation:")) else l.rstrip())
                      for l in evidence.splitlines() if l.strip())
    note = " ".join(note.split())
    if note:
        body += f"\n    note: {note}"
    ev = read_eval(plan)
    final_round = ev is not None and ev[1] is None and all(
        any(r["result"] == "passed" for r in of(q, log)) for q in plan.phases)
    if ev is not None and not ev[0].startswith(("continue", "ship")) and (ev[1] == p["n"] or final_round):
        # a record made after an evaluation that sent work back says which one it answers; one made after a look's
        # continue answers nothing, and saying it did would read as a look the phase never had
        body += f"\n    answers evaluation: {eval_id(plan)}"
    old = log_path.read_text(encoding="utf-8") if log_path.is_file() else "# Checkpoints (written by plan.py record)\n"
    if not old.endswith("\n"):
        old += "\n"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(old + f"\n{head}\n{body}\n", encoding="utf-8")
    print(f"recorded: {head}")
    return 0


# ---- brief --------------------------------------------------------------------------------------------------

def brief(plan, log_path, n):
    p = plan.phase(n)
    log = read_log(log_path)
    out = [f"# Phase {n} of {len(plan.phases)}: {p['name']} (from {plan.shown})", ""]
    if plan.title:
        out += [plan.title, ""]
    for s in ("Ask", "What to build", "Done when", "Facts"):
        if s in plan.sections:
            out += [f"## {s}", plan.sec(s), ""]
    out += ["## This phase"] + ([plan.phases_intro, ""] if plan.phases_intro else []) + [p["block"], ""]
    out += ["## Requirements for this phase"] + plan.phase_req_lines(p) + [""]
    crit = plan.phase_criteria(p)
    out += ["## Acceptance criteria for this phase"] + (crit or ["(none name this phase's requirements)"]) + [""]
    if "Constraints" in plan.sections:
        out += ["## Constraints", plan.sec("Constraints"), ""]
    if "Amendments" in plan.sections:
        # only the ones for this phase: an amendment a look made to phase 2 is not phase 4's work
        out += ["## Amendments for this phase"] + (plan.phase_amendments(p) or ["(none name this phase's requirements)"]) + [""]
    handed = []
    for q in plan.phases:
        if q["n"] == n:
            break
        done = [r for r in of(q, log) if r["result"] == "passed"]
        if done:
            # every note the phase left, oldest first: a record again after a look adds to the hand-over, never wipes it
            notes = list(dict.fromkeys(r["note"] for r in done if r["note"]))
            handed.append(f"- phase {q['n']} {q['name']} (passed {done[-1]['when']} ET): "
                          + ("; then: ".join(notes) if notes else done[-1]["why"]))
    if handed:
        out += ["## Handed over by earlier phases"] + handed + [""]
    out.append("## Other phases")
    last = n == plan.phases[-1]["n"]
    for q in plan.phases:
        if q["n"] != n:
            line = f"{state_line(q, log)} — ends with: {q['fields'].get('ends with', '')}"
            if last:   # the last phase's checkpoint reruns every earlier one, so it needs their commands
                line += f" — checkpoint: {q['fields'].get('checkpoint', '')}"
            out.append(line)
    print("\n".join(out).rstrip())
    return 0


# ---- command line -------------------------------------------------------------------------------------------

def main(argv):
    utf8_stdio()
    ap = argparse.ArgumentParser(prog="plan.py", description="Check, follow and record a phased plans/PLAN.md.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--plan", default="plans/PLAN.md")
        sp.add_argument("--log", default=None, help="the checkpoint log; default: CHECKPOINTS.md beside the plan")

    common(sub.add_parser("check"))
    common(sub.add_parser("status"))
    b = sub.add_parser("brief")
    b.add_argument("phase", type=int)
    common(b)
    r = sub.add_parser("record")
    r.add_argument("phase", type=int)
    r.add_argument("result")
    r.add_argument("evidence", nargs="+")
    r.add_argument("--note", default="", help="what the next phase's fresh worker needs that the code and plan do not say")
    common(r)
    a = ap.parse_args(argv)
    try:
        plan = Plan(a.plan)
        log = Path(a.log) if a.log else plan.path.parent / "CHECKPOINTS.md"
        if a.cmd == "check":
            return check(plan)
        if a.cmd == "status":
            return status(plan, log)
        if a.cmd == "brief":
            return brief(plan, log, a.phase)
        return record(plan, log, a.phase, a.result, " ".join(a.evidence), a.note)
    except Usage as e:
        print(f"plan.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
