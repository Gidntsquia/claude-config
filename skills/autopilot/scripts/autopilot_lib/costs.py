"""What a run cost and how long it took, from the logs of its jobs and the transcripts of its interactive sessions."""

import datetime
import glob
import json
import os
import re
import time

from .files import read_lines
from .jobs import LOG_NAME, exists, job_pid
from .runs import job_file

TOKEN_KINDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def tokens_of(usage):
    return sum(int(usage.get(kind) or 0) for kind in TOKEN_KINDS)


def ledger(run, st):
    """fold the logs of ended headless jobs into st["jobs"]; True when something changed"""
    jobs = st.setdefault("jobs", {})
    changed = False
    for name, path in _logs(run):
        log = LOG_NAME.fullmatch(os.path.basename(path))
        ended = os.path.exists(job_file(run, log["job"], log["round"], "done")) or not exists(
            job_pid(run, log["job"], log["round"])
        )
        if ended and not _is_read(jobs.get(name), path):
            jobs[name] = log_cost(path)
            changed = True
    return changed


def all_costs(run, st):
    """what every file in logs/ cost: the ledger's entry when the log has not changed, else read now"""
    known = st.get("jobs") or {}
    return [known[name] if _is_read(known.get(name), path) else log_cost(path) for name, path in _logs(run)]


def _logs(run):
    paths = sorted(glob.glob(os.path.join(run, "logs", "*.log")))
    return [(os.path.basename(path)[: -len(".log")], path) for path in paths]


def _is_read(entry, path):
    # entries of older runs have no "results"; their logs are read again
    return bool(entry) and "results" in entry and entry.get("size") == os.path.getsize(path)


def log_cost(path):
    """what one job log says the session cost: its `result` lines (one per start; a job stopped at the usage limit
    has several), or, for a session killed before its result, the usage of each message once"""
    cost = {"size": os.path.getsize(path), "dollars": 0.0, "seconds": 0.0, "turns": 0, "tokens": 0, "model": ""}
    cost["results"] = 0
    messages = {}
    for event in _events(path):
        kind = event.get("type")
        if kind == "system" and event.get("model"):
            cost["model"] = str(event["model"])
        elif kind == "assistant":
            message = event["message"]
            messages[message["id"]] = tokens_of(message.get("usage") or {})
            cost["model"] = cost["model"] or str(message.get("model") or "")
        elif kind == "result":
            cost["results"] += 1
            cost["dollars"] += float(event.get("total_cost_usd") or 0)
            cost["seconds"] += float(event.get("duration_ms") or 0) / 1000
            cost["turns"] += int(event.get("num_turns") or 0)
            cost["tokens"] += tokens_of(event.get("usage") or {})
            cost["model"] = cost["model"] or min(event.get("modelUsage") or {}, default="")
    if not cost["results"]:
        cost["tokens"] = sum(messages.values())
    cost["dollars"], cost["seconds"] = round(cost["dollars"], 4), round(cost["seconds"], 1)
    return cost


def _events(path):
    """the JSON lines of a job's log, between which stand the script's own notes and claude's plain messages"""
    with open(path, encoding="utf-8", errors="replace") as file:
        for line in file:
            if not line.startswith("{"):
                continue
            try:
                yield json.loads(line)
            except ValueError:  # the last line of a session that was killed
                continue


def interactive_tokens(project, since, until):
    """tokens of the project's interactive sessions (the director, the orchestrator and their subagents) between two
    times, each message id once. Headless jobs run in other folders, so their logs are not under this one."""
    folder = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", project))
    used = {}
    for path in glob.glob(os.path.join(folder, "**", "*.jsonl"), recursive=True):
        if os.path.getmtime(path) < since:
            continue
        for message, tokens in _transcript_tokens(path, since, until):
            used[message] = max(tokens, used.get(message, 0))
    return sum(used.values())


def _transcript_tokens(path, since, until):
    with open(path, encoding="utf-8", errors="replace") as file:
        found = (_message_tokens(line, since, until) for line in file if '"usage"' in line)
        yield from filter(None, found)


def _message_tokens(line, since, until):
    """(message id, tokens) of a transcript's line; None when it is no assistant message of that time"""
    try:
        event = json.loads(line)
        if event["type"] != "assistant":
            return None
        when = datetime.datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()
        message, tokens = event["message"]["id"], tokens_of(event["message"]["usage"])
    except (ValueError, KeyError, TypeError):  # a line still being written, or one that only quotes "usage"
        return None
    return (message, tokens) if since <= when <= until else None


def dollars_of(jobs):
    """the dollars of every session: a session with a result line cost what the line says; one that ended without
    (killed, or crashed) is priced from its tokens at the dollars a token of the run's sessions on the same model
    (of all its sessions when none ran on that model)"""
    priced = [job for job in jobs if job["results"] and job["tokens"]]

    def rate(model):
        alike = [job for job in priced if job["model"] == model] or priced
        tokens = sum(job["tokens"] for job in alike)
        return sum(job["dollars"] for job in alike) / tokens if tokens else 0.0

    return sum(job["dollars"] if job["results"] else job["tokens"] * rate(job["model"]) for job in jobs)


def figures(run, st):
    """the run's cost and time: dollars and tokens of every file in logs/, asking (created to start), waiting (start
    to the first launch, plus waits for the usage reset), working (first launch to the kept build, less those
    waits), the whole run, builder sessions started. The run a report compares with goes through this same code."""
    now = st.get("reported_at") or time.time()
    created = st.get("created") or st.get("started") or now
    started = st.get("started") or now
    launched = st.get("launched") or _first_launch(run, started)
    finished = st.get("finished") or now
    waits = min(_limit_waits(run), max(0.0, finished - launched))
    jobs = all_costs(run, st)
    return {
        "run": st.get("run", ""),
        "dollars": round(dollars_of(jobs), 2),
        "tokens": sum(job["tokens"] for job in jobs) + interactive_tokens(st["project"], created, now),
        "asking_s": int(max(0, started - created)),
        "waiting_s": int(max(0, launched - started) + waits),
        "working_s": int(max(0, finished - launched - waits)),
        "wall_s": int(max(0, finished - created)),
        "started": len(glob.glob(os.path.join(run, "jobs", "b*.r*.pid"))),
        "kept": 1 if st.get("kept_sha") or st.get("merged") else 0,
    }


def _first_launch(run, started):
    """when the first builder of a run started that is older than state.json's `launched`"""
    starts = [os.path.getmtime(path) for path in glob.glob(os.path.join(run, "jobs", "b*.r1.pid"))]
    return min([start for start in starts if start >= started] or [started])


def _limit_waits(run):
    """seconds spent waiting for usage resets; jobs that waited for the same reset count once"""
    waits = {}
    for line in read_lines(os.path.join(run, "jobs", "limit.log")):
        _, _, stopped_at, _, until = line.split()  # "b1 r2 <epoch> until <epoch>"
        waits.setdefault(until, max(0.0, float(until) - float(stopped_at)))
    return sum(waits.values())
