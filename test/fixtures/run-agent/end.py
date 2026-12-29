"""end.py <folder>   the end of a file of run-agent tests: everything started in the folder stops, and the folder goes.

Its tmux servers (every socket in it), each process that names the folder in its command, and each run-agent runner that
sleeps in it: found by its sleep, which names no folder, and ended as a group, because a runner whose sleep alone is
killed sleeps again and writes into the folder ten minutes later. One look at the process table for all of them.
"""

import os
import shutil
import signal
import stat
import subprocess
import sys
from contextlib import suppress
from pathlib import Path


def said(*command: str) -> str:
    try:
        return subprocess.run(command, check=False, capture_output=True, encoding="utf-8", errors="replace").stdout
    except OSError:
        return ""


def sockets(top: Path) -> list[Path]:
    return [path for path in top.rglob("*") if stat.S_ISSOCK(path.lstat().st_mode)]


def working_in(top: str) -> set[int]:
    """The sleeps, shells and pythons whose working folder is in it: a runner, or a pane still scheduling one."""
    found = set()
    if os.path.isdir("/proc/self"):
        for name in filter(str.isdigit, os.listdir("/proc")):
            with suppress(OSError):
                if f"{os.readlink(f'/proc/{name}/cwd')}/".startswith(top):
                    found.add(int(name))
        return found
    pid = 0
    for line in said("lsof", "-a", "-c", "/^(sleep|bash|python.*)$/i", "-d", "cwd", "-Fpn").splitlines():
        if line.startswith("p"):
            pid = int(line[1:])
        elif line.startswith("n") and f"{line[1:]}/".startswith(top):
            found.add(pid)
    return found


def main() -> None:
    top = os.path.realpath(sys.argv[1]) + "/"
    if not os.path.basename(top[:-1]).startswith("ra."):
        sys.exit(f"end.py: not a folder of these tests: {top}")
    for socket in sockets(Path(top)):
        said("tmux", "-S", str(socket), "kill-server")
    mine = {os.getpid(), os.getppid()}
    ours, groups, commands = working_in(top) - mine, {}, {}
    for line in said("ps", "-A", "-o", "pid=,pgid=,command=").splitlines():
        pid, group, command = line.split(None, 2)
        groups[int(pid)], commands[int(pid)] = int(group), command
        if top in command and int(pid) not in mine:
            ours.add(int(pid))
    for pid in ours:
        leader = groups.get(pid)
        with suppress(OSError):
            if leader == pid or "runner.sh" in commands.get(leader, ""):  # start_runner gives each a group of its own
                os.killpg(leader, signal.SIGKILL)
            else:
                os.kill(pid, signal.SIGKILL)
    shutil.rmtree(top, ignore_errors=True)
    shutil.rmtree(top, ignore_errors=True)  # a killed process may have written into it once more


if __name__ == "__main__":
    main()
