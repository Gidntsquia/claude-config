"""The work behind assistant_schedule and assistant_jobs."""

import os
import re
import shlex
import subprocess
import sys
import time
from typing import Literal

from folders import make_project, project_name
from launch_command import is_agent_name
from launches import log_launch
from models import Job, JobsResult, ScheduleResult
from project_lookup import resolve_project
from settings import run_agent_jobs, run_agent_launch, run_agent_parse
from times import clock, day_and_time, eastern
from tmux import claude_env, pane_by_id
from usage_resets import usage_resets

AFTER_WINDOW = re.compile(r"^after the window( resets?)?$", re.I)
BARE_CLOCK = re.compile(r"^\d{1,2}(:\d{2})?\s*(am|pm)$", re.I)
SCHEDULED = re.compile(r"^scheduled #(\d+):.*$", re.M)
START_TIME = re.compile(r" at ([^()]*?)(?: ET)?\s*(?:\(|$)")


def schedule(agent: str, prompt: str, project: str, flags: str, at: str, pane_id: str) -> ScheduleResult:
    if not is_agent_name(agent):
        raise ValueError(
            "agent must be a name like worker; example: "
            'assistant_schedule(agent="worker", at="after window", pane_id="%7")'
        )
    match = resolve_project(project)
    if match.note:
        note = match.note + (f"; candidates: {', '.join(match.candidates)}" if match.candidates else "")
        return ScheduleResult(scheduled=False, line="", note=note)
    folder = match.path or _folder_of(pane_id)
    parsed = _parse(agent, prompt, at)
    if not os.path.isdir(folder):
        make_project(folder)
    done = subprocess.run(
        [run_agent_launch.S_REAL, *_run_agent_args(parsed, folder, shlex.split(flags or ""), pane_id)],
        check=False,
        capture_output=True,
        text=True,
        cwd=folder,
        env=_run_env(pane_id),
    )
    output = (done.stdout + done.stderr).strip()
    scheduled = SCHEDULED.search(output)
    log_launch(pane_id or "-", agent, folder, scheduled.group(0) if scheduled else output)
    if not scheduled:
        note = "run-agent did not schedule; its output is in `line`"
        return ScheduleResult(scheduled=False, line=output, project=folder, note=note)
    line, job_id = scheduled.group(0), int(scheduled.group(1))
    return ScheduleResult(
        scheduled=True,
        line=line,
        job_id=job_id,
        pane_id=pane_id,
        run_at_et=parsed.get("at_shown", ""),
        command=parsed.get("command", ""),
        project=folder,
        say=f"#{job_id} starts {project_name(folder)}'s {agent} at {_start_time(line, parsed)}",
    )


def _folder_of(pane_id: str) -> str:
    """the pane's folder; without a pane our own"""
    if not pane_id:
        return os.getcwd()
    row = pane_by_id(pane_id)
    if row is None:
        raise ValueError(f'no pane {pane_id}; ids come from assistant_panes, e.g. pane_id="%7"')
    return row["cwd"]


def _parse(agent: str, prompt: str, at: str) -> dict:
    """run-agent's own reading of the words, which has to find a time in them"""
    when = AFTER_WINDOW.sub("after window", at.strip() or "after window")
    if BARE_CLOCK.match(when):
        when = f"at {when}"
    words = f"{agent} {shlex.quote(prompt) if prompt else ''} {when}"
    try:
        parsed = run_agent_launch.parse(words)
    except Exception as e:  # run-agent's parser raises no class of its own
        raise ValueError(f'run-agent could not parse {words!r}: {e}; example: at="after window" or at="at 3pm"') from e
    if not parsed.get("at"):
        raise ValueError(
            f"run-agent found no time in {at!r} (unsure: {parsed.get('unsure')}); use 'after window', 'at 3pm', "
            "'in 2 hours'"
        )
    return parsed


def _run_agent_args(parsed: dict, folder: str, flags: list[str], pane_id: str) -> list[str]:
    """`--cwd` and `--target` go before the `--` that opens claude's own flags"""
    args = run_agent_launch.run_args(parsed)
    end = args.index("--") if "--" in args else len(args)
    own, claude_flags = args[:end], args[end + 1 :] + flags
    target = [] if pane_id else ["--target", "window"]
    return [*own, *target, "--cwd", folder, *(["--", *claude_flags] if claude_flags else [])]


def _run_env(pane_id: str) -> dict:
    env = claude_env()
    if pane_id:
        env["TMUX_PANE"] = pane_id
    else:
        env["RUN_AGENT_HUMAN"] = "1"
    env.pop("RUN_AGENT_FROM", None)
    return env


def _start_time(line: str, parsed: dict) -> str:
    """the time in run-agent's line; a start on the weekly reset says so itself, so the reply needs no second time"""
    found = START_TIME.search(line)
    if not found:
        return parsed.get("at_shown", "")
    when = found.group(1).strip()
    weekly = usage_resets().weekly
    if weekly and 0 < weekly - time.time() < 86400 and when.endswith(clock(eastern(weekly))):
        return f"{when}, when the weekly limit resets"
    return when


def scheduled_jobs(action: Literal["list", "cancel"], job_id: str) -> JobsResult:
    cancelled = _cancel(job_id) if action == "cancel" else ""
    resets = usage_resets()
    return JobsResult(
        action=action,
        jobs=_pending_jobs(),
        listing=_run_jobs("list")[1],
        cancelled=cancelled,
        recent=_recent_log_lines(),
        usage_note=resets.note,
        five_hour_reset_et=run_agent_parse.fmt_et(resets.five_hour) if resets.five_hour else "",
        weekly_reset_et=day_and_time(resets.weekly) if resets.weekly else "",
    )


def _cancel(job_id: str) -> str:
    if not str(job_id).strip():
        raise ValueError('cancel needs job_id, e.g. assistant_jobs(action="cancel", job_id="12")')
    code, output = _run_jobs("cancel", str(job_id).lstrip("#"))
    if code:
        raise ValueError(
            f"could not cancel #{job_id}: {output}; list jobs with assistant_jobs() and pass one of its ids"
        )
    return output


def _run_jobs(*args: str) -> tuple[int, str]:
    """run-agent's jobs.py prints its answers, so it runs as a program: (exit code, what it printed)"""
    command = [sys.executable, run_agent_jobs.__file__, *args]
    done = subprocess.run(command, check=False, capture_output=True, text=True, env=claude_env())
    return done.returncode, (done.stdout + done.stderr).strip()


def _pending_jobs() -> list[Job]:
    jobs = []
    for job_id in run_agent_jobs.pending():
        try:
            job = run_agent_jobs.load(job_id)
        except (OSError, ValueError):
            continue  # it started or was cancelled since the listing
        jobs.append(
            Job(
                job_id=job_id,
                command=job.get("shown", ""),
                run_at_et=run_agent_parse.fmt_et(job["run_at"]),
                at_text=job.get("at_text", ""),
                pane_id="" if job.get("target") else job.get("pane") or "",
                cwd=job.get("cwd", ""),
                agent=job.get("agent", ""),
                runner=run_agent_jobs.state(job),
            )
        )
    return jobs


def _recent_log_lines(count: int = 8) -> list[str]:
    try:
        with open(run_agent_jobs.LOG, encoding="utf-8", errors="replace") as f:
            lines = [line.rstrip()[:260] for line in f if line.strip()]
    except OSError:
        return []  # nothing was scheduled yet
    return lines[-count:]
