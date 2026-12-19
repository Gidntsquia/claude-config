#!/usr/bin/env python3
"""The scheduled runs as commands; job_store.py keeps them.

jobs.py write --run-at <epoch> [--<field> <value>]... -- <claude argv...>   save a run; prints <id> TAB <path>
jobs.py list | pending | failures [--mark]      for people | ids | what failed or was skipped since the last --mark
jobs.py health                                  a line for each run; exit 1 when a runner is dead or errored
jobs.py stale | waiting [<socket>]              <id> TAB future|overdue, its runner gone | ids waiting for a window
jobs.py get <id> <key>                          one field; a dot goes one level down (env.PATH)
jobs.py fields [--pid <pid>] <id> <key>...      several, each ended by a NUL; --pid records the runner's pid first
jobs.py argv <id>                               the claude command, each word ended by a NUL
jobs.py setpid <id> <pid> | set <id> <key> <value>
jobs.py done <id> <outcome> [<note>] | log <id> <outcome> [<note>]          end a run | only log a line
jobs.py log - <outcome> "" <shown>              log a run that was never saved
jobs.py cancel [<id>] | clean                   stop a run | delete what ended over 30 days ago
"""

import contextlib
import os
import signal
import sys

from clock import fmt_et, fmt_in, now_ts
from job_store import (
    DONE,
    KEEP_DAYS,
    LOG,  # noqa: F401  (the assistant reads the log through this file)
    LOGS,
    alive,
    clean,
    create,
    failures,
    finish,
    is_waiting,
    job_path,
    load,
    log,
    pending,
    refuse_real_store,
    save,
    size_mb,
    state,
)

BIG_MB = 50


def value(job, key):
    """One field as text, '' when the job has none."""
    for part in key.split("."):
        job = job.get(part, "") if isinstance(job, dict) else ""
    return "" if job is None or isinstance(job, (dict, list)) else str(job)


def options(args):
    """({field: value} of each `--field value`, the other words); all that follows `--` is other words."""
    named, rest = {}, []
    words = iter(args)
    for word in words:
        if word == "--":
            rest += words
        elif word.startswith("--"):
            named[word[2:].replace("-", "_")] = next(words)
        else:
            rest.append(word)
    return named, rest


def print_lines(lines):
    for line in lines:
        print(line)


def print_nul(values):
    print("".join(f"{value}\0" for value in values), end="")


def write(*args):
    given, argv = options(args)
    texts = ("cwd", "pane", "session", "socket", "server_pid", "agent", "folder", "target")
    job = {
        "id": 0,
        "created": int(now_ts()),
        "run_at": int(given["run_at"]),
        "until": int(given["until"]) if given.get("until") else None,
        "at_text": given.get("at_text", ""),
        "window": int(given.get("window") == "1"),
        "source": given.get("source", ""),  # of a window run: "live", or "assumed (now + 5 h)"
        **{key: given.get(key, "") for key in texts},
        "from_agent": int(given.get("from_agent") == "1"),
        "argv": argv,
        "shown": given.get("shown", ""),
        "pid": 0,
        "claude_bin": given.get("claude_bin", ""),
        "env": {name: given.get(name.lower(), "") for name in ("PATH", "HOME", "SHELL")},
        "model_default": given.get("model_default", ""),
    }
    create(job)
    print(f"{job['id']}\t{job_path(job['id'])}")


def list_jobs():
    """For people, so what failed since they last looked comes first; a person's look is remembered."""
    print_lines(failures(mark=bool(os.environ.get("RUN_AGENT_HUMAN")) or sys.stdout.isatty()))
    jobs = [load(jid) for jid in pending()]
    if not jobs:
        print("no scheduled runs")
    for job in jobs:
        model = f"  ({job['model_default']}, default)" if job.get("model_default") else ""
        source = f" {job['source']}" if job.get("source") else ""
        when = f"at {fmt_et(job['run_at'])}{source} ({job['at_text']}, {fmt_in(job['run_at'])})"
        until = f"  until {fmt_et(job['until'])}" if job.get("until") else ""
        print(f"#{job['id']}  {job['shown']}{model}  {when}{until}  [{state(job)}]")
    if size_mb() > BIG_MB:
        print(f"state dir {size_mb():.0f} MB, trim with run-agent clean")


def health():
    healthy = True
    for job in map(load, pending()):
        now = state(job)
        ok = now.startswith(("sleeping", "waiting"))
        healthy = healthy and ok
        print(f"{'ok' if ok else 'FAIL'}  #{job['id']}  {now}  {job['shown']}  at {fmt_et(job['run_at'])}")
    return 0 if healthy else 1


def stale():
    for job in map(load, pending()):
        if not is_waiting(job) and not alive(job.get("pid")):
            print(f"{job['id']}\t{'future' if job['run_at'] > now_ts() else 'overdue'}")


def waiting(socket=None):
    for job in map(load, pending()):
        if is_waiting(job) and socket in (None, job.get("socket", "")):
            print(job["id"])


def set_field(jid, key, new):
    save({**load(jid), key: new})


def fields(*args):
    given, (jid, *keys) = options(args)
    if given.get("pid"):
        set_field(jid, "pid", int(given["pid"]))
    job = load(jid)
    print_nul(text for key in keys for text in (job["argv"] if key == "argv" else [value(job, key)]))


def stop_runner(pid):
    try:
        os.killpg(pid, signal.SIGTERM)
    except ProcessLookupError:  # cancelled before setsid made it a group of its own, or just gone
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, signal.SIGTERM)


def cancel(jid=None):
    """Without an id, the one scheduled run."""
    ids = pending()
    if jid is None and len(ids) > 1:
        print("several scheduled runs; give an id:")
        print_lines(f"  #{each}" for each in ids)
        return 2
    if jid is None and not ids:
        print("no scheduled runs")
        return 2
    typed = str(ids[0]) if jid is None else jid.lstrip("#")
    if typed not in map(str, ids):
        print(f"no scheduled run #{typed}")
        return 2
    jid = int(typed)
    pid = load(jid).get("pid")
    if alive(pid):
        stop_runner(pid)
    print(finish(jid, "cancelled"))
    return 0


COMMANDS = {
    "write": write,
    "list": list_jobs,
    "pending": lambda: print_lines(pending()),
    "failures": lambda *args: print_lines(failures(mark="--mark" in args)),
    "health": health,
    "stale": stale,
    "waiting": waiting,
    "get": lambda jid, key: print(value(load(jid), key)),
    "fields": fields,
    "argv": lambda jid: print_nul(load(jid)["argv"]),
    "setpid": lambda jid, pid: set_field(jid, "pid", int(pid)),
    "set": set_field,
    "done": lambda *args: print(finish(*args)),
    "log": lambda *args: print(log(*args)),
    "cancel": cancel,
    "clean": lambda: print(f"removed {clean()} file(s) older than {KEEP_DAYS} days from {DONE} and {LOGS}"),
}


def main(argv):
    refuse_real_store()
    command = COMMANDS.get(argv[0]) if argv else None
    if not command:
        print(__doc__)
        return 2
    return command(*argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
