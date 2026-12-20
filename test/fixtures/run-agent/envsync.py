#!/usr/bin/env python3
"""envsync.py <tmux socket> <test folder>: the file's shared tmux server gets this process's environment.

What a server started by the test itself would hold: every exported variable set, every other one the server has
unset, PATH with the test's bin first, and the test's shell as default-shell. One tmux call.
"""

import os
import re
import subprocess
import sys

KEPT = {"PATH", "SHELL", "TMUX", "TMUX_PANE", "_", "SHLVL"}
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def changes(server_names, folder):
    """The tmux commands that make the server's environment this process's, each a list of words."""
    for name in server_names:
        if name not in os.environ and name not in KEPT:
            yield ["set-environment", "-g", "-u", name]
    for name, value in os.environ.items():
        if name not in KEPT and not name.startswith("RA_FILE_") and NAME.fullmatch(name):
            yield ["set-environment", "-g", name, value]
    path = os.path.join(folder, "bin") + ":" + os.environ["PATH"]
    shell = os.path.join(folder, "bin", "sh-norc")
    yield ["set-environment", "-g", "PATH", path]
    yield ["set-environment", "-g", "SHELL", shell]
    yield ["set-option", "-g", "default-shell", shell]


def main():
    sock, folder = sys.argv[1:3]
    tmux = ["tmux", "-S", sock]
    shown = subprocess.run([*tmux, "show-environment", "-g"], capture_output=True, text=True, check=False)
    names = [line.lstrip("-").split("=", 1)[0] for line in shown.stdout.splitlines()]
    words = [word for change in changes(names, folder) for word in [*change, ";"]]
    done = subprocess.run([*tmux, *words[:-1]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    sys.exit(done.returncode)


if __name__ == "__main__":
    main()
