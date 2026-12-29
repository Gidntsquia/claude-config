"""The project folder, its section, and the loop's files under plans/loop/."""

import os
import re
import shutil
import signal
import subprocess
import time

from judged_loop.files import (
    Stop,
    append_row,
    file_hash,
    one_line,
    paths_in,
    pieces_of,
    read_json,
    read_text,
    short_hash,
    unreadable,
    write_json,
)
from judged_loop.section import find_root, read_section

COMMAND_TIMEOUT = 1800  # seconds a Capture, Guard or Metric command may take
COLUMNS = ("round", "cand", "commit", "score", "verdict", "cost", "time", "prompt", "filter", "fault", "change", "dir")


class Loop:
    def __init__(self):
        self.root = find_root()
        self.section = read_section(self.root)
        self.dir = os.path.join(self.root, "plans", "loop")
        self.judge_prompt = self.path("judge_prompt.txt")
        self.filter_prompt = self.path("filter_prompt.txt")
        self.checked = self.path("checked.json")  # written by a clean check
        self.anchors_dir = self.path("anchors")

    @property
    def judged(self):
        """Judge mode: judges give the score. Otherwise a command prints it."""
        return self.section.mode == "judge"

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def git(self, *args):
        run = self.try_git(*args)
        if run.returncode:
            raise Stop(f"git {' '.join(args[:2])} failed: {(run.stderr or run.stdout).strip()[-200:]}")
        return run.stdout.strip()

    def try_git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, text=True, capture_output=True, check=False)

    def head(self):
        return self.git("rev-parse", "--short", "HEAD")

    def branch(self):
        """The branch that is checked out: git's own file says so without a start of git, except in a worktree or a
        subfolder, where the file is elsewhere."""
        head = os.path.join(self.root, ".git", "HEAD")
        name = read_text(head).strip() if os.path.isfile(head) else ""
        if name.startswith("ref: refs/heads/"):
            return name[len("ref: refs/heads/") :]
        return self.git("rev-parse", "--abbrev-ref", "HEAD")

    def run(self, command, **env):
        """A command of the section, run from the project folder: (exit code, output, errors)."""
        process = subprocess.Popen(
            ["bash", "-c", command],
            cwd=self.root,
            env=dict(os.environ, **env),
            text=True,
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        try:
            output, errors = process.communicate(timeout=COMMAND_TIMEOUT)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)  # the whole group: what bash started has to end too
            process.communicate()
            return 124, "", f"no end after {COMMAND_TIMEOUT} s"
        return process.returncode, output.strip(), errors.strip()

    def capture(self, out):
        """Run Capture into the folder `out`: an error text, or None."""
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        if not self.section.capture:
            return None
        code, output, errors = self.run(self.section.capture, LOOP_OUT=out)
        if code:
            return f"Capture exit {code}: {one_line(f'{output} {errors}')[-200:]}"
        if not self.judged:
            return None
        paths = paths_in(pieces_of(out))
        return unreadable(paths) if paths else "Capture wrote no file into $LOOP_OUT"

    def metric(self):
        """(score, error): the last number Metric prints, negated when higher is better."""
        code, output, errors = self.run(self.section.metric)
        last_line = output.splitlines()[-1] if output else ""
        numbers = re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", last_line)
        if code or not numbers:
            why = "failed" if code else "printed no number"
            return None, f"Metric exit {code} {why}: {one_line(f'{output} {errors}')[-120:]}"
        value = float(numbers[-1])
        return (-value if self.section.direction == "higher" else value), None

    def hashes(self):
        """What the judges were given, which must not change between a check and the scores it stands for."""
        if not self.judged:
            return {"prompt": "-", "filter": "-"}
        hashes = {"prompt": file_hash(self.judge_prompt), "filter": file_hash(self.filter_prompt)}
        given = [self.section.wanted, *(file_hash(path) for _, path in self.section.references)]
        hashes["given"] = short_hash("\n".join(given).encode())
        if self.section.person_hash:  # absent without such lines, so a loop started before them reads as unchanged
            hashes["person"] = self.section.person_hash
        return hashes

    def need_check(self, who):
        checked = read_json(self.checked)
        if not checked or checked.get("mode") != self.section.mode:
            raise Stop(f"{who}: run check first (plans/loop/ has no clean check)")
        if not self.judged:
            return
        hashes = self.hashes()
        if any(checked.get(name) != hashes[name] for name in ("prompt", "filter")):
            raise Stop(f"{who}: the prompts changed since the clean check: run check first, then baseline")
        if checked.get("given") != hashes["given"]:
            raise Stop(f"{who}: Wanted: or a reference changed since the clean check: run check first, then baseline")
        if checked.get("person") != hashes.get("person"):
            raise Stop(
                f"{who}: the Rejected: and Accepted: lines changed since the clean check: run check first, "
                "then baseline"
            )

    def state(self):
        """What baseline, cand and round have written so far, or None before the baseline."""
        return read_json(self.path("state.json"))

    def need_state(self, who):
        state = self.state()
        if not state:
            raise Stop(f"{who}: run baseline first")
        return state

    def save(self, state):
        write_json(self.path("state.json"), state)

    def is_over(self, state):
        return time.time() - state["start"] >= self.section.time_limit

    def rows(self):
        """The scored candidates of results.tsv, each {column: text}."""
        path = self.path("results.tsv")
        if not os.path.exists(path):
            return []
        lines = read_text(path).splitlines()[1:]
        return [dict(zip(COLUMNS, line.split("\t"))) for line in lines if line.strip()]

    def add_row(self, **row):
        append_row(self.path("results.tsv"), COLUMNS, [one_line(str(row[column])) for column in COLUMNS])
