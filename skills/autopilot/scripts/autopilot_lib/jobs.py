"""Jobs: the detached processes of a run. They are known by their files (pid, done, exit and wait marks, logs), so an
orchestrator that died loses nothing."""

import dataclasses
import glob
import os
import re
import subprocess
import sys
import time

from .files import read, write
from .processes import kill_group
from .runs import job_file, job_says, phase_of, save
from .settings import SCRIPTS, START
from .wording import clip, et, mins

STALL_MIN = 15
LOG_NAME = re.compile(r"(?P<job>.+)\.r(?P<round>\d+)\.a(?P<attempt>\d+)\.log")


@dataclasses.dataclass(frozen=True)
class Job:
    """one start of a job, as the job itself sees it: b<k> a builder, k<k> the checker of builder k, d the directions,
    j the judge, m the merge, g the gallery"""

    run: str
    st: dict
    name: str
    rnd: int
    attempt: int

    @property
    def k(self):
        return int(self.name[1:])

    @property
    def phase(self):
        return phase_of(self.st, self.rnd)

    @property
    def log(self):
        return log_file(self.run, self.name, self.rnd, self.attempt)

    def file(self, ext):
        return job_file(self.run, self.name, self.rnd, ext)

    def finish(self, outcome):
        write(self.file("done"), outcome)


def log_file(run, job, rnd, attempt):
    return os.path.join(run, "logs", f"{job}.r{rnd}.a{attempt}.log")


def logs_of(run, job, rnd):
    """the logs of a job's starts, oldest first"""
    paths = glob.glob(os.path.join(run, "logs", f"{job}.r{rnd}.a*.log"))
    return sorted(paths, key=lambda path: int(LOG_NAME.fullmatch(os.path.basename(path))["attempt"]))


def exists(pid):
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def alive(pid):
    """whether the process is there and is one of this skill's: a number is given out again after a restart"""
    if not exists(pid):
        return False
    shown = subprocess.run(["ps", "-p", str(pid), "-o", "args="], capture_output=True, text=True, check=False)
    return "autopilot" in shown.stdout


def job_pid(run, job, rnd):
    """the process id of the job's last start; 0 when it was never started"""
    return int(job_says(run, job, rnd, "pid") or 0)


def job_state(run, st, job, rnd):
    """(state, detail): idle, running, waiting (for the usage reset), stalled, exited (no done marker) or done"""
    if os.path.exists(job_file(run, job, rnd, "done")):
        return "done", job_says(run, job, rnd, "done")
    pid = job_pid(run, job, rnd)
    if not pid:
        return "idle", ""
    if not alive(pid):
        code = job_says(run, job, rnd, "exit")
        return "exited", f"exit {code}" if code else "killed"
    until = float(job_says(run, job, rnd, "wait") or 0)
    if until > time.time():
        return "waiting", f"usage reset {et(until)}"
    logs = logs_of(run, job, rnd)
    quiet = time.time() - os.path.getmtime(logs[-1]) if logs else 0
    if quiet >= stall_min(st) * 60:
        return "stalled", f"silent {mins(quiet)}"
    return "running", f"quiet {mins(quiet)}"


def stall_min(st):
    """minutes of silence after which a running job counts as stalled"""
    return float(os.environ.get("AUTOPILOT_STALL_MIN") or st.get("stall_min") or STALL_MIN)


def kill_job(run, job, rnd):
    pid = job_pid(run, job, rnd)
    if pid and alive(pid):
        kill_group(pid)


def spawn(run, st, job, restart=False):
    """start a job of the present round in a process group of its own; the words for what happened"""
    rnd = st["round"]
    state, detail = job_state(run, st, job, rnd)
    if state == "done":
        return f"{job}: already done ({clip(detail, 40)})"
    if state in ("running", "waiting") and not restart:
        return f"{job}: already running ({detail})"
    if state != "idle" and not restart:
        return f"{job}: {state} ({detail}); add --restart to start it again"
    if state != "idle":
        kill_job(run, job, rnd)
        _count_restart(run, st, f"{job}.r{rnd}")
    for ext in ("exit", "wait"):
        if os.path.exists(job_file(run, job, rnd, ext)):
            os.remove(job_file(run, job, rnd, ext))
    attempt = len(logs_of(run, job, rnd)) + 1
    log = log_file(run, job, rnd, attempt)
    pid = _start(run, st, (job, str(rnd), str(attempt)), log)
    write(job_file(run, job, rnd, "pid"), str(pid))
    word = "started" if state == "idle" else "restarted"
    return f"{job}: {word} (pid {pid}, attempt {attempt}, log {os.path.relpath(log, st['project'])})"


def _count_restart(run, st, job):
    st["restarts"] = st.get("restarts", 0) + 1
    of_job = st.setdefault("restarted", {})
    of_job[job] = of_job.get(job, 0) + 1
    save(run, st)


def _start(run, st, job, log):
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "ab") as out:
        child = subprocess.Popen(
            [sys.executable, "-c", START, SCRIPTS, "_job", run, *job],
            cwd=st["project"],
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    return child.pid


def limit_until(run):
    """the time the usage limit a job ran into ends; 0 when none did"""
    return float(read(os.path.join(run, "jobs", "limit")).strip() or 0)
