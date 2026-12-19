"""The commands after the last phase: gallery, cleanup, the hand-over to the evaluator, and the merge on the user's yes."""

import os
import shutil
import subprocess
import time

from .checks import drop_checkout
from .criteria import frozen, load_criteria
from .files import Refused
from .jobs import kill_job, spawn
from .runs import builders, find_run, job_file, job_says, kept_branch, load, save, wt, wt_root
from .settings import RUN_AGENT
from .survey import absorb, next_steps


def gallery(args):
    run = find_run(args.run)
    st = absorb(run, load(run))
    if not st.get("kept_sha"):
        raise Refused("refused: no build is kept yet; the gallery shows the kept build")
    number = len(load_criteria(run)[1])
    started = spawn(run, st, "g", args.restart).removeprefix("g")
    return f"gallery: {number} item(s) on the kept build {st['kept']}{started}"


def cleanup(args):
    run = find_run(args.run)
    st = load(run)
    removed = 0
    for k in builders(st):
        for job in (f"b{k}", f"k{k}"):
            kill_job(run, job, st["round"])
        removed += os.path.isdir(wt(st, f"b{k}"))
        drop_checkout(st, f"b{k}")
        drop_checkout(st, f"c{k}")
    for job in ("g", "d"):
        kill_job(run, job, st["round"])
    for name in ("main", "try", "gal", "dir"):
        drop_checkout(st, name)
    shutil.rmtree(wt_root(st), ignore_errors=True)
    st["cleaned"] = True
    save(run, st)
    kept = f", and {kept_branch(st)}" if st.get("kept_sha") else ""
    return (
        f"cleanup: {removed} worktrees removed; branches auto/{st['run']}/b1..b{st['builders']} are kept{kept}; "
        "next: evaluator"
    )


def evaluator(args):
    run = find_run(args.run)
    st = load(run)
    if not st.get("reported") or not st.get("cleaned"):
        raise Refused("refused: report and cleanup come first")
    tool = os.environ.get("AUTOPILOT_RUN_AGENT") or os.path.join(RUN_AGENT, "run-agent.sh")
    prompt = f'evaluator "auto {st["run"]}"'
    st["evaluator"] = time.time()  # saved first: taking the pane ends this process
    save(run, st)
    failed, said = _relaunch(tool, prompt, st["project"])
    if failed:
        del st["evaluator"]
        save(run, st)
        raise Refused(
            f"evaluator: not started ({said or 'run-agent printed nothing'}); in the project run: "
            f"claude --agent {prompt}"
        )
    return f'evaluator: started with the prompt "auto {st["run"]}" ({said or "no line"}); next: done'


def _relaunch(tool, prompt, project):
    """(whether it failed, the last line run-agent printed)"""
    try:
        done = subprocess.run([tool, "--relaunch", prompt], cwd=project, capture_output=True, text=True, check=False)
    except OSError as error:
        return True, str(error)
    lines = (done.stdout + done.stderr).strip().splitlines()
    return done.returncode != 0, lines[-1] if lines else ""


def merge(args):
    run = find_run(args.run)
    st = absorb(run, load(run))
    frozen(run, st)
    rnd = st["round"]
    if st.get("stopped"):
        raise Refused(
            f"refused: no build is kept; the run stopped in phase {st['stopped']} because the directions were twice "
            "not different"
        )
    if st.get("merged"):
        return f"merge: already done, {st['kept']} is on {st['target']} at {st['merged'][:10]}"
    if not st.get("kept_sha"):
        capped = f"the run stopped at the round cap in phase {st['capped']}" if st.get("capped") else ""
        raise Refused(f"refused: no build is kept; {capped or 'the run is not over'}")
    if not st.get("reported"):
        raise Refused(
            "refused: the merge waits for the user's yes, which the evaluator asks for after the report; "
            f"next: {next_steps(run, st)}"
        )
    done = job_says(run, "m", rnd, "done")
    if done and not args.restart:
        return f"merge: {done}; add --restart to try it again"
    if done:  # blocked or undone: the user asked again
        os.remove(job_file(run, "m", rnd, "done"))
        os.remove(job_file(run, "m", rnd, "pid"))
    started = spawn(run, st, "m", args.restart and not done).removeprefix("m")
    return f"merge: {st['kept']} into {st['target']}, then the checks on {st['target']}{started}"
