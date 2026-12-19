#!/usr/bin/env python3
"""Looks up other processes: in /proc on Linux, with sysctl and ps on macOS.

proc.py from-agent          the --agent name of the nearest parent claude, or nothing
proc.py claude-under <pid>  exit 0 when a claude process runs below <pid>
"""

import ctypes
import os
import struct
import subprocess
import sys

LINUX = os.path.isdir("/proc/self")
SHELLS = ("bash", "sh", "zsh", "dash", "node")


def _read(pid, name):
    with open(f"/proc/{pid}/{name}", "rb") as f:
        return f.read()


def _read_stat(pid):
    """The fields of /proc/<pid>/stat after the program's name, which may hold spaces and brackets: state, parent, ..."""
    return _read(pid, "stat").decode(errors="replace").rsplit(")", 1)[1].split()


def _ps(*args):
    return subprocess.run(["ps", *args], check=False, capture_output=True, text=True).stdout


def _procargs(pid):
    """macOS: (argv, environ) from sysctl kern.procargs2; ([], None) when it cannot be read."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        mib = (ctypes.c_int * 3)(1, 49, int(pid))  # CTL_KERN, KERN_PROCARGS2
        size = ctypes.c_size_t(0)
        if libc.sysctl(mib, 3, None, ctypes.byref(size), None, 0) != 0 or size.value < 8:
            return [], None
        buf = ctypes.create_string_buffer(size.value)
        if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) != 0:
            return [], None
        raw = buf.raw[: size.value]
        argc = struct.unpack("i", raw[:4])[0]
        _, _, rest = raw[4:].partition(b"\0")  # the executable's path, then NULs that pad it
        parts = rest.lstrip(b"\0").split(b"\0")
        args = parts[:argc]
        env = [p for p in parts[argc:] if p]
        # Apple's own binaries (/bin/bash) hide their environment: an empty list then means unknown
        return [a.decode(errors="replace") for a in args], (env or None)
    except (OSError, AttributeError, ValueError, struct.error):
        return [], None


def argv(pid):
    """The argument list of <pid>, [] when unknown."""
    if LINUX:
        try:
            return [a.decode(errors="replace") for a in _read(pid, "cmdline").split(b"\0") if a]
        except OSError:
            return []
    return _procargs(pid)[0]


def environ(pid):
    """The environment of <pid> as a list of b"KEY=value", None when it cannot be read."""
    if LINUX:
        try:
            return [x for x in _read(pid, "environ").split(b"\0") if x]
        except OSError:
            return None
    return _procargs(pid)[1]


def ppid(pid):
    """The parent of <pid>, 0 when unknown."""
    try:
        return int(_read_stat(pid)[1] if LINUX else _ps("-o", "ppid=", "-p", str(pid)))
    except (OSError, ValueError, IndexError):
        return 0


def is_claude(args):
    """Is this the argv of a claude process: claude itself, or a shell or node that runs a file named claude?"""
    if not args:
        return False
    if os.path.basename(args[0]) == "claude":
        return True
    return len(args) > 1 and os.path.basename(args[0]) in SHELLS and os.path.basename(args[1]) == "claude"


def _on_test_socket(tmux_argv):
    """Does this tmux command line name one of the tests' own sockets?"""
    test_dir = os.environ.get("RUN_AGENT_TEST_DIR", "")
    for option, value in zip(tmux_argv, tmux_argv[1:]):
        if option == "-L" and value.startswith("run-agent-test"):
            return True
        if option == "-S":
            if os.path.basename(value).startswith("run-agent-test"):
                return True
            if test_dir and os.path.realpath(value).startswith(os.path.realpath(test_dir) + os.sep):
                return True
    return False


def test_made(pid):
    """Test mode: did the test start this claude?

    Its environment carries RUN_AGENT_TEST=1. Where that cannot be read (macOS, Apple's binaries), it counts when it
    runs below the test (RUN_AGENT_TEST_PID) or below a tmux server on one of the test's own sockets.
    """
    env = environ(pid)
    if env is not None:
        return b"RUN_AGENT_TEST=1" in env
    parent = ppid(pid)
    while parent > 1:
        if str(parent) == os.environ.get("RUN_AGENT_TEST_PID"):
            return True
        args = argv(parent)
        if args and os.path.basename(args[0]).startswith("tmux"):
            return _on_test_socket(args)
        parent = ppid(parent)
    return False


def parent_claude(test=False):
    """(pid, argv) of the nearest parent claude process; (0, []) when there is none.

    test=True: only a claude the test started counts, and the walk stops at the test itself.
    """
    top = os.environ.get("RUN_AGENT_TEST_PID", "") if test else ""
    pid = os.getppid()
    while pid > 1 and str(pid) != top:
        args = argv(pid)
        if args and os.path.basename(args[0]) == "claude":
            return (pid, args) if not test or test_made(pid) else (0, [])
        pid = ppid(pid)
    return 0, []


def _children():
    """{pid: the pids it started} for every process, as strings."""
    children = {}
    if LINUX:
        for pid in filter(str.isdigit, os.listdir("/proc")):
            try:
                children.setdefault(_read_stat(pid)[1], []).append(pid)
            except (OSError, IndexError):  # it ended meanwhile
                continue
    else:
        for line in _ps("-Ao", "pid=,ppid=").splitlines():
            pid, parent = line.split()
            children.setdefault(parent, []).append(pid)
    return children


def _runs_claude(pid):
    if not LINUX:
        return is_claude(argv(pid))
    try:
        return _read(pid, "comm").strip() == b"claude"
    except OSError:
        return False


def claude_under(root):
    """Does a claude process run below <root>?"""
    children = _children()
    below = list(children.get(str(root), []))
    for pid in below:  # grows as it is walked
        if _runs_claude(pid):
            return True
        below += children.get(pid, [])
    return False


def main(args):
    if args[:1] == ["from-agent"]:
        _, claude = parent_claude(test=os.environ.get("RUN_AGENT_TEST") == "1")
        if "--agent" in claude[:-1]:
            print(claude[claude.index("--agent") + 1])
        return 0
    if args[:1] == ["claude-under"] and len(args) == 2:
        return 0 if claude_under(args[1]) else 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
