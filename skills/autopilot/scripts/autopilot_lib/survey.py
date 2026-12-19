"""Where a run stands and what comes next, read from its job files."""

import os
import time

from .checks import load_results
from .costs import ledger
from .criteria import write_passes
from .findings import clean_builds
from .jobs import job_state, limit_until
from .runs import (
    builders,
    directions_due,
    dropped,
    job_file,
    job_says,
    kept_branch,
    kept_in,
    phase_of,
    phase_round,
    save,
    stopped_phase,
    wt,
)
from .wording import et


def absorb(run, st):
    """fold what ended jobs left into state.json (jobs never write it themselves)"""
    rnd = st.get("round", 1)
    changed = ledger(run, st)
    merge = job_says(run, "m", rnd, "done").split()
    if merge and merge[0] == "ok" and not st.get("merged"):
        st["merged"], st["before_merge"] = merge[1], merge[2]
        st["merged_at"] = os.path.getmtime(job_file(run, "m", rnd, "done"))
        mark_passes(run, f"main.r{rnd}")
        changed = True
    failed = job_file(run, "d", rnd, "failed")
    if os.path.exists(failed) and not st.get("stopped"):
        st["stopped"], st["finished"] = phase_of(st, rnd), os.path.getmtime(failed)
        changed = True
    if changed:
        save(run, st)
    return st


def mark_passes(run, label):
    """write into criteria.json which criteria pass, from one set of results"""
    write_passes(run, run, [result["id"] for result in load_results(run, label) or [] if result["pass"]])


def status_line(run, st):
    """(the line `status` prints, what survey() found)"""
    st = absorb(run, st)
    parts, steps = found = survey(run, st)
    until = limit_until(run)
    if until > time.time():
        parts.append(f"usage limit until {et(until)}")
    rnd = st.get("round", 1)
    head = f"run {st['run']} phase {phase_of(st, rnd)} of {st.get('phases') or 1} round {phase_round(st, rnd)}"
    return f"{head} | {' | '.join(parts)} | next: {'; '.join(steps)}", found


def next_steps(run, st):
    return "; ".join(survey(run, st)[1])


def survey(run, st):
    """(parts of the status line, the next steps)"""
    if not st.get("base"):
        return ["not started"], ["start"]
    if st.get("kept_sha") or st.get("capped") or stopped_phase(run, st):
        return _after_the_rounds(run, st)
    if not all(os.path.isdir(wt(st, f"b{k}")) for k in builders(st)):
        return ["no worktrees yet"], ["worktrees"]
    if directions_due(run, st):
        state, detail = job_state(run, st, "d", st["round"])
        words = _said("none yet" if state == "idle" else state, detail)
        return [f"directions: {words}"], [_step("directions", state) or "wait"]
    return _in_a_round(run, st)


def _after_the_rounds(run, st):
    parts = _how_it_ended(run, st)
    if st.get("reported"):
        if not st.get("cleaned"):
            return parts, ["cleanup"]
        return parts, ["done" if st.get("evaluator") else "evaluator"]
    state, detail = job_state(run, st, "g", st["round"])
    if st.get("kept_sha") and state != "done":
        return [*parts, f"gallery: {_said(state, detail)}"], [_step("gallery", state) or "wait"]
    return parts, ["report"]


def _how_it_ended(run, st):
    if stopped_phase(run, st):
        return [f"stopped: directions, phase {stopped_phase(run, st)}", "nothing is merged"]
    if st.get("capped"):
        return [f"capped: round cap, phase {st['capped']}", "nothing is merged"]
    if st.get("merged"):
        return [f"{st['kept']} merged into {st['target']} at {st['merged'][:10]}"]
    state, detail = job_state(run, st, "m", st["round"])
    merge = {"idle": "waiting for the yes", "done": detail}.get(state) or _said(state, detail)
    return [f"{st['kept']} kept as branch {kept_branch(st)} at {st['kept_sha'][:10]}", f"merge: {merge}"]


def _in_a_round(run, st):
    rnd = st["round"]
    builds, checks, steps = [], [], []
    states = {}
    for k in builders(st):
        if dropped(run, k, rnd):
            builds.append(f"b{k} dropped")
            continue
        states[k], detail = job_state(run, st, f"b{k}", rnd)
        builds.append(f"b{k} {_said(states[k], '' if states[k] == 'done' else detail)}")
        steps.append(_step(f"launch {k}", states[k]))
    settled = all(state == "done" for state in states.values())
    if settled:  # the checks start when every builder of the round has finished or dropped out: nobody is cut short
        for k in states:
            state, detail = job_state(run, st, f"k{k}", rnd)
            checks.append(f"b{k} {detail if state == 'done' else _said(state, detail)}")
            steps.append(_step(f"check {k}", state))
            settled = settled and state == "done"
    parts = [", ".join(builds), "checks: " + (", ".join(checks) or "none yet")]
    if settled:
        judge, step = _judging(run, st)
        parts += judge
        steps.append(step)
    return parts, [step for step in steps if step] or ["wait"]


def _judging(run, st):
    rnd = st["round"]
    if not clean_builds(run, st, rnd):
        return [], "round"
    if kept_in(run, rnd):
        return [f"kept: {kept_in(run, rnd)}"], "phase"
    state, detail = job_state(run, st, "j", rnd)
    return [f"judge: {_said(state, detail)}"], _step("judge", state)


def _said(state, detail):
    return f"{state} ({detail})" if detail else state


def _step(command, state):
    """the command a job in this state needs; '' when it needs none"""
    return {"idle": command, "exited": f"{command} --restart", "stalled": f"{command} --restart"}.get(state, "")
