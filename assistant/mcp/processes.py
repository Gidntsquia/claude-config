"""The processes under a pane: Linux /proc, or ps on macOS."""

import os
import subprocess

from settings import run_agent_proc

SHELLS = {"bash", "zsh", "sh", "fish", "dash"}
SHELL_OPTIONS_WITH_VALUE = {"--rcfile", "--init-file", "-o", "+o", "-O", "+O"}

Process = tuple[str, str, list[str]]  # pid, command name, argv


class ProcessTable:
    """Every process running now with its children. One table serves any number of panes."""

    def __init__(self) -> None:
        self._names: dict[str, str] = {}
        self._children: dict[str, list[str]] = {}
        for pid, parent, name in _from_proc() if os.path.isdir("/proc/self") else _from_ps():
            self._names[pid] = name
            self._children.setdefault(parent, []).append(pid)

    def tree(self, root: str) -> list[Process]:
        """the process `root` and every descendant"""
        found = []
        todo = [root]
        while todo:
            pid = todo.pop()
            found.append((pid, self._names.get(pid, ""), run_agent_proc.argv(pid)))
            todo.extend(self._children.get(pid, []))
        return found


def only_shell_runs(pane_pid: str) -> bool:
    """True when nothing but a shell runs under the pane (the program exited, the prompt is back)"""
    return not pane_pid or is_at_prompt(ProcessTable().tree(pane_pid))


def is_at_prompt(processes: list[Process]) -> bool:
    """True when only shells run and the innermost waits for a command: `bash deploy.sh` stopped at a `read` has
    nothing but a shell's name either"""
    if any(name not in SHELLS for _, name, _ in processes):
        return False
    return not processes or not _runs_a_script(processes[-1][2])


def _runs_a_script(argv: list[str]) -> bool:
    """`bash deploy.sh` and `bash -lc '…'` do; `-bash`, `bash -l` and `bash --rcfile x -i` do not"""
    words = iter(argv[1:])
    for word in words:
        if word in SHELL_OPTIONS_WITH_VALUE:
            next(words, None)
        elif not word.startswith(("-", "+")) or ("c" in word and not word.startswith("--")):
            return True
    return False


def _from_proc() -> list[tuple[str, str, str]]:
    """(pid, parent, name) of every process"""
    rows = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
                stat = f.read()
        except OSError:
            continue  # it ended since the listing
        # "<pid> (<name>) <state> <parent> …", and the name may hold spaces and parentheses
        before, after = stat.rsplit(")", 1)
        rows.append((pid, after.split()[1], before.split("(", 1)[1]))
    return rows


def _from_ps() -> list[tuple[str, str, str]]:
    ps = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,comm="], check=False, capture_output=True, text=True)
    rows = [line.split(None, 2) for line in ps.stdout.splitlines()]
    return [(row[0], row[1], os.path.basename(row[2].strip()).lstrip("-")) for row in rows if len(row) == 3]
