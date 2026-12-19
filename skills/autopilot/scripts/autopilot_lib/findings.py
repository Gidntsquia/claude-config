"""What the checkers said of the builds, and which builds are clean or best by it."""

import os

from .checks import load_results, passed
from .files import read_json
from .runs import builders, done_commit, dropped, job_file, job_says, kept_in
from .settings import TITLE_WORDS
from .wording import flat, titled


def finding_of(line, kind):
    """a checker's line as a finding: its title (`<title> | <detail>`; without one, its first words) and the detail"""
    line = flat(line)
    title = titled(line)
    if title:
        return {"title": title, "detail": line.partition(" | ")[2].strip(), "kind": kind}
    return {"title": " ".join(line.split()[:TITLE_WORDS]), "detail": line, "kind": kind, "untitled": True}


def findings(run, k, rnd):
    """the findings on build k of round rnd: {"carried": [... with state open, fixed or left], "new": [...]}"""
    return read_json(findings_file(run, k, rnd, "json"), {"carried": [], "new": []})


def findings_file(run, k, rnd, ext):
    return os.path.join(run, "findings", f"b{k}.r{rnd}.{ext}")


def open_findings(found):
    return [finding for finding in found["carried"] if finding.get("state") == "open"] + found["new"]


def check_file(run, k, rnd):
    """what the checks and the checker said of build k"""
    return os.path.join(run, "checks", f"b{k}.r{rnd}.md")


def build_says(run, k, rnd):
    """what build k said of itself at `finish`: {"what": ..., "start": ...}"""
    return read_json(job_file(run, f"b{k}", rnd, "what.json"), {})


def clean_builds(run, st, rnd):
    """the builds of the round that passed every check and their checker and have no open finding"""
    return [k for k in builders(st) if not dropped(run, k, rnd) and job_says(run, f"k{k}", rnd, "done") == "pass"]


def best_build(run, st, rnd):
    """the round's best build: the most checks passed in its clean checkout, then the fewest open findings, then the
    lowest number; 0 when no build of the round was checked"""
    ranked = []
    for k in builders(st):
        if dropped(run, k, rnd) or not done_commit(run, k, rnd):
            continue
        results = load_results(run, f"b{k}.r{rnd}")
        if results is not None:
            ranked.append((-passed(results), len(open_findings(findings(run, k, rnd))), k))
    return min(ranked)[2] if ranked else 0


def lead_of(run, st, rnd):
    """the build that speaks for a round: the kept one, else the round's best (0: none was checked)"""
    kept = kept_in(run, rnd)
    return int(kept[1:]) if kept else best_build(run, st, rnd)
