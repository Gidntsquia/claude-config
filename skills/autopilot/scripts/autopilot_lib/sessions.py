"""The claude sessions of a round: the builders, the direction-setter and the judge, with the prompts they get."""

import contextlib
import os
import re
import shlex
import shutil

from .checks import clean_checkout
from .claude import at_cost_cap, at_work, note, run_claude
from .criteria import in_words, n_phases, phase_no, upto
from .directions import direction, directions_wrong, origin, phase_directive
from .files import git, read, write
from .findings import check_file, clean_builds
from .runs import branch, caps, done_commit, job_file, phase_of, phase_round, round_rec, seed_of, wt
from .settings import SH, WHAT_WORDS


def build(job, items):
    prompt = _builder_prompt(job, items)
    _, result = run_claude(job, "builder", prompt, wt(job.st, job.name))
    if at_cost_cap(result) and not os.path.exists(job.file("done")):
        note(f"{job.name}: the session ended at its cost cap of ${caps(job.st)[0]:g} before finish; out of this round")
        write(job.file("dropped"), "cost cap")


def _builder_prompt(job, items):
    run, st, k, rnd, phase = job.run, job.st, job.k, job.rnd, job.phase
    script = shlex.quote(SH)
    kept, number = round_rec(st, rnd).get("from"), phase_round(st, rnd)
    start = f"build {kept}'s commit" if kept else "commit"
    lead = found = ""
    if number > 1:
        found = read(os.path.join(run, "findings", f"b{k}.r{rnd - 1}.md")).strip()
        if kept:
            lead = (
                f"This round goes on from {kept}'s build, so every builder now follows the direction that build "
                "was made by, and settles what is open on it:\n\n"
            )
    way = direction(run, phase, origin(st, k, rnd)).get("text") or "none given"
    prompt = (
        f"Run {st['run']}, builder b{k} of {st['builders']}, phase {phase} of {n_phases(items)}, round {number}. "
        f"This folder is your worktree, on branch {branch(st, k)}, started from {start} {seed_of(st, rnd)[:10]}.\n\n"
        f"{phase_directive(run, phase)}"
        f"## Your direction\n\n{lead}{way}\n\n"
        f"## Criteria of phases 1 to {phase}\n\n"
        "Each is decided by its check, run from the top of this folder in a clean checkout.\n\n"
        f"{in_words(upto(items, phase))}\n\n"
        f"## Commands\n\n- `{script} self-check` runs every check here and prints which fail.\n"
        f'- `{script} finish --what "<what you built, {WHAT_WORDS} words at most>" --start "<the command that starts '
        'it>"` records your committed work as done; run it last. The user reads both first, and the checker fails a '
        "build where either is untrue.\n"
        f'- `{script} assume "<text>"` records a refused action or a point you settled yourself; add `--not-done` for '
        "a part of the directive you left unbuilt.\n"
    )
    if found:
        prompt += f"\n## Findings from round {number - 1}\n\n{found[:12000]}\n"
    if job.attempt > 1:
        prompt += (
            "\nYou were started again after a stall or a crash: read `git status` and `git log` first, then go on.\n"
        )
    return prompt


def set_directions(job, items):
    """one session writes a direction per builder for the phase that starts; equal directions start it once more,
    and a second set that is not different stops the run"""
    number = job.st["builders"]
    folder = os.path.join(job.run, "directions", f"p{job.phase}")
    os.makedirs(folder, exist_ok=True)
    prompt = _directions_prompt(job, items, folder)
    with contextlib.ExitStack() as stack:
        with at_work(job.log):
            cwd = stack.enter_context(clean_checkout(job.st, "dir", seed_of(job.st, job.rnd)))
        _, result = run_claude(job, "direction-setter", prompt, cwd)
        if not result:  # claude did not start, or was killed before its result: the job reads as exited
            return
        wrong = directions_wrong(job.run, job.phase, number)
        if wrong:
            note(f"d: the directions were not accepted ({wrong}); the session starts once more")
            prompt += f"\n## Your first directions were not accepted\n\n{wrong}. Write every file again.\n"
            _, result = run_claude(job, "direction-setter", prompt, cwd)
            if not result:
                return
            wrong = directions_wrong(job.run, job.phase, number)
    if wrong:
        note(f"d: the directions were not accepted a second time ({wrong}); the run stops")
        write(job.file("failed"), wrong)
    else:
        job.finish(f"{number} directions")


def _directions_prompt(job, items, folder):
    st, phase, number = job.st, job.phase, job.st["builders"]
    held = f"the version kept in phase {phase - 1}" if phase > 1 else "the commit the run started from"
    return (
        f"Run {st['run']}, phase {phase} of {st.get('phases') or phase}: write one direction for each of the {number} "
        f"builder{'s' if number != 1 else ''} (b1 to b{number}) of this phase, as {folder}/b<k>.md. "
        f"This folder is a clean checkout of {held}, {seed_of(st, job.rnd)[:10]}.\n\n"
        f"{phase_directive(job.run, phase)}"
        f"## Criteria of phase {phase}\n\n{in_words([item for item in items if phase_no(item) == phase])}\n"
    )


def judge(job, items):
    run, st, rnd, phase = job.run, job.st, job.rnd, job.phase
    clean = clean_builds(run, st, rnd)
    names = ", ".join(f"b{k}" for k in clean)
    folder = os.path.join(run, "judge", f"r{rnd}")
    _lay_out_for_judge(job, items, clean, folder)
    prompt = (
        f"Run {st['run']}, phase {phase} of {st.get('phases') or phase}: {len(clean)} builds are clean (every check of "
        f"phases 1 to {phase} passes and no finding is open): {names}. This folder holds DIRECTIVE.md, criteria.md and, "
        "per build, b<k>.diff (its whole change), b<k>.stat, b<k>.checks.md (check output and what the checker said) "
        "and b<k>.direction.md (the direction it was built by). The build you keep is the one every builder starts the "
        "next phase from.\n"
    )
    said, _ = run_claude(job, "judge", prompt, folder)
    named = re.findall(r"(?mi)^\W*keep:\s*b(\d+)\b", said or "")
    if not named or int(named[-1]) not in clean:
        note("j: the judge named no build that is clean")
        return
    keep_build(run, st, rnd, int(named[-1]), names, f"## The judge's comparison\n\n{said.strip()}")


def _lay_out_for_judge(job, items, clean, folder):
    run, st, rnd = job.run, job.st, job.rnd
    os.makedirs(folder, exist_ok=True)
    shutil.copy(os.path.join(run, "DIRECTIVE.md"), os.path.join(folder, "DIRECTIVE.md"))
    write(os.path.join(folder, "criteria.md"), in_words(upto(items, job.phase)) + "\n")
    for k in clean:
        change = (st["base"], done_commit(run, k, rnd))
        way = direction(run, job.phase, origin(st, k, rnd)).get("text") or "none given"
        write(os.path.join(folder, f"b{k}.diff"), git(st["project"], "diff", *change) + "\n")
        write(os.path.join(folder, f"b{k}.stat"), git(st["project"], "diff", "--stat", *change) + "\n")
        write(os.path.join(folder, f"b{k}.direction.md"), way + "\n")
        shutil.copy(check_file(run, k, rnd), os.path.join(folder, f"b{k}.checks.md"))


def keep_only(run, st, rnd, k):
    """keep the round's one clean build without a judge"""
    reason = f"b{k} is the only clean build of the round, so no judge compared it."
    keep_build(run, st, rnd, k, f"b{k}", f"## Reason\n\nreason: {reason}\nkeep: b{k}")


def keep_build(run, st, rnd, k, clean, why):
    phase = phase_of(st, rnd)
    text = f"# Judge, run {st['run']}, phase {phase}\n\nkept: b{k}\nclean builds: {clean}\n\n{why}\n"
    # JUDGE.md is the last phase's; the report reads each phase's
    write(os.path.join(run, "JUDGE.md"), text)
    write(os.path.join(run, "judge", f"r{rnd}", "JUDGE.md"), text)
    write(job_file(run, "j", rnd, "done"), f"b{k}")
