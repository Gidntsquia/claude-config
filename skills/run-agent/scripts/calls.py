"""Calls to run-agent.sh and tmux, and the test mode that keeps tmux calls on a test's own servers."""

import json
import os
import shlex
import subprocess
import sys

from caller import TEST
from proc import on_test_socket

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_AGENT = os.path.join(HERE, "run-agent.sh")


def tmux_guard(command):
    """Under RUN_AGENT_TEST=1 a tmux command that changes panes runs only on the test's own servers."""
    if not TEST:
        return
    socket = os.environ.get("TMUX", "").split(",")[0]
    if not on_test_socket(socket):
        print(f"test mode: refusing tmux {command} on {socket or 'default server'}", file=sys.stderr)
        sys.exit(2)


def in_tmux():
    return bool(os.environ.get("TMUX") and os.environ.get("TMUX_PANE"))


def trust(folder):
    """Mark the folder trusted before a session starts there. When that fails trust.py says so, and the start goes
    on."""
    subprocess.run([sys.executable, os.path.join(HERE, "trust.py"), folder], check=False, stdout=sys.stderr)


def answer_of(*args):
    """(exit code, what run-agent.sh printed, errors last)"""
    r = subprocess.run([RUN_AGENT, *args], check=False, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).rstrip("\n")


def parse(line):
    """parse.py's block for a line; what it says on stderr goes through."""
    r = subprocess.run([RUN_AGENT, "--parse", line], stdout=subprocess.PIPE, text=True, check=True)
    return json.loads(r.stdout)


def run_args(run, *more, here=False):
    """The run as arguments for run-agent.sh, with <more> options; <here> drops its --target, so it replaces this
    pane. What follows `--` is claude's."""
    args = shlex.split(run["run"])[1:]
    end = args.index("--") if "--" in args else len(args)
    own, flags = args[:end], args[end:]
    if here and "--target" in own:
        at = own.index("--target")
        del own[at : at + 2]
    return [*own, *more, *flags]


def make_folder(run):
    if run.get("dir_state") == "missing":
        os.makedirs(run["dir"], exist_ok=True)


def print_command(run):
    """Outside tmux, where nothing can start, run-agent.sh prints the command to run; it makes no folder. Returns the
    exit code."""
    return subprocess.run([RUN_AGENT, *run_args(run)], check=False).returncode


def start(run):
    """Start or schedule the run, its output to this terminal; returns the exit code."""
    make_folder(run)
    sys.stdout.flush()
    return subprocess.run([RUN_AGENT, *run_args(run)], check=False).returncode
