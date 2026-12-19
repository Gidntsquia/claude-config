"""Calls to run-agent.sh and tmux, and the test mode that keeps tmux calls on a test's own servers."""

import json
import os
import shlex
import subprocess
import sys

from caller import TEST

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_AGENT = os.path.join(HERE, "run-agent.sh")


def tmux_guard(command):
    """Under RUN_AGENT_TEST=1 a tmux command that changes panes runs only on the test's own servers."""
    if not TEST:
        return
    socket = os.environ.get("TMUX", "").split(",")[0]
    name, folder = os.path.basename(socket), os.environ.get("RUN_AGENT_TEST_DIR")
    in_folder = folder and os.path.realpath(socket).startswith(os.path.realpath(folder) + os.sep)
    if not socket or not (name == "run-agent-test" or name.startswith("run-agent-test-") or in_folder):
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


def run_args(run, here=False):
    """The run as arguments for run-agent.sh; <here> drops its --target, so it replaces this pane."""
    args = shlex.split(run["run"])[1:]
    own = args[: args.index("--")] if "--" in args else args
    if here and "--target" in own:
        at = own.index("--target")
        del args[at : at + 2]
    return args


def make_folder(run):
    if run.get("dir_state") == "missing":
        os.makedirs(run["dir"], exist_ok=True)


def start(run):
    """Start or schedule the run, its output to this terminal; returns the exit code."""
    make_folder(run)
    sys.stdout.flush()
    return subprocess.run([RUN_AGENT, *run_args(run)], check=False).returncode
