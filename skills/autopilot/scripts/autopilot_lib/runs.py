"""A run's folder and its state.json: finding it, reading and writing it, and what it says about rounds and builds."""

import glob
import os
import time

from .files import GitFailed, Refused, append, git, read, read_json, read_lines, write_json
from .settings import ROUNDS_CAP, SESSION_USD
from .wording import et, flat


def project_root(cwd):
    try:
        common = git(cwd, "rev-parse", "--git-common-dir")
    except (GitFailed, OSError) as error:
        raise Refused(f"refused: {cwd} is not inside a git repository") from error
    return os.path.dirname(os.path.realpath(os.path.join(cwd, common)))


def find_run(name):
    """the folder of the run `name` (an id or a path); without a name the running job's, else the only open one"""
    given = os.environ.get("AUTOPILOT_RUN_DIR")
    if not name and given:
        return given
    if name and os.path.isfile(os.path.join(name, "state.json")):
        return os.path.realpath(name)
    base = os.path.join(project_root(os.getcwd()), "plans", "auto")
    if name:
        folder = os.path.join(base, name)
        if not os.path.isfile(os.path.join(folder, "state.json")):
            raise Refused(f"no run {name} under {base}")
        return folder
    runs = [os.path.dirname(path) for path in sorted(glob.glob(os.path.join(base, "*", "state.json")))]
    unfinished = [run for run in runs if not load(run).get("reported")]
    choice = runs if len(runs) == 1 else unfinished
    if len(choice) != 1:
        raise Refused(f"name the run with --run <id>: {len(unfinished)} unfinished of {len(runs)} under {base}")
    return choice[0]


def load(run):
    st = read_json(os.path.join(run, "state.json"), None)
    if st is None:
        raise Refused(f"refused: {run} holds no state.json")
    return st


def save(run, st):
    write_json(os.path.join(run, "state.json"), st)


def round_rec(st, rnd):
    """what state.json holds on round rnd (rounds are numbered through the whole run): its phase, the commit every
    branch started at, the build that commit came from, the findings carried into it"""
    rounds = st.get("rounds") or []
    if 0 < rnd <= len(rounds):
        return rounds[rnd - 1]
    return {"phase": 1, "seed": st.get("base", ""), "from": "", "carried": []}


def seed_of(st, rnd):
    """the commit every branch started round rnd at"""
    return str(round_rec(st, rnd).get("seed") or st["base"])


def phase_of(st, rnd):
    return int(round_rec(st, rnd).get("phase") or 1)


def phase_round(st, rnd):
    """the number of round rnd inside its phase"""
    phase = phase_of(st, rnd)
    return sum(1 for rec in (st.get("rounds") or [])[:rnd] if rec.get("phase") == phase) or 1


def phase_rounds(st, phase):
    """the rounds of a phase, as numbered through the run"""
    rounds = st.get("rounds") or [{"phase": 1}]
    return [number for number, rec in enumerate(rounds, 1) if int(rec.get("phase") or 1) == phase]


def round_start(phase, seed, kept="", carried=()):
    """the record of a round that starts now: every branch at the commit `seed`, which came from the build `kept`"""
    return {"phase": phase, "seed": seed, "from": kept, "at": time.time(), "carried": list(carried)}


def next_round(st, rec):
    rnd = st["round"]
    st["rounds"] = (st.get("rounds") or [])[:rnd] + [rec]
    st["round"] = rnd + 1


def caps(st):
    """(dollars a headless session may cost, rounds a phase may have)"""
    given = st.get("caps") or {}
    return float(given.get("session") or SESSION_USD), int(given.get("rounds") or ROUNDS_CAP)


def builders(st):
    return range(1, st["builders"] + 1)


def wt_root(st):
    home = os.environ.get("AUTOPILOT_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "autopilot")
    return os.path.join(home, "wt", f"{os.path.basename(st['project'])}-{st['run']}")


def wt(st, name):
    return os.path.join(wt_root(st), name)


def branch(st, k):
    return f"auto/{st['run']}/b{k}"


def kept_branch(st):
    return f"auto/{st['run']}/kept"


def job_file(run, job, rnd, ext):
    return os.path.join(run, "jobs", f"{job}.r{rnd}.{ext}")


def job_says(run, job, rnd, ext):
    """what a job's file holds; '' when there is none"""
    return read(job_file(run, job, rnd, ext)).strip()


def done_commit(run, k, rnd):
    """the commit build k of the round was finished at; '' when it was not finished"""
    return job_says(run, f"b{k}", rnd, "done").split(" ")[0]


def kept_in(run, rnd):
    """the build kept in the round ("b2"), or ''"""
    return job_says(run, "j", rnd, "done")


def dropped(run, k, rnd):
    """whether build k is out of the round (after stalls, or a session that ended at its cost cap)"""
    return os.path.exists(job_file(run, f"b{k}", rnd, "dropped"))


def directions_due(run, st):
    """True in a phase's first round until its directions are written"""
    rnd = st.get("round", 1)
    return phase_round(st, rnd) == 1 and not os.path.exists(job_file(run, "d", rnd, "done"))


def stopped_phase(run, st):
    """the phase in which the run stopped because the direction session twice wrote directions that were not
    different (0: it did not)"""
    if st.get("stopped"):
        return int(st["stopped"])
    rnd = st.get("round", 1)
    return phase_of(st, rnd) if os.path.exists(job_file(run, "d", rnd, "failed")) else 0


def assumed(run, who, text, not_done=False):
    """add a line to ASSUMED.md, or to NOTDONE.md; the number of lines there now"""
    path = os.path.join(run, "NOTDONE.md" if not_done else "ASSUMED.md")
    before = sum(line.startswith("- ") for line in read_lines(path))
    append(path, f"- [{et()}] {who}: {flat(text)}\n")
    return before + 1
