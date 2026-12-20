#!/usr/bin/env python3
"""envsync.py <tmux socket> <test folder>: the file's shared tmux server gets this process's environment.

What a server started by the test itself would hold: every exported variable set, every other one the server has
unset, PATH with the test's bin first, and the test's shell as default-shell. One tmux call.
"""

import os
import re
import subprocess
import sys

sock, t = sys.argv[1:3]
tmux = ["tmux", "-S", sock]
skip = {"PATH", "SHELL", "TMUX", "TMUX_PANE", "_", "SHLVL"}
have = subprocess.run(tmux + ["show-environment", "-g"], capture_output=True, text=True).stdout.splitlines()
cmd = []
for line in have:
    name = line.lstrip("-").split("=", 1)[0]
    if name not in os.environ and name not in skip:
        cmd += ["set-environment", "-g", "-u", name, ";"]
for name, value in os.environ.items():
    if name in skip or name.startswith("RA_FILE_") or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        continue
    cmd += ["set-environment", "-g", name, value, ";"]
shell = os.path.join(t, "bin", "sh-norc")
cmd += [
    "set-environment",
    "-g",
    "PATH",
    os.path.join(t, "bin") + ":" + os.environ["PATH"],
    ";",
    "set-environment",
    "-g",
    "SHELL",
    shell,
    ";",
    "set-option",
    "-g",
    "default-shell",
    shell,
]
sys.exit(subprocess.run(tmux + cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode)
