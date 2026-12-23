"""Claude's process files, <sessions-dir>/<pid>.json: which sessions run now, in which pane, and what they are doing.

Claude deletes its file when it ends, also on the signal of an orderly shutdown; one left behind means it was killed.
"""

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

HOME_FOLDER = Path.home() / ".claude/sessions"


@dataclass
class ClaudeProcess:
    pid: int
    started: str  # the process's start time, so that a pid used again is told apart
    session: str
    name: str
    agent: str
    status: str  # idle | busy | waiting | shell
    pane: str  # the tmux pane id, or ""
    interactive: bool
    written: float

    @property
    def shown_name(self):
        return self.name or self.agent or self.session[:8]


def read_process(path):
    """The process of a file, or None for a file that is gone or holds something else."""
    try:
        written = path.stat().st_mtime
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:  # its session has just ended
        return None
    except (OSError, ValueError) as error:
        print(f"restore-sessions: process file left out: {path}: {error}", file=sys.stderr)
        return None
    if not isinstance(data, dict) or not data.get("sessionId") or not str(data.get("pid")).isdigit():
        return None
    entrypoint = data.get("entrypoint") or "cli"
    return ClaudeProcess(
        pid=int(data["pid"]),
        started=str(data.get("procStart")),
        session=data["sessionId"],
        name=data.get("name") or "",
        agent=data.get("agent") or "",
        status=data.get("status") or "",
        pane=(data.get("tmux") or "").rpartition(".")[2],
        interactive=data.get("kind", "interactive") == "interactive" and entrypoint.startswith("cli"),
        written=written,
    )


def read_processes(folder):
    """One ClaudeProcess per file, dead ones too."""
    found = (read_process(path) for path in sorted(folder.glob("*.json")))
    return [process for process in found if process]


def stat_fields(pid):
    """The fields of /proc/<pid>/stat after the program's name: state, parent, ..."""
    try:
        return Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace").rsplit(")", 1)[1].split()
    except OSError:
        return []


def is_alive(process):
    """It still runs: the same pid with the same start time."""
    if not os.path.isdir("/proc/self"):  # macOS: Claude writes the start as `ps` gives it, in UTC
        command = ["ps", "-o", "lstart=", "-p", str(process.pid)]
        env = {**os.environ, "TZ": "UTC", "LC_ALL": "C"}
        started = subprocess.run(command, check=False, capture_output=True, text=True, env=env).stdout.split()
        return bool(started) and (":" not in process.started or started == process.started.split())
    fields = stat_fields(process.pid)
    return bool(fields) and fields[19] == process.started


def descends_from(pid, ancestor):
    while pid > 1:
        if pid == ancestor:
            return True
        fields = stat_fields(pid)
        pid = int(fields[1]) if fields else 0
    return False


def runs_in(process, pane):
    """Whether it runs in this LivePane. Pane ids repeat between tmux servers, so its parents are looked at too."""
    if process.pane and process.pane != pane.id:
        return False
    if not os.path.isdir("/proc/self"):
        return bool(process.pane)
    return descends_from(process.pid, int(pane.pid))


def running_claudes():
    """Every interactive Claude that runs now. Tests put files of their own in $RS_SESSIONS."""
    folders = {HOME_FOLDER, Path(os.environ.get("RS_SESSIONS") or HOME_FOLDER)}
    return [
        process for folder in folders for process in read_processes(folder) if process.interactive and is_alive(process)
    ]
