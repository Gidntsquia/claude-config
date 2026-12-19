"""Processes a run starts: one bash command with its time limit, a server a check needs, and ending a whole group."""

import contextlib
import os
import signal
import subprocess
import time

from .settings import CHECK_TIMEOUT, WAIT

ANSWER_WAIT = 30  # seconds a served url has to answer


def kill_group(pid, child=None, wait=3.0):
    """end a process group, with SIGKILL when SIGTERM has not done it in `wait` seconds; `child` is the group's
    first process when this program started it: until it is polled a dead one still counts as alive"""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pid, sig)
        except OSError:
            return
        end = time.time() + wait
        while time.time() < end:
            if child:
                child.poll()
            try:
                os.killpg(pid, 0)
            except OSError:
                return
            time.sleep(0.1)


def run_command(cmd, cwd, env, outfile):
    """(exit code, error) of one bash command, its output in outfile; stopped after CHECK_TIMEOUT seconds"""
    with open(outfile, "wb") as out:
        child = _start(cmd, cwd, env, out)
        try:
            return child.wait(timeout=CHECK_TIMEOUT), ""
        except subprocess.TimeoutExpired:
            kill_group(child.pid, child)
            return 124, f"no end after {int(CHECK_TIMEOUT)} s"


@contextlib.contextmanager
def served(serve, screen, cwd, env, logfile):
    """a criterion's or gallery item's `serve` command while the block runs; gives '' once its url answers (an error
    page is an answer too), or that it did not. Without a `serve` nothing is started."""
    if not serve:
        yield ""
        return
    with open(logfile, "wb") as log:
        server = _start(serve, cwd, env, log)
    try:
        yield _wait_for_answer(screen)
    finally:
        kill_group(server.pid, server)


def _start(cmd, cwd, env, out):
    return subprocess.Popen(
        ["bash", "-c", cmd],
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=out,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )


def _wait_for_answer(screen):
    # here, because these two take 40 ms of every other call
    import http.client
    import urllib.error
    import urllib.request

    if not screen.startswith("url "):
        time.sleep(1 * WAIT)
        return ""
    url = screen.split(" ", 1)[1]
    end = time.time() + ANSWER_WAIT
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=2).close()
            return ""
        except urllib.error.HTTPError:
            return ""
        except (OSError, http.client.HTTPException):
            time.sleep(0.5 * WAIT)
    return f"no answer from {url} in {ANSWER_WAIT} s"
