"""The orchestrator's commands: worktrees, the jobs of each round, and the way from round to round and phase to phase."""

import os
import re
import time

from .checks import load_results, why_failed
from .criteria import frozen
from .files import Refused, git, git_ok, read, write
from .findings import best_build, check_file, clean_builds, findings, open_findings
from .jobs import job_state, kill_job, spawn
from .runs import (
    branch,
    builders,
    caps,
    directions_due,
    done_commit,
    dropped,
    find_run,
    job_file,
    kept_branch,
    kept_in,
    load,
    next_round,
    phase_of,
    phase_round,
    round_start,
    save,
    seed_of,
    stopped_phase,
    wt,
    wt_root,
)
from .sessions import keep_only
from .settings import POLL
from .survey import absorb, mark_passes, next_steps, status_line, survey
from .wording import plural


def _frozen_run(args):
    """(run, st, criteria) of a run whose criteria are still those it was started with"""
    run = find_run(args.run)
    st = load(run)
    items, _ = frozen(run, st)
    return run, st, items


def _started_run(args):
    run, st, _ = _frozen_run(args)
    if not st.get("base"):
        raise Refused("refused: the run is not started")
    return run, st


def worktrees(args):
    run, st = _started_run(args)
    project = st["project"]
    made = 0
    for k in builders(st):
        path = wt(st, f"b{k}")
        if os.path.isdir(path):
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if git_ok(project, "rev-parse", "--verify", "-q", branch(st, k)):
            git(project, "worktree", "add", path, branch(st, k))
        else:
            git(project, "worktree", "add", "-b", branch(st, k), path, st["base"])
        made += 1
    return (
        f"worktrees: {st['builders']} under {wt_root(st)} ({made} made now), branches auto/{st['run']}/b1.."
        f"b{st['builders']}; next: {'directions' if directions_due(run, st) else 'launch all'}"
    )


def _numbers(st, which):
    """the builders a command's argument names: all, b2 or 2"""
    if which == "all":
        return list(builders(st))
    number = which.lstrip("b")
    if not number.isdigit() or int(number) not in builders(st):
        raise Refused(f"refused: builder {which}; this run has b1..b{st['builders']}")
    return [int(number)]


def launch(args):
    run, st, _ = _frozen_run(args)
    rnd = st["round"]
    if stopped_phase(run, st):
        raise Refused(
            f"refused: the run stopped in phase {stopped_phase(run, st)} (directions); next: {next_steps(run, st)}"
        )
    if directions_due(run, st):
        raise Refused(
            f"refused: the builders of phase {phase_of(st, rnd)} have no directions yet; next: {next_steps(run, st)}"
        )
    said = []
    for k in _numbers(st, args.which):
        if not os.path.isdir(wt(st, f"b{k}")):
            raise Refused("refused: no worktrees yet; run worktrees first")
        if dropped(run, k, rnd):
            said.append(f"b{k}: dropped for this round")
        else:
            said.append(spawn(run, st, f"b{k}", args.restart))
    if not st.get("launched"):
        st["launched"] = time.time()
        save(run, st)
    return f"launch: {'; '.join(said)}"


def directions(args):
    run, st = _started_run(args)
    st = absorb(run, st)
    rnd = st["round"]
    phase = phase_of(st, rnd)
    if stopped_phase(run, st):
        raise Refused(
            f"refused: the run stopped in phase {stopped_phase(run, st)}: the directions were twice not different; "
            f"next: {next_steps(run, st)}"
        )
    if not directions_due(run, st):
        why = f"phase {phase} has its directions (directions/p{phase}/)"
        if phase_round(st, rnd) > 1:
            why = (
                f"directions are written at the start of a phase, and phase {phase} is in round {phase_round(st, rnd)}"
            )
        return f"directions: nothing to write, {why}; next: {next_steps(run, st)}"
    what = f"one session writes a direction for each of the {plural(st['builders'], 'builder')} of phase {phase}"
    return f"directions: {_spawn_as(what, run, st, 'd', args.restart)}"


def _spawn_as(what, run, st, job, restart):
    """spawn's line with `what` in place of the job's name"""
    return what + spawn(run, st, job, restart)[len(job) :]


def check(args):
    run, st, _ = _frozen_run(args)
    said = []
    for k in _numbers(st, args.which):
        if done_commit(run, k, st["round"]):
            said.append(_spawn_as(f"checker of b{k}", run, st, f"k{k}", args.restart))
        else:
            said.append(f"b{k}: not finished, nothing to check")
    return f"check: {'; '.join(said)}"


def drop(args):
    run = find_run(args.run)
    st = load(run)
    k, rnd = _numbers(st, args.which)[0], st["round"]
    if os.path.exists(job_file(run, f"k{k}", rnd, "done")):
        raise Refused(f"refused: b{k} is already checked this round")
    kill_job(run, f"b{k}", rnd)
    kill_job(run, f"k{k}", rnd)
    write(job_file(run, f"b{k}", rnd, "dropped"), str(time.time()))
    return f"drop: b{k} is out of round {rnd}; it starts again in the next round"


def status(args):
    run = find_run(args.run)
    return status_line(run, load(run))[0]


def wait(args):
    """the status line once something has changed, or after --minutes"""
    run = find_run(args.run)
    line, (parts, steps) = status_line(run, load(run))
    before = _without_times(parts)
    end = time.time() + args.minutes * 60
    while steps == ["wait"] and _without_times(parts) == before and time.time() < end:
        time.sleep(POLL)
        line, (parts, steps) = status_line(run, load(run))
    return line


def _without_times(parts):
    return [re.sub(r"quiet \d+m", "", part) for part in parts]


def judge(args):
    run, st, _ = _frozen_run(args)
    rnd = st["round"]
    kept = kept_in(run, rnd)
    if kept:
        return f"judge: already kept {kept}; reason in JUDGE.md; next: phase"
    steps = survey(run, st)[1]
    if not any(step.startswith("judge") for step in steps) and job_state(run, st, "j", rnd)[0] == "idle":
        raise Refused(f"refused: not ready for the judge; next: {'; '.join(steps)}")
    clean = clean_builds(run, st, rnd)
    if len(clean) == 1:
        keep_only(run, st, rnd, clean[0])
        return f"judge: b{clean[0]} is the only clean build of the round; kept without a judge; next: phase"
    names = ", ".join(f"b{k}" for k in clean)
    return f"judge: {_spawn_as(f'comparing {names}', run, st, 'j', args.restart)}"


def next_round_of_phase(args):
    run, st, items = _frozen_run(args)
    rnd = st["round"]
    phase, number = phase_of(st, rnd), phase_round(st, rnd)
    steps = survey(run, st)[1]
    if "round" not in steps:
        raise Refused(
            f"refused: round {number} of phase {phase} is not over or has a clean build; next: {'; '.join(steps)}"
        )
    if number >= caps(st)[1]:
        st["capped"], st["finished"] = phase, time.time()
        save(run, st)
        return (
            f"round: capped, phase {phase} had {plural(number, 'round')} (the cap) and no clean build; the run ends, "
            "nothing is merged; next: report"
        )
    # no clean build: every builder goes on, in a new session, from the round's best build, each with another of its
    # findings first, so the next round does not repeat three times what the best one already did
    best = best_build(run, st, rnd)
    carried, why = [], ""
    sha = done_commit(run, best, rnd) if best else seed_of(st, rnd)
    if best:
        carried = [
            {"title": finding["title"], "detail": finding["detail"], "kind": finding["kind"]}
            for finding in open_findings(findings(run, best, rnd))
        ]
        why = (
            f"; every branch starts at b{best}'s commit {sha[:10]} (most checks passed, then fewest open findings, "
            "then the lowest number)"
        )
    _reset_branches(st, sha)
    _write_handover(run, st, items, best, carried)
    next_round(st, round_start(phase, sha, f"b{best}" if best else "", carried))
    save(run, st)
    return (
        f"round {number + 1} of phase {phase}: every builder is a new session with the findings of round {number} "
        f"(findings/b<k>.r{rnd}.md){why}; next: launch all"
    )


def _reset_branches(st, sha):
    """put every builder's branch and worktree on one commit"""
    for k in builders(st):
        path = wt(st, f"b{k}")
        if os.path.isdir(path):
            git(path, "reset", "--hard", sha)
            git(path, "clean", "-fd")
        else:
            git(st["project"], "branch", "-f", branch(st, k), sha)


def _write_handover(run, st, items, best, carried):
    """findings/b<k>.r<round>.md: what each builder starts the next round with"""
    rnd = st["round"]
    number = phase_round(st, rnd)
    todo = _failed_checks(run, items, best, rnd) + [f"{finding['title']} | {finding['detail']}" for finding in carried]
    for k in builders(st):
        text = f"No build of round {number} was finished and checked. Your branch is where the round started."
        if best:
            text = _handover(run, st, best, todo, (k - 1) % len(todo) + 1 if todo else 0)
        if dropped(run, k, rnd):
            text = (
                f"Your own build was dropped from round {number} (stalls, or the session's cost cap); finish and run "
                f"`finish` sooner.\n\n{text}"
            )
        write(os.path.join(run, "findings", f"b{k}.r{rnd}.md"), text + "\n")


def _failed_checks(run, items, best, rnd):
    texts = {item["id"]: item["text"] for item in items}
    results = load_results(run, f"b{best}.r{rnd}") or []
    return [
        f"{result['id']} fails | {why_failed(result)}: {texts[result['id']]}"
        for result in results
        if not result["pass"]
    ]


def _handover(run, st, best, todo, first):
    """what is open on the round's best build, with the number of the item this builder begins with (0: none is open)"""
    rnd = st["round"]
    parts = [
        f"No build of round {phase_round(st, rnd)} was clean. Your branch now holds build b{best}, the round's best "
        "(`git log` shows its commits). What is open on it:",
        "\n".join(f"{number}. {item}" for number, item in enumerate(todo, 1)),
    ]
    if first:
        parts.append(f"Begin with number {first}, then settle the others; the other builders begin with another one.")
    aside = [
        f"- b{k}: {finding['title']}"
        for k in builders(st)
        if k != best
        for finding in open_findings(findings(run, k, rnd))
    ]
    if aside:
        parts += ["## Open on the builds set aside (do not bring these in)", "\n".join(aside)]
    commands = re.split(r"\n## (?:Checker|The checkers' tests)\n", read(check_file(run, best, rnd)))[0]
    parts += [f"## The check commands on b{best}", commands.strip()]
    return "\n\n".join(parts)


def next_phase(args):
    run, st, _ = _frozen_run(args)
    rnd = st["round"]
    phase, total = phase_of(st, rnd), st.get("phases") or 1
    if st.get("kept_sha"):
        return f"phase: already done, {st['kept']} is kept as branch {kept_branch(st)}; next: {next_steps(run, st)}"
    kept = kept_in(run, rnd)
    if not kept or st.get("capped"):
        raise Refused(f"refused: phase {phase} has no kept build yet; next: {next_steps(run, st)}")
    sha = done_commit(run, int(kept[1:]), rnd)
    if phase < total:
        _reset_branches(st, sha)
        next_round(st, round_start(phase + 1, sha, kept))
        save(run, st)
        return (
            f"phase {phase + 1} of {total}: every branch starts at {kept}'s commit {sha[:10]}, the build kept in phase "
            f"{phase}, each builder a new session; next: directions"
        )
    git(st["project"], "branch", "-f", kept_branch(st), sha)
    st.update(kept=kept, kept_sha=sha, finished=time.time())
    mark_passes(run, f"{kept}.r{rnd}")
    save(run, st)
    return (
        f"phase {phase} of {total} was the last: {kept} is kept as branch {kept_branch(st)} at {sha[:10]}; nothing is "
        "merged; next: gallery"
    )
