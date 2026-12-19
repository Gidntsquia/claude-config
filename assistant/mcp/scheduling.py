"""The work behind assistant_schedule and assistant_jobs."""

import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import time
from typing import Literal

from folders import make_project, project_name
from launches import log_launch
from models import Job, JobsResult, ScheduleResult
from projects import resolve_project
from settings import HOME, LOG_TSV, run_agent_jobs, run_agent_launch, run_agent_parse
from times import clock, day_and_time, eastern
from tmux import claude_env, pane_by_id


def run_env(pane_id: str, human: bool) -> dict:
    env = claude_env()
    if pane_id:
        env["TMUX_PANE"] = pane_id
    if human:
        env["RUN_AGENT_HUMAN"] = "1"
    env.pop("RUN_AGENT_FROM", None)
    return env


def schedule(agent: str, prompt: str, project: str, flags: str, at: str, pane_id: str) -> ScheduleResult:
    if not agent or not re.match(r"^[\w.-]+$", agent):
        raise ValueError(
            'agent must be a name like worker; example: assistant_schedule(agent="worker", at="after window", pane_id="%7")'
        )
    res = resolve_project(project)
    if res["candidates"]:
        return ScheduleResult(
            scheduled=False, line="", note=res["note"] + "; candidates: " + ", ".join(res["candidates"])
        )
    path = res["path"]
    if not path and pane_id:
        row = pane_by_id(pane_id)
        if row is None:
            raise ValueError(f'no pane {pane_id}; ids come from assistant_panes, e.g. pane_id="%7"')
        path = row["cwd"]
    path = path or os.getcwd()
    at_words = at.strip() or "after window"
    at_words = re.sub(r"^after the window( resets?)?$", "after window", at_words, flags=re.I)
    if re.match(r"^\d{1,2}(:\d{2})?\s*(am|pm)$", at_words, re.I):
        at_words = "at " + at_words
    raw = f"{agent} {shlex.quote(prompt) if prompt else ''} {at_words}".strip()
    try:
        d = run_agent_launch.parse(raw)
    except Exception as e:  # noqa: BLE001
        raise ValueError(f'run-agent could not parse {raw!r}: {e}; example: at="after window" or at="at 3pm"') from e
    if not d.get("at"):
        raise ValueError(
            f"run-agent found no time in {at!r} (unsure: {d.get('unsure')}); use 'after window', 'at 3pm', 'in 2 hours'"
        )
    args = run_agent_launch.run_args(d)
    if "--" in args:
        k = args.index("--")
        args = args[:k] + ["--cwd", path] + args[k:]
    else:
        args += ["--cwd", path]
    fl = shlex.split(flags) if flags else []
    if fl:
        args += ([] if "--" in args else ["--"]) + fl
    if not pane_id:
        k = args.index("--cwd")
        args = args[:k] + ["--target", "window"] + args[k:]
    if not os.path.isdir(path):
        make_project(path)
    r = subprocess.run(
        [run_agent_launch.S_REAL, *args], capture_output=True, text=True, cwd=path, env=run_env(pane_id, not pane_id)
    )
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    line = next((ln for ln in out.split("\n") if ln.startswith("scheduled #")), "")
    m = re.match(r"scheduled #(\d+):", line)
    log_launch(pane_id or "-", agent, path, line or out)
    if not m:
        return ScheduleResult(
            scheduled=False, line=out, project=path, note="run-agent did not schedule; its output is in `line`"
        )
    when = re.search(r" at ([^()]*?)(?: ET)?\s*(?:\(|$)", line)
    say = f"#{m.group(1)} starts {project_name(path)}'s {agent} at {when.group(1).strip() if when else d.get('at_shown', '')}"
    # a start on the weekly reset says so itself: the reply needs no second time
    reset = usage_resets()["weekly"]
    wk = clock(eastern(reset)) if reset and 0 < reset - time.time() < 86400 else ""
    if when and wk and when.group(1).strip().endswith(wk):
        say += ", when the weekly limit resets"
    return ScheduleResult(
        scheduled=True,
        line=line,
        job_id=int(m.group(1)),
        pane_id=pane_id,
        run_at_et=d.get("at_shown", ""),
        command=d.get("command", ""),
        project=path,
        say=say,
    )


USAGE_CACHE = os.path.join(os.path.dirname(LOG_TSV), "usage.json")


def usage_resets() -> dict:
    """{five_hour, weekly: epoch or None, note}: the reset times of the 5-hour window and the weekly limit, from the
    same OAuth usage endpoint run-agent's parse.fetch_reset reads (it keeps only five_hour; the reply also carries
    seven_day.resets_at). RUN_AGENT_USAGE_FILE (a JSON file) stands in for the API; the answer is cached 10 minutes
    because the endpoint answers 429 when asked often. The harness never calls the network."""
    import urllib.request

    path = os.environ.get("RUN_AGENT_USAGE_FILE")
    data, src = None, ""
    try:
        if path:
            data, src = json.load(open(path, encoding="utf-8")), path
        elif os.environ.get("ASSISTANT_TEST_SOCKET"):
            return {
                "five_hour": None,
                "weekly": None,
                "note": "usage not read under the test harness (no RUN_AGENT_USAGE_FILE)",
            }
        else:
            try:
                c = json.load(open(USAGE_CACHE, encoding="utf-8"))
                if time.time() - c.get("saved", 0) < 600:
                    data, src = c["data"], "the usage endpoint (cached)"
            except (OSError, ValueError, KeyError):
                pass
            if data is None:
                tok = json.load(open(os.path.join(HOME, ".claude", ".credentials.json"), encoding="utf-8"))[
                    "claudeAiOauth"
                ]["accessToken"]
                req = urllib.request.Request(
                    "https://api.anthropic.com/api/oauth/usage",
                    headers={"Authorization": f"Bearer {tok}", "anthropic-beta": "oauth-2025-04-20"},
                )
                with urllib.request.urlopen(req, timeout=10) as r:
                    data = json.load(r)
                src = "the usage endpoint (api.anthropic.com/api/oauth/usage)"
                try:
                    os.makedirs(os.path.dirname(USAGE_CACHE), exist_ok=True)
                    json.dump({"saved": time.time(), "data": data}, open(USAGE_CACHE, "w", encoding="utf-8"))
                except OSError:
                    pass
    except Exception as e:  # noqa: BLE001
        five = None
        try:
            five = json.load(open(run_agent_parse.cache_path(), encoding="utf-8")).get("reset")
        except (OSError, ValueError):
            pass
        return {
            "five_hour": five if five and five > time.time() else None,
            "weekly": None,
            "note": f"weekly reset not readable ({type(e).__name__}: {str(e)[:80]}); the 5-hour time is run-agent's cached one",
        }

    def ep(key: str):
        v = data.get(key) if isinstance(data, dict) else None
        try:
            return datetime.datetime.fromisoformat(v["resets_at"].replace("Z", "+00:00")).timestamp(), v.get(
                "utilization"
            )
        except (TypeError, KeyError, ValueError, AttributeError):
            return None, None

    (five, fu), (week, wu) = ep("five_hour"), ep("seven_day")
    used = ", ".join(f"{n} {int(u)}% used" for n, u in (("5-hour", fu), ("week", wu)) if u is not None)
    return {
        "five_hour": five,
        "weekly": week,
        "note": f"from {src}"
        + (f"; {used}" if used else "")
        + ("" if week else "; no seven_day.resets_at in the reply"),
    }


def _recent_jobs(n: int = 8) -> list[str]:
    try:
        lines = [ln.rstrip() for ln in open(run_agent_jobs.LOG, encoding="utf-8", errors="replace") if ln.strip()]
    except (OSError, AttributeError):
        return []
    return [ln[:260] for ln in lines[-n:]]


def scheduled_jobs(action: Literal["list", "cancel"], job_id: str) -> JobsResult:
    jobs_py = run_agent_jobs.__file__
    if action == "cancel":
        if not str(job_id).strip():
            raise ValueError('cancel needs job_id, e.g. assistant_jobs(action="cancel", job_id="12")')
        r = subprocess.run(
            [sys.executable, jobs_py, "cancel", str(job_id).lstrip("#")],
            capture_output=True,
            text=True,
            env=claude_env(),
        )
        out = (r.stdout + r.stderr).strip()
        if r.returncode:
            raise ValueError(
                f"could not cancel #{job_id}: {out}; list jobs with assistant_jobs() and pass one of its ids"
            )
        cancelled = out
    else:
        cancelled = ""
    rows = []
    for jid in run_agent_jobs.pending():
        try:
            j = run_agent_jobs.load(jid)
        except Exception:  # noqa: BLE001
            continue
        rows.append(
            Job(
                job_id=jid,
                command=j.get("shown", ""),
                run_at_et=run_agent_parse.fmt_et(j["run_at"]),
                at_text=j.get("at_text", ""),
                pane_id=("" if j.get("target") else j.get("pane", "") or ""),
                cwd=j.get("cwd", ""),
                agent=j.get("agent", ""),
                runner=run_agent_jobs.state(j),
            )
        )
    r = subprocess.run([sys.executable, jobs_py, "list"], capture_output=True, text=True, env=claude_env())
    u = usage_resets()
    return JobsResult(
        action=action,
        jobs=rows,
        listing=(r.stdout + r.stderr).strip(),
        cancelled=cancelled,
        recent=_recent_jobs(),
        usage_note=u["note"],
        five_hour_reset_et=run_agent_parse.fmt_et(u["five_hour"]) if u["five_hour"] else "",
        weekly_reset_et=day_and_time(u["weekly"]) if u["weekly"] else "",
    )
