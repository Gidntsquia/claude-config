"""The scheduled runs on disk, under ~/.claude/run-agent/ (RUN_AGENT_HOME in its place).

jobs/<id>.json      a run still to start
done/<id>.json      one that ended: started, skipped, failed or cancelled
logs/<id>.log       what its runner printed; empty unless something went wrong
jobs.log            one line for each ending
failures-seen       the epoch up to which failures were shown to a person
"""

import contextlib
import json
import os
import sys

from clock import now_ts, stamp

HOME = os.environ.get("RUN_AGENT_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "run-agent")
JOBS = os.path.join(HOME, "jobs")
DONE = os.path.join(HOME, "done")
LOGS = os.path.join(HOME, "logs")
LOG = os.path.join(HOME, "jobs.log")
SEEN = os.path.join(HOME, "failures-seen")
KEEP_DAYS = 30


def refuse_real_store():
    """Under RUN_AGENT_TEST=1 only a scratch store will do: RUN_AGENT_HOME set, and outside ~/.claude."""
    if os.environ.get("RUN_AGENT_TEST") != "1":
        return
    real = os.path.realpath(os.path.expanduser("~/.claude")) + os.sep
    if not os.environ.get("RUN_AGENT_HOME") or (os.path.realpath(HOME) + os.sep).startswith(real):
        print("test mode: refusing the real job store", file=sys.stderr)
        sys.exit(2)


def ensure():
    for folder in (JOBS, DONE, LOGS):
        os.makedirs(folder, exist_ok=True)


def job_path(jid):
    return os.path.join(JOBS, f"{jid}.json")


def done_path(jid):
    return os.path.join(DONE, f"{jid}.json")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load(jid):
    return read_json(job_path(jid))


def write_beside(path, job):
    """The job in a file next to <path>; the name holds this process's id, so two writers never share one."""
    beside = f"{path}.{os.getpid()}.tmp"
    with open(beside, "w", encoding="utf-8") as f:
        json.dump(job, f, indent=1, ensure_ascii=False)
    return beside


def save(job):
    path = job_path(job["id"])
    os.replace(write_beside(path, job), path)


def ids_in(folder):
    """A file not named by a number is no job."""
    return [int(name[:-5]) for name in os.listdir(folder) if name.endswith(".json") and name[:-5].isdigit()]


def pending():
    """The ids of the runs still to start, lowest first."""
    ensure()
    return sorted(ids_in(JOBS))


def create(job):
    """Save a new job under an id no other process holds. Several callers scheduling in the same second (three
    lanes at one limit) each read the same highest id; os.link fails when the file is there, so the loser takes
    the next id instead of overwriting the winner's job."""
    ensure()
    while True:
        job["id"] = max(ids_in(JOBS) + ids_in(DONE), default=0) + 1
        beside = write_beside(job_path(job["id"]), job)
        try:
            os.link(beside, job_path(job["id"]))
            return job
        except FileExistsError:
            continue
        finally:
            os.unlink(beside)


def is_waiting(job):
    """An agent's run whose pane was gone at its time waits for a window to be opened."""
    return str(job.get("waiting", "")) == "1"


def alive(pid):
    """Is pid a live runner.sh? After a reboot or WSL restart the pid can belong to something else, so the command
    line must name runner.sh."""
    if not pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    if os.path.isdir("/proc"):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                return b"runner.sh" in f.read()
        except FileNotFoundError:
            return False
        except OSError:
            return True
    import proc  # macOS: no /proc

    args = proc.argv(pid)
    return not args or any("runner.sh" in arg for arg in args)  # an unreadable command line counts as alive


def state(job):
    """sleeping (pid N) | waiting: no pane | errored: <last line of the runner's log> | dead"""
    if is_waiting(job):
        return "waiting: no pane"
    if alive(job.get("pid")):
        return f"sleeping (pid {job['pid']})"
    try:
        with open(os.path.join(LOGS, f"{job['id']}.log"), encoding="utf-8", errors="replace") as f:
            lines = [line.rstrip("\n") for line in f if line.strip()]
    except FileNotFoundError:
        return "dead"
    return f"errored: {lines[-1]}" if lines else "dead"


def log(jid, outcome, note="", shown=""):
    """Add the run's line to jobs.log; returns it. A run that never became a job has no file, so it brings <shown>."""
    ensure()
    for path in (done_path(jid), job_path(jid)):
        with contextlib.suppress(FileNotFoundError):
            shown = read_json(path).get("shown", "")
    line = f"{stamp(now_ts())}  #{jid}  {outcome}  {shown}" + (f"  ({note})" if note else "")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return line


def finish(jid, outcome, note=""):
    """Move the job to done/, then log it: whoever reads `failed` in jobs.log finds the run ended, not pending. What
    the runner of a failed run printed stays, until clean()."""
    ensure()
    with contextlib.suppress(FileNotFoundError):  # ended already, by a cancel or by its runner
        job = {**load(jid), "outcome": outcome, "note": note, "finished": int(now_ts())}
        os.replace(write_beside(done_path(jid), job), done_path(jid))
        os.remove(job_path(jid))
    line = log(jid, outcome, note)
    for ending in (".exit",) if outcome.startswith("failed") else (".log", ".exit"):
        with contextlib.suppress(FileNotFoundError):
            os.remove(os.path.join(LOGS, f"{jid}{ending}"))
    return line


def seen_until():
    try:
        with open(SEEN, encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except FileNotFoundError:
        return 0


def failures(mark=False):
    """A line for each run that failed or was skipped since the last mark, oldest first."""
    ensure()
    seen, found = seen_until(), []
    for jid in ids_in(DONE):
        try:
            job = read_json(done_path(jid))
        except ValueError as e:  # one broken file does not hide the other failures
            print(f"{done_path(jid)} not read: {e}", file=sys.stderr)
            continue
        outcome, finished = str(job.get("outcome", "")), int(job.get("finished") or 0)
        if finished > seen and outcome.startswith(("failed", "skipped")):
            note = f" ({job['note']})" if job.get("note") else ""
            found.append((finished, f"{stamp(finished)}  #{jid}  {outcome}{note}  {job.get('shown', '')}"))
    if mark and found:
        with open(SEEN, "w", encoding="utf-8") as f:
            f.write(f"{max(finished for finished, _ in found)}\n")
    return [line for _, line in sorted(found)]


def clean():
    """Delete what ended more than KEEP_DAYS ago; returns how many files that was."""
    ensure()
    cutoff = now_ts() - KEEP_DAYS * 86400
    old = [e.path for d in (DONE, LOGS) for e in os.scandir(d) if e.is_file() and e.stat().st_mtime < cutoff]
    for path in old:
        os.remove(path)
    return len(old)


def size_mb():
    total = 0
    for folder, _, names in os.walk(HOME):
        for name in names:
            with contextlib.suppress(FileNotFoundError):  # a run ended meanwhile
                total += os.path.getsize(os.path.join(folder, name))
    return total / (1024 * 1024)
