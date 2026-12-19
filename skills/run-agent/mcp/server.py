#!/usr/bin/env -S uv run --script --quiet
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""run-agent as an MCP server (stdio, server name `run-agent`): what an agent does with run-agent.sh, as typed tools.

Tools: run / cancel / jobs / handoff / next. Each calls this copy's run-agent.sh (`<agent> "<prompt>"` for a run now,
--relaunch for one at a time, --cancel, --jobs, --handoff, --next) and returns the text it prints. The calling pane is the tmux pane of the parent `claude` process
(its /proc environ: TMUX, TMUX_PANE), so a run replaces the session that called the tool and a scheduled job targets
that same pane, exactly as a typed /run-agent does (the server's own TMUX/TMUX_PANE first; claude passes them on). Why a server at all: an allow rule `mcp__run-agent__*` resolves
before the auto-mode classifier reads the call, while a Bash rule only covers a command whose every part matches a
rule. Registered for every session by `claude mcp add --transport stdio --scope user run-agent -- <this file>`.
With RUN_AGENT_MCP_DEBUG=1 each start appends its environment (own TMUX/TMUX_PANE, the parent's) to
<RUN_AGENT_HOME>/mcp-env.txt.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time

from mcp.server.fastmcp import FastMCP

HERE = os.path.dirname(os.path.realpath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
sys.path.insert(0, SCRIPTS)
import jobs as jobs_mod  # noqa: E402  (the job store: RUN_AGENT_HOME or ~/.claude/run-agent)
from launch import claude_argv, claude_environ  # noqa: E402

S = os.path.join(SCRIPTS, "run-agent.sh")
# a bare clock in `at`: 10:08pm, 22:08, 9 am, "10:08 PM ET" (the form scheduled lines print), "1am tomorrow"
BARE_CLOCK_RE = re.compile(r"^\d{1,2}(:\d{2})?\s*([ap]\.?m\.?)?(\s+et)?(\s+tomorrow)?$", re.I)
T0 = time.time()

mcp = FastMCP("run-agent", instructions="Start (now or at a time), list, cancel and hand off `claude --agent` runs "
              "through run-agent. A run replaces the calling session's tmux pane.")


def _env() -> dict:
    """the server's environment plus the parent claude's pane (TMUX, TMUX_PANE) and agent (RUN_AGENT_FROM)"""
    env = dict(os.environ)
    ce = claude_environ()
    for k in ("TMUX", "TMUX_PANE", "PATH", "SHELL", "HOME"):
        if ce.get(k) and not env.get(k):
            env[k] = ce[k]
    argv = claude_argv()
    if "--agent" in argv[:-1] and not env.get("RUN_AGENT_FROM"):
        env["RUN_AGENT_FROM"] = argv[argv.index("--agent") + 1]
    return env


def _cwd() -> str:
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def _run(args: list[str], stdin: str | None = None, env: dict | None = None) -> str:
    r = subprocess.run([S, *args], capture_output=True, text=True, env=env or _env(), cwd=_cwd(), input=stdin)
    out = ((r.stdout or "") + (r.stderr or "")).rstrip("\n")
    return out or ("done" if r.returncode == 0 else f"exit {r.returncode}")


def _since_claude_start_ms() -> int:
    """ms between the parent claude process's start (/proc stat starttime) and now; -1 when unknown"""
    try:
        st = open(f"/proc/{os.getppid()}/stat", encoding="utf-8").read().rsplit(")", 1)[1].split()
        ticks = int(st[19])  # field 22, clock ticks since boot
        up = float(open("/proc/uptime", encoding="utf-8").read().split()[0])
        return int((up - ticks / os.sysconf("SC_CLK_TCK")) * 1000)
    except (OSError, ValueError, IndexError):
        return -1


def _record_env() -> None:
    os.makedirs(jobs_mod.HOME, exist_ok=True)
    ce = claude_environ()
    with open(os.path.join(jobs_mod.HOME, "mcp-env.txt"), "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} pid={os.getpid()} ppid={os.getppid()} "
                f"own TMUX={os.environ.get('TMUX', '')!r} own TMUX_PANE={os.environ.get('TMUX_PANE', '')!r} "
                f"claude TMUX_PANE={ce.get('TMUX_PANE', '')!r} CLAUDE_PROJECT_DIR={os.environ.get('CLAUDE_PROJECT_DIR', '')!r} "
                f"cwd={os.getcwd()!r} ready_ms={int((time.time() - T0) * 1000)} "
                f"since_claude_start_ms={_since_claude_start_ms()}\n")


def _when(at: str) -> str:
    """the `at` value as /run-agent time words. /run-agent reads a clock only after `at` (a bare "10:08pm" is an
    unsure word, which opens the confirm step in the caller's pane), so a bare clock gets that `at`; the ET the
    scheduled lines print is dropped (every run-agent clock is ET). Anything else passes unchanged."""
    w = at.strip()
    if BARE_CLOCK_RE.match(w):
        return "at " + re.sub(r"\s+et\b", "", w, flags=re.I)
    return w


@mcp.tool()
def run(agent: str, prompt: str = "", dir: str = "", model: str = "", effort: str = "", at: str = "",
        dry: bool = False) -> str:
    """Start `claude --agent <agent> "<prompt>"` through run-agent. Without `at` it starts now in the calling tmux
    pane, which replaces this session: the same as `run-agent.sh <agent> "<prompt>"`, returning its `running: ...`
    line (outside tmux: `not started: not in tmux`). With `at` (the same words as /run-agent, e.g. "in 10 min",
    "after window", "tomorrow 9am"; a bare clock such as "10:08pm" or "10:08 PM ET" is read as at that clock) it
    schedules the run and returns the `scheduled #N ...` line. dir = folder to start in; dry=True only prints what
    would run. model = fable | opus | sonnet | haiku or a full id such as claude-opus-5-5 (passed unchanged);
    effort = low | medium | high | xhigh | max. Both reach claude as real --model/--effort flags, now and with `at`
    (the job stores them). Any other value is dropped: the run starts on the agent's default and the returned line
    ends `ignored: effort "<v>" (started on <default>)`.
    Start folder, now and with `at` (the job stores it at booking): `dir` when given, used as named; else the
    nearest folder at or above this session's folder that holds plans/ (from inside plans/, its parent), never
    ~/files or above; else the git root, unless that is ~/files or ~; else this session's folder. The session is
    named after that folder; when it is not this session's folder the returned line ends `started in <folder> (you
    were in <this folder>)`, both relative to ~/files."""
    flags = (["--model", model] if model else []) + (["--effort", effort] if effort else [])
    if not at:
        args = [agent] + ([prompt] if prompt else []) + (["--cwd", dir] if dir else []) + (["--dry-run"] if dry else [])
        if flags:
            args += ["--", *flags]
        env = _env()
        if not dry and not (env.get("TMUX") and env.get("TMUX_PANE")):
            return "not started: not in tmux"
        return _run(args, env=env)
    words = [agent]
    if prompt:
        words.append('"' + prompt.replace('"', "'") + '"')
    if dir:
        words += ["in", dir]
    words.append(_when(at))
    if dry:
        words.append("dry")
    # the time is loose words (parsed once); model and effort stay real flags after `--`, as without `at`
    return _run(["--relaunch", " ".join(words)] + (["--", *flags] if flags else []))


@mcp.tool()
def cancel(id: int) -> str:
    """Cancel pending run-agent job #id (any job, whoever made it). Returns run-agent's `cancelled #id` line."""
    return _run(["--cancel", str(id)])


@mcp.tool()
def jobs() -> str:
    """List the pending run-agent jobs (id, command, time, runner state)."""
    return _run(["--jobs"])


@mcp.tool()
def handoff(prompt: str, done: str, in_progress: str, next: str, model: str = "", effort: str = "") -> str:
    """Usage-limit handoff: schedule `claude --agent worker "<prompt>"` after the usage window in the calling pane,
    append a "Stopped at usage limit" section (Done / In progress / Next) to plans/WORKER_NOTES.md and commit the
    changes to files git already tracks as WIP (title cut to 72 characters). It never runs git init and adds no new
    file: new files are named after "left uncommitted:" on the Commit: line and in the note, and a folder with no
    repo gets "Commit: no git (the worker makes the repo at its start)". Returns the Note: / Commit: / Relaunch:
    lines."""
    args = ["--handoff", "worker", prompt]
    flags = []
    if model:
        flags += ["--model", model]
    if effort:
        flags += ["--effort", effort]
    if flags:
        args += ["--", *flags]
    text = f"Done: {done}\nIn progress: {in_progress}\nNext: {next}\n"
    return _run(args, stdin=text)


@mcp.tool()
def next(agent: str, prompt: str = "") -> str:
    """The closing next step an agent ends its turn with: returns the two lines `run-agent.sh --next <agent>
    ["<prompt>"]` prints (a sentence, then the `/run-agent` line) for the agent to print as they are. It starts
    nothing; to start that agent now, call `run`. agent = worker | evaluator | planner | helper."""
    return _run(["--next", agent] + ([prompt] if prompt else []))


if __name__ == "__main__":
    if os.environ.get("RUN_AGENT_MCP_DEBUG") == "1":
        _record_env()
    mcp.run()
