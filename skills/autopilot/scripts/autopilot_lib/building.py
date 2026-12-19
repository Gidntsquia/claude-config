"""The commands a builder runs inside its worktree: self-check, finish, assume."""

import json
import os
import re

from .checks import copy_protected, failing, passed, run_checks
from .criteria import frozen, upto
from .files import Refused, changed_files, git, write
from .runs import assumed, find_run, job_file, load, phase_of, seed_of
from .settings import WHAT_WORDS
from .wording import clip, flat


def self_check(args):
    run = find_run(args.run)
    st = load(run)
    job = os.environ.get("AUTOPILOT_JOB") or "b?"
    top = _worktree()
    if os.path.realpath(top) == os.path.realpath(st["project"]):
        raise Refused("refused: self-check runs inside a builder's worktree, not in the project")
    items, _ = frozen(run, st)
    copy_protected(run, top)
    results = run_checks(run, upto(items, phase_of(st, _round(st))), top, f"{job}.self")
    score = f"self-check {job}: {passed(results)} of {len(results)} pass"
    if passed(results) < len(results):
        output = f"{os.path.join(run, 'results')}/{job}.self.<id>.txt"
        raise Refused(f"{score}; failing: {failing(results)}; output in {output}")
    return f"{score}; commit, then run finish"


def _worktree():
    return git(os.getcwd(), "rev-parse", "--show-toplevel")


def _round(st):
    """the round the builder's session was started in"""
    return int(os.environ.get("AUTOPILOT_ROUND") or st["round"])


def finish(args):
    run = find_run(args.run)
    st = load(run)
    top = _worktree()
    job = os.environ.get("AUTOPILOT_JOB") or _builder_of(st, top)
    rnd = _round(st)
    what, start = flat(args.what), flat(args.start)
    sha = git(top, "rev-parse", "HEAD")
    unfinished = _why_unfinished(st, rnd, changed_files(top), sha, what, start)
    if unfinished:
        raise Refused(f"{job}: not finished: {unfinished}")
    write(job_file(run, job, rnd, "what.json"), json.dumps({"what": what, "start": start}) + "\n")
    # the files this build changed since the round's start: the report says which only one builder's version had
    changed = git(top, "diff", "--name-only", "-z", seed_of(st, rnd), sha)  # -z: a path in another script as it is
    write(os.path.join(run, "results", f"{job}.r{rnd}.files.txt"), changed.replace("\0", "\n"))
    write(job_file(run, job, rnd, "done"), sha)
    return f"{job}: finished at {sha[:10]}; a fresh checker takes it from here, so end your turn"


def _builder_of(st, top):
    on = re.fullmatch(rf"auto/{re.escape(st['run'])}/(b\d+)", git(top, "branch", "--show-current"))
    if not on:
        raise Refused("refused: finish runs inside a builder's worktree")
    return on.group(1)


def _why_unfinished(st, rnd, changed, sha, what, start):
    if changed:
        first = clip(changed[0], 60)
        return f"{len(changed)} uncommitted change(s), first {first}; commit, then run finish again"
    if sha in (st["base"], seed_of(st, rnd)):
        return "this branch has no commit of yours yet"
    if not what or not start:
        return f'add --what "<what you built, {WHAT_WORDS} words at most>" and --start "<the command that starts it>"'
    if len(what.split()) > WHAT_WORDS:
        return f"--what is {len(what.split())} words; {WHAT_WORDS} at most"
    return ""


def assume(args):
    who = os.environ.get("AUTOPILOT_JOB") or "orchestrator"
    number = assumed(find_run(args.run), who, args.text, args.not_done)
    word, name = ("not done", "NOTDONE.md") if args.not_done else ("assumed", "ASSUMED.md")
    return f"{word}: #{number} recorded in {name}"
