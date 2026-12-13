#!/usr/bin/env python3
"""plan.py: the mechanical side of a phased plans/PLAN.md, for the planner, worker and evaluator. Stdlib only.

  plan.py check [--plan P]                    the plan's shape: sections, done-checks, requirement numbers and,
                                              with ## Phases, every requirement in one phase, every done-check
                                              served, a checkpoint per phase, research files that exist and each
                                              phase's brief at most 900 words without the Ask. One `FAIL <rule>:
                                              <what>` line per problem, then `plan check: PASS (...)` (exit 0) or
                                              `plan check: FAIL <n>` (exit 1).
  plan.py status [--plan P] [--notes N]       one line per phase (not started, passed or failed at <time> ET),
                                              then `next: ...`: the phase to build, the evaluator for a phase
                                              look or the end, or the planner for research that waited.
  plan.py brief <n> [--plan P] [--notes N]    what a worker reads for phase <n>: the whole Ask, What to build,
                                              Done when, Facts, that phase, its requirements and criteria,
                                              Constraints, Amendments, and one line per other phase.
  plan.py record <n> passed|failed <evidence...> [--plan P] [--notes N]
                                              appends `## Phase <n> checkpoint: <result> — <time> ET` and the
                                              evidence to the notes. A pass needs every earlier phase passed.

P defaults to plans/PLAN.md; N to WORKER_NOTES.md beside P. Exit 2: no plan, no such phase, bad arguments.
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
        group, cur = None, None
        for line in self.sec("Requirements").splitlines():
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = int(m.group(1))
                self.req_numbers.append(cur)
                self.reqs.setdefault(cur, [m.group(2), group])
                continue
            if re.match(r"^[A-Z]\.\s", line):
                group, cur = line, None
                continue
            if cur is not None and line.startswith((" ", "\t")) and line.strip():
                self.reqs[cur][0] += " " + line.strip()  # a wrapped requirement
                continue
            cur = None

    def _parse_phases(self):
        """self.phases: list of dicts in file order (n, name, fields, block text); self.phases_intro."""
        self.phases, self.has_phases = [], "Phases" in self.sections
        cur, intro = None, []
        for line in self.sec("Phases").splitlines():
            m = re.match(r"^### Phase (\d+):\s*(.+?)\s*$", line)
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

    def brief_words(self, p):
        """The words a worker reads for phase p, the Ask left out (as the planner's cap leaves it out)."""
        n = sum(words(self.sec(s)) for s in SHARED) + words(p["block"])
        n += sum(words(l) for l in self.phase_req_lines(p)) + sum(words(l) for l in self.phase_criteria(p))
        return n


# ---- check --------------------------------------------------------------------------------------------------

def check(plan):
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
        if words(text) > REQ_CAP:
            bad.append(f"requirements: R{n} is {words(text)} words; at most {REQ_CAP}")
    for line, reqs, dones in plan.criteria:
        for n in sorted(set(reqs)):
            if n not in plan.reqs:
                bad.append(f"acceptance: a criterion names R{n}, which is not under ## Requirements")
        for n in sorted(set(dones)):
            if n not in plan.done:
                bad.append(f"acceptance: a criterion names done-check {n}, which is not under ## Done when")
    if plan.has_phases:
        bad.extend(check_phases(plan))
        summary = None
        if plan.phases:
            biggest = max(plan.brief_words(p) for p in plan.phases)
            summary = f"{len(plan.phases)} phases, {len(plan.reqs)} requirements, largest brief {biggest} words"
    else:
        total = words(plan.title) + sum(words(b) for k, b in plan.sections.items() if k not in ("Ask", "Amendments"))
        if total > WORD_CAP:
            bad.append(f"words: {total} words without the Ask; at most {WORD_CAP}")
        summary = f"one piece, {len(plan.reqs)} requirements, {total} words without the Ask"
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
    got = [p["n"] for p in ps]
    want = list(range(1, len(ps) + 1))
    if got != want:
        bad.append(f"phases: numbered {', '.join(map(str, got))}; they must run {', '.join(map(str, want))}")
    owner = {}
    for p in ps:
        n = p["n"]
        for field, label in (("serves", "Serves"), ("requirements", "Requirements"), ("ends with", "Ends with"),
                             ("checkpoint", "Checkpoint")):
            if not p["fields"].get(field):
                bad.append(f"phase {n}: no {label} line")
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
    h = re.search(r"\"(#+ [^\"]+)\"", value)
    if h:
        lines = {l.strip() for l in f.read_text(encoding="utf-8").splitlines()}
        if h.group(1).strip() not in lines:
            return [f"research: phase {n} names heading \"{h.group(1)}\", which {rel} does not have"]
    return []


# ---- notes: status and record ---------------------------------------------------------------------------------

RECORD = re.compile(r"^## Phase (\d+) checkpoint: (passed|failed) — (\d{4}-\d\d-\d\d \d\d:\d\d ET)\s*$", re.M)


def records(notes):
    """phase number -> (result, time) of its last checkpoint record."""
    out = {}
    if notes.is_file():
        for n, result, when in RECORD.findall(notes.read_text(encoding="utf-8")):
            out[int(n)] = (result, when)
    return out


def last_look(plan):
    """(verdict, phase, checkpoint time) from the EVAL.md beside the plan, when it is a phase look."""
    f = plan.path.parent / "EVAL.md"
    if not f.is_file():
        return None
    text = f.read_text(encoding="utf-8")
    v = re.search(r"^Verdict:\s*(.+?)\s*$", text, re.M)
    ph = re.search(r"^Phase:\s*(\d+),\s*checkpoint passed\s+(.+?)\s*$", text, re.M)
    if not v or not ph:
        return None
    return v.group(1).lower(), int(ph.group(1)), ph.group(2)


def state_line(p, rec):
    if p["n"] in rec:
        result, when = rec[p["n"]]
        state = f"{result} {when}"
    else:
        state = "not started"
    if p["waits"] is not None:
        state += f" (research waits on phase {p['waits']})"
    if p["look"]:
        state += " (stop for a look)"
    return f"phase {p['n']} {p['name']}: {state}"


def next_step(plan, rec):
    cur = next((p for p in plan.phases if rec.get(p["n"], ("",))[0] != "passed"), None)
    if cur is None:
        return 'evaluator "."'
    prev = next((p for p in plan.phases if p["n"] == cur["n"] - 1), None)
    if prev is not None and prev["look"]:
        ev = last_look(plan)
        if ev is None or ev[1] != prev["n"] or ev[2] != rec[prev["n"]][1]:
            return f'evaluator "phase {prev["n"]}"'
        verdict = ev[0]
        if verdict.startswith("replan"):
            return 'planner "Replan based on plans/EVAL.md"'
        if not verdict.startswith("continue"):
            return f"phase {prev['n']}: fix what plans/EVAL.md lists, then record its checkpoint again"
    if cur["waits"] is not None:
        return f'planner "phase {cur["n"]}"'
    return f"phase {cur['n']}"


def status(plan, notes):
    if not plan.has_phases:
        print(f"one piece: {plan.shown} has no ## Phases")
        return 0
    rec = records(notes)
    for p in plan.phases:
        print(state_line(p, rec))
    print(f"next: {next_step(plan, rec)}")
    return 0


def record(plan, notes, n, result, evidence):
    p = plan.phase(n)
    if result not in ("passed", "failed"):
        raise Usage(f"the result is passed or failed, not {result}")
    evidence = evidence.strip()
    if not evidence:
        raise Usage("record needs the evidence: what the checkpoint ran and printed")
    rec = records(notes)
    if result == "passed":
        for q in plan.phases:
            if q["n"] < n and rec.get(q["n"], ("",))[0] != "passed":
                print(f"not recorded: phase {q['n']} has not passed its checkpoint")
                return 1
    head = f"## Phase {p['n']} checkpoint: {result} — {now_et()}"
    old = notes.read_text(encoding="utf-8") if notes.is_file() else ""
    if old and not old.endswith("\n"):
        old += "\n"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(old + ("\n" if old else "") + f"{head}\n{evidence}\n", encoding="utf-8")
    print(f"recorded: {head}")
    return 0


# ---- brief --------------------------------------------------------------------------------------------------

def brief(plan, notes, n):
    p = plan.phase(n)
    rec = records(notes)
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
    for s in ("Constraints", "Amendments"):
        if s in plan.sections:
            out += [f"## {s}", plan.sec(s), ""]
    out.append("## Other phases")
    for q in plan.phases:
        if q["n"] != n:
            out.append(f"{state_line(q, rec)} — ends with: {q['fields'].get('ends with', '')}")
    print("\n".join(out).rstrip())
    return 0


# ---- command line -------------------------------------------------------------------------------------------

def main(argv):
    utf8_stdio()
    ap = argparse.ArgumentParser(prog="plan.py", description="Check, follow and record a phased plans/PLAN.md.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--plan", default="plans/PLAN.md")
        sp.add_argument("--notes", default=None, help="default: WORKER_NOTES.md beside the plan")

    common(sub.add_parser("check"))
    common(sub.add_parser("status"))
    b = sub.add_parser("brief")
    b.add_argument("phase", type=int)
    common(b)
    r = sub.add_parser("record")
    r.add_argument("phase", type=int)
    r.add_argument("result")
    r.add_argument("evidence", nargs="+")
    common(r)
    a = ap.parse_args(argv)
    try:
        plan = Plan(a.plan)
        notes = Path(a.notes) if a.notes else plan.path.parent / "WORKER_NOTES.md"
        if a.cmd == "check":
            return check(plan)
        if a.cmd == "status":
            return status(plan, notes)
        if a.cmd == "brief":
            return brief(plan, notes, a.phase)
        return record(plan, notes, a.phase, a.result, " ".join(a.evidence))
    except Usage as e:
        print(f"plan.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
