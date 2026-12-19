"""What a project's plan files say: plans/PLAN.md, WORKER_NOTES.md and EVAL.md."""

import os
import re
from typing import NamedTuple

from folders import mtime, repo_root
from launches import read_launches
from settings import run_agent_jobs, run_agent_parse

PAUSED_HEADINGS = ("Stopped at usage limit", "Waiting")
CHECKED = re.compile(r"^[-*] \[[xX]\]")
UNCHECKED = re.compile(r"^[-*] \[ \]")
SAYS_MET = re.compile(r"^[-*] .*\b(met|verified|done)\b", re.I)
SAYS_NOT_MET = re.compile(r"^[-*] .*\bnot (?:\w+ ){0,2}(met|done|verified)\b", re.I)
VERDICT = re.compile(r"\bverdict\b\s*[:\-—]?\s*(.+)", re.I)
SENDS_TO_WORKER = re.compile(
    r"re-?run (the )?worker|doesn.?t work|does not work|(?<!\bno )(?<!\b0 )\bfail|(?<!\bnothing to )\bfix\b", re.I
)
SENDS_TO_PLANNER = re.compile(r"re-?plan|not what i meant", re.I)
PASSED = re.compile(r"\bpass|\bworks\b|\baccept|\bship", re.I)


class PlanFiles(NamedTuple):
    planned: float  # when PLAN.md, WORKER_NOTES.md and EVAL.md were last written; 0 for a missing one
    worked: float
    evaluated: float
    title: str
    criteria_met: int
    criteria_unmet: int
    verdict: str

    @property
    def evaluation_is_newest(self) -> bool:
        return 0 < self.evaluated >= max(self.planned, self.worked)

    @property
    def stage(self) -> str:
        if not any((self.planned, self.worked, self.evaluated)):
            return "no-plan"
        if self.evaluation_is_newest:
            return "evaluated"
        return "worked" if self.worked > self.planned else "planned"

    @property
    def next_agent(self) -> str:
        """planner, worker or evaluator; '' when the evaluation passed, '?' when its verdict names no next step"""
        if not self.planned:
            return "planner"
        if self.evaluation_is_newest:
            return _agent_after(self.verdict)
        return "evaluator" if self.worked > self.planned else "worker"


def read_plan_files(project: str) -> PlanFiles:
    plan, notes, evaluation = (
        os.path.join(project, "plans", name) for name in ("PLAN.md", "WORKER_NOTES.md", "EVAL.md")
    )
    met, unmet = _criteria_counts(_lines(notes))
    return PlanFiles(
        mtime(plan), mtime(notes), mtime(evaluation), _title(_lines(plan)), met, unmet, _verdict(_lines(evaluation))
    )


def paused_worker(project: str) -> tuple[str, str]:
    """(heading, what it waits on) when the worker's notes end in `## Stopped at usage limit` or `## Waiting …`: it
    left on purpose and booked its own relaunch, so the evaluator is not next. ('', '') otherwise."""
    lines = _lines(os.path.join(project, "plans", "WORKER_NOTES.md"))
    last = max((i for i, line in enumerate(lines) if re.match(r"## .", line)), default=None)
    heading = lines[last][3:].strip() if last is not None else ""
    if not heading.startswith(PAUSED_HEADINGS):
        return "", ""
    named = re.findall(r"scheduled #(\d+)", "\n".join(lines[last:]))
    job = _pending_job(project)
    if not job and named:
        job = f"scheduled job #{named[-1]} (named in its notes; not among the pending jobs now)"
    return heading, job or "a relaunch its notes name no job for (assistant_jobs lists what is pending)"


def times_sent_back(project: str) -> int:
    """worker starts that followed an evaluator start, since the project's last planner start"""
    count = 0
    after_evaluator = False
    for launch in read_launches(project):
        agent = launch.started()[0]
        if agent == "planner":
            count = 0
        elif agent == "worker" and after_evaluator:
            count += 1
        if agent in ("planner", "worker", "evaluator"):
            after_evaluator = agent == "evaluator"
    return count


def _pending_job(project: str) -> str:
    """the run-agent job that starts an agent in this project, in words"""
    for job_id in run_agent_jobs.pending():
        try:
            job = run_agent_jobs.load(job_id)
        except (OSError, ValueError):
            continue  # it started or was cancelled since the listing
        if job.get("cwd") and repo_root(job["cwd"]) == repo_root(project):
            when = run_agent_parse.fmt_et(job["run_at"])
            return f"scheduled job #{job_id}, which starts its {job.get('agent') or 'worker'} at {when}"
    return ""


def _lines(path: str) -> list[str]:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().split("\n")
    except OSError:
        return []


def _title(plan: list[str]) -> str:
    return next((line.lstrip("#").strip()[:160] for line in plan if line.startswith("#")), "")


def _criteria_counts(notes: list[str]) -> tuple[int, int]:
    """(met, unmet), from checkboxes and from list lines that say `met`, `verified` or `done`, or not"""
    met = unmet = 0
    for line in map(str.strip, notes):
        if CHECKED.match(line) or (SAYS_MET.match(line) and not SAYS_NOT_MET.match(line)):
            met += 1
        elif UNCHECKED.match(line) or SAYS_NOT_MET.match(line):
            unmet += 1
    return met, unmet


def _verdict(evaluation: list[str]) -> str:
    found = next(filter(None, map(VERDICT.search, evaluation)), None)
    return found.group(1).strip()[:120] if found else ""


def _agent_after(verdict: str) -> str:
    if SENDS_TO_WORKER.search(verdict):
        return "worker"
    if SENDS_TO_PLANNER.search(verdict):
        return "planner"
    return "" if PASSED.search(verdict) else "?"
