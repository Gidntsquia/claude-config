"""The running tmux server and the programs in its panes. RS_TMUX_L=<name> means a private server (tmux -L <name>)."""

import os
import re
import subprocess
import sys
from dataclasses import dataclass

SHELLS = {"bash", "zsh", "sh", "fish", "dash"}
PANE_FORMAT = "\t".join(
    f"#{{{name}}}"
    for name in (
        "session_name",
        "window_index",
        "pane_index",
        "pane_id",
        "pane_current_command",
        "pane_pid",
        "alternate_on",
    )
)


@dataclass
class LivePane:
    session: str
    window: int
    index: int
    id: str
    command: str
    pid: str
    on_alternate_screen: bool

    @property
    def window_name(self):
        return f"{self.session}:{self.window}"


def tmux(*args):
    """What one tmux command prints, or None when it fails."""
    server = os.environ.get("RS_TMUX_L")
    # -u: outside a UTF-8 locale tmux prints a tab in a format as "_"
    command = ["tmux", "-u", *(["-L", server] if server else []), *args]
    done = subprocess.run(command, check=False, capture_output=True, text=True, errors="replace")
    return done.stdout if done.returncode == 0 else None


def list_panes():
    """Every pane of the server, or None when no server is running."""
    listing = tmux("list-panes", "-a", "-F", PANE_FORMAT)
    if listing is None:
        return None
    panes = []
    for line in listing.splitlines():
        session, window, index, pane_id, command, pid, alternate = line.split("\t")
        panes.append(LivePane(session, int(window), int(index), pane_id, command, pid, alternate == "1"))
    return panes


def base_index():
    return int(tmux("show", "-gv", "base-index") or 1)


def own_pane():
    """The id of the pane this runs in, or "" when that is on another tmux server or on none."""
    pane, server = os.environ.get("TMUX_PANE", ""), os.environ.get("TMUX", "").split(",")[0]
    if not pane or not server:
        return ""
    socket = (tmux("display", "-p", "#{socket_path}") or "").strip()
    return pane if socket and os.path.realpath(socket) == os.path.realpath(server) else ""


def write_pane_list(panes, path):
    with open(path, "w", encoding="utf-8") as out:
        for pane in panes:
            print(f"{pane.window_name}.{pane.index} {pane.command} {pane.pid}", file=out)


def child_commands(pid):
    """The command lines of the programs a pane's own process started."""
    if sys.platform == "darwin":  # its ps has no --ppid
        listing = subprocess.run(["ps", "-axo", "ppid=,args="], check=False, capture_output=True, text=True).stdout
        found = (line.split(None, 1) for line in listing.splitlines())
        return "\n".join(fields[1] for fields in found if len(fields) == 2 and fields[0] == pid)
    return subprocess.run(
        ["ps", "-o", "args=", "--ppid", pid], check=False, capture_output=True, text=True
    ).stdout.strip()


def own_command(pid):
    if sys.platform == "darwin":  # it has no /proc
        command = ["ps", "-o", "args=", "-p", pid]
        return subprocess.run(command, check=False, capture_output=True, text=True).stdout.strip()
    try:
        with open(f"/proc/{pid}/cmdline", encoding="utf-8", errors="replace") as cmdline:
            return cmdline.read().replace("\0", " ")
    except OSError:  # the process has ended
        return ""


def pet_in(pane, children):
    """The kind of the terminal-pet a pane runs, or None."""
    commands = f"{own_command(pane.pid)}\n{children}"
    if pane.command != "terminal-pet" and "terminal-pet" not in commands:
        return None
    kind = re.search(r"terminal-pet\s+--pet\s+(\w+)", commands)
    return kind.group(1) if kind else "squid"
