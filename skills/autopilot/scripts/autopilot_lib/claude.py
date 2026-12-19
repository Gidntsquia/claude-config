"""One headless claude for a job: started under the session's cost cap, and again after a usage limit's reset."""

import contextlib
import json
import os
import re
import shlex
import subprocess
import sys
import threading
import time

from .files import append, write
from .jobs import limit_until
from .runs import assumed, caps
from .settings import RUN_AGENT, SH
from .wording import clip, et

LIMIT = re.compile(r"usage limit|hit your limit|limit reached|out of (extra )?usage|rate.?limit", re.I)
HEADLESS = [
    *("--permission-mode", "auto", "--permission-prompts", "none"),
    *("--output-format", "stream-json", "--verbose"),
]
WINDOW = 5 * 3600  # seconds a usage window lasts
STOPPED_AT_LIMIT = (
    "\n\nYou were stopped at the usage limit and started again: read `git status` and `git log` first, then go on."
)


def note(text):
    """a line in the job's own log"""
    print(f"autopilot: {et()} {text}", flush=True)


@contextlib.contextmanager
def at_work(log):
    """touch the job's log every 30 s while the script itself works, so only a silent claude reads as stalled"""
    over = threading.Event()

    def touch():
        while not over.wait(30):
            os.utime(log)

    threading.Thread(target=touch, daemon=True).start()
    try:
        yield
    finally:
        over.set()


def run_claude(job, agent, prompt, cwd):
    """one session of `agent` for a job: (the result text, the result event); (None, {}) when claude did not start"""
    text = prompt
    while True:
        _wait_for_reset(job)
        command = _command(job.st, agent, text)
        write(job.file("cap"), command[command.index("--max-budget-usd") + 1])
        start = os.path.getsize(job.log)
        note(f"{job.name}: claude --agent {agent} starts in {cwd}")
        try:
            with open(job.log, "ab") as out:
                code = subprocess.run(
                    command,
                    cwd=cwd,
                    env=_environment(job),
                    stdin=subprocess.DEVNULL,
                    stdout=out,
                    stderr=subprocess.STDOUT,
                    check=False,
                ).returncode
        except OSError as error:
            note(f"{job.name}: claude did not start: {error}")
            return None, {}
        result, other = _last_result(job.log, start)
        _record_refusals(job, result)
        said = str(result.get("result") or "")
        if (code == 0 and not result.get("is_error")) or not LIMIT.search(f"{said}\n{other}"):
            note(f"{job.name}: claude ended with exit {code}")
            return said, result
        _record_limit(job)
        text = prompt + STOPPED_AT_LIMIT


def at_cost_cap(result):
    """whether a session ended because it had spent what it may"""
    return "budget" in str(result.get("subtype") or "")


def _command(st, agent, text):
    extra = shlex.split(os.environ.get("AUTOPILOT_CLAUDE_FLAGS", ""))
    cap = [] if "--max-budget-usd" in extra else ["--max-budget-usd", f"{caps(st)[0]:g}"]
    claude = os.environ.get("AUTOPILOT_CLAUDE") or "claude"
    return [claude, "-p", text, "--agent", agent, *HEADLESS, *cap, *extra]


def _environment(job):
    return dict(
        os.environ,
        AUTOPILOT_RUN_DIR=job.run,
        AUTOPILOT_JOB=job.name,
        AUTOPILOT_ROUND=str(job.rnd),
        AUTOPILOT_PHASE=str(job.phase),
        AUTOPILOT_SH=SH,
    )


def _wait_for_reset(job):
    until = limit_until(job.run)
    if until <= time.time():
        return
    write(job.file("wait"), str(until))
    note(f"{job.name}: waiting for the usage reset at {et(until)}")
    while time.time() < until:
        time.sleep(min(30, max(0.2, until - time.time())))
    os.remove(job.file("wait"))


def _record_limit(job):
    until = reset_time()
    write(os.path.join(job.run, "jobs", "limit"), str(until))
    line = f"{job.name} r{job.rnd} {int(time.time())} until {int(until)}\n"
    append(os.path.join(job.run, "jobs", "limit.log"), line)
    note(f"{job.name}: usage limit; reset {et(until)}")


def reset_time():
    """epoch of the next usage-window reset, as run-agent reads it; a whole window from now when it cannot tell"""
    if os.environ.get("AUTOPILOT_RESET_IN"):
        return time.time() + float(os.environ["AUTOPILOT_RESET_IN"])
    command = [sys.executable, os.path.join(RUN_AGENT, "parse.py"), "--window-reset"]
    try:
        said = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False).stdout
        reset = float(said.split("\t")[0])
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        note(f"the usage window's reset is not known ({error}); waiting {WINDOW // 3600} hours")
        reset = 0
    return reset + 60 if reset > time.time() else time.time() + WINDOW


def _last_result(log, start):
    """(result event or {}, the other text) of what claude wrote to the log from byte `start` on"""
    with open(log, "rb") as file:
        file.seek(start)
        text = file.read().decode("utf-8", "replace")
    result, other = {}, []
    for line in text.splitlines():
        if line.startswith("autopilot:"):
            continue
        try:
            event = json.loads(line)
        except ValueError:
            other.append(line)
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
    return result, "\n".join(other[-20:])


def _record_refusals(job, result):
    for denial in result.get("permission_denials") or []:
        given = denial.get("tool_input", {})
        what = given.get("command") or given.get("file_path") or json.dumps(given)
        assumed(job.run, job.name, f"refused: {denial.get('tool_name', 'tool')} `{clip(what, 160)}`")
