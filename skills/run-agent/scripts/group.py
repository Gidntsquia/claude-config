"""Several runs at once: one new tmux window that holds only their panes, tiled."""

import os
import re
import shlex
import subprocess

from calls import RUN_AGENT, answer_of, in_tmux, make_folder, run_args, tmux_guard


def print_commands(runs):
    print("not inside tmux; run each in its own terminal:")
    for run in runs:
        if run.get("dir_state") == "missing":
            folder = shlex.quote(run["dir"])
            print(f"mkdir -p {folder} && cd {folder} && {run['command']}")
            continue
        lines = answer_of(*run_args(run, "--dry-run", here=True))[1].splitlines()
        shown = [line[len("command: ") :] for line in lines if line.startswith("command: ")]
        print(shown[0] if shown else run["command"])


def open_first(run):
    """(the pane of a new window with the run in it, exit code); the pane is None when it did not open."""
    r = subprocess.run(
        [RUN_AGENT, *run_args(run, "--target", "window", here=True)], check=False, capture_output=True, text=True
    )
    if r.stdout.strip():
        print(r.stdout.rstrip("\n"), flush=True)
    pane = re.search(r"\((%\d+)\)", r.stdout)
    if r.returncode or not pane:
        print(r.stderr.rstrip("\n"))
        return None, r.returncode or 2
    return pane.group(1), 0


def start_group(runs, here=False):
    """Returns the exit code. <here>: this pane, alone in the window its confirm opened, becomes the first run."""
    if not in_tmux():
        print_commands(runs)
        return 1
    for run in runs:
        make_folder(run)
    pane, code = (os.environ["TMUX_PANE"], 0) if here else open_first(runs[0])
    if not pane:
        return code
    for run in runs[1:]:
        code = subprocess.run(
            [RUN_AGENT, *run_args(run, "--target", f"into:{pane}", here=True)], check=False
        ).returncode
        if code:
            return code
    tmux_guard("rename-window")
    subprocess.run(["tmux", "rename-window", "-t", pane, f"{len(runs)} agents"], check=False, capture_output=True)
    return subprocess.run([RUN_AGENT, *run_args(runs[0], here=True)], check=False).returncode if here else 0
