"""drive.py <folder> [<list>]   the test files that need no bats, and pytest, in this one process: a step of test/run's
lane. <list> is `driven`; `driven-after` is the few files test/run starts after the static checks, without pytest.

<folder>/driven names the .bats files (one a line, in the order they run) and <folder>/tests the tests of them this
run starts (count.py wrote both). Each file is handed to test/runner/harness.bash once: one bash for the file, one
subshell a test. bats itself took 170 to 390 ms a test before the test did anything.
Writes <folder>/driven.out (the lines bats would print: `ok <n> <name> in <ms>ms`, `not ok ...` with the test's output
under it, `# skip <why>`), <folder>/driven.stamped (the same with the moment each came, for times.py), and
<folder>/driven.processes (name, processes started while it ran). Then the files of <folder>/pytest, with their
output in <folder>/pytest.out, their status in pytest.status and each test's ms in pytest.times.
Where this python has no pytest it exits 3 before any test, and test/run starts it again under `uv run`.
DRIVE_PATH is the PATH the tests get, when this process itself runs under `uv run` for pytest.
"""

import contextlib
import ctypes
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
TEST_LINE = re.compile(r"^@test +([\"'])(.*)\1 *\{")
NO_PYTEST = 3
PID_SPAN = 99999 if sys.platform == "darwin" else 0


def lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def a_pid() -> int:
    """The process id the system hands out now: the count between two of them is what started in between."""
    if not PID_SPAN:
        return 0
    pid = os.fork()
    if pid == 0:
        os._exit(0)
    os.waitpid(pid, 0)
    return pid


def child_of(pid: int) -> int:
    """The process id of the one child of that process, asked of macOS without starting anything; 0 where it is not
    told. A fork before and one after each test were a hundred of a run's processes."""
    if sys.platform != "darwin":
        return 0
    try:
        found = (ctypes.c_int * 16)()
        libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
        count = libproc.proc_listchildpids(pid, found, ctypes.sizeof(found))
    except (OSError, AttributeError):
        return 0
    return max(found[:count]) if 0 < count <= len(found) else 0


class Out:
    """The lines of this run, numbered, to driven.out and with their moment to driven.stamped."""

    def __init__(self, folder: Path, files: str) -> None:
        self.plain = (folder / f"{files}.out").open("w", encoding="utf-8", newline="\n")
        self.stamped = (folder / f"{files}.stamped").open("w", encoding="utf-8", newline="\n")
        self.processes = (folder / f"{files}.processes").open("w", encoding="utf-8", newline="\n")
        self.number = 0
        self.pids = []  # (a test, or None for a file's own bash; the process id it got), in the order they started

    def line(self, text: str) -> None:
        self.plain.write(text + "\n")
        self.plain.flush()
        self.stamped.write(f"{time.time():.3f}\t{text}\n")

    def test(self, name: str, ms: int, passed: bool, skip: Optional[str], said: str) -> None:
        self.number += 1
        end = "" if skip is None else f" # skip {skip}".rstrip()
        self.line(f"{'ok' if passed else 'not ok'} {self.number} {name} in {ms}ms{end}")
        if not passed:
            for line in said.splitlines():
                self.plain.write(f"# {line}\n")

    def close(self) -> None:
        """A test started the processes between its own id and the next one of the list."""
        ends = [pid for _, pid in self.pids[1:]] + [a_pid()]
        for (name, pid), end in zip(self.pids, ends):
            if name:
                self.processes.write(f"{name}\t{(end - pid) % PID_SPAN if PID_SPAN else ''}\n")
        for file in (self.plain, self.stamped, self.processes):
            file.close()


def copy_of(file: Path, to: Path) -> dict[str, int]:
    """Writes the file with its tests as functions, line for line; returns each test's number by its name."""
    numbers = {}
    lines = []
    for line in file.read_text(encoding="utf-8").splitlines():
        test = TEST_LINE.match(line)
        if test:
            numbers[test[2]] = len(numbers) + 1
            line = f"bats_test_{numbers[test[2]]}() {{" + line[test.end() :]
        lines.append(line)
    to.write_bytes(("\n".join(lines) + "\n").encode())
    return numbers


def said_in(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def drive(file: Path, names: list[str], top: Path, out: Out, env: dict) -> None:
    folder = top / file.stem
    (folder / "file").mkdir(parents=True)
    numbers = copy_of(file, folder / "copy.bash")
    chosen = [(numbers[name], name) for name in names if name in numbers]
    for number, _ in chosen:
        (folder / str(number) / "home").mkdir(parents=True)  # temp_home's: a `mkdir` less a test
    token = f"drive-{os.getpid()}"
    out.line(f"1..{len(chosen)}")
    command = [os.environ.get("BASH") or "bash", str(HERE / "harness.bash"), str(folder / "copy.bash")]
    command += [str(file.resolve()), str(top / "run"), str(folder / "file"), token, *(str(n) for n, _ in chosen)]
    by_number = dict(chosen)
    ended = set()
    started = 0
    with subprocess.Popen(
        command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, encoding="utf-8", env=env
    ) as bash:
        out.pids.append((None, bash.pid))
        loose = []  # what the file printed outside its tests
        for line in bash.stdout:
            words = line.split()
            if words[:1] != [token]:
                loose.append(line)
            elif words[1] == "begin":
                started = time.time()
                out.pids.append((by_number[int(words[2])], child_of(bash.pid) or a_pid()))
            elif words[1] == "end":
                number = int(words[2])
                ms = round((time.time() - started) * 1000)
                skip_file = folder / f"{number}.skip"
                skip = skip_file.read_text(encoding="utf-8").strip() if skip_file.exists() else None
                out.test(by_number[number], ms, words[3] == "0", skip, said_in(folder / f"{number}.out"))
                ended.add(number)
    why = "".join(loose) + said_in(folder / "setup_file.out")
    for number, name in chosen:  # setup_file failed, or bash ended early
        if number not in ended:
            out.test(name, 0, False, None, f"the file ended before this test ran\n{why}")


class Durations:
    """A pytest plugin: each test's name and ms."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.took = []

    def pytest_runtest_logreport(self, report) -> None:
        if report.when == "call":
            self.took.append(f"{round(report.duration * 1000)}\t{report.nodeid}\t{report.nodeid.split('::')[-1]}")

    def pytest_sessionfinish(self) -> None:
        self.path.write_text("".join(f"{line}\n" for line in self.took), encoding="utf-8")


def run_pytest(folder: Path, files: list[str]) -> None:
    import pytest  # only a run with pytest files has it

    words = os.environ.get("TEST_WORDS", "")
    options = ["-q", "-p", "no:cacheprovider", *(["-k", words] if words else []), *files]
    out = (folder / "pytest.out").open("w", encoding="utf-8")
    with out, contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        status = pytest.main(options, plugins=[Durations(folder / "pytest.times")])
    (folder / "pytest.status").write_text(f"{int(status)}\n", encoding="utf-8")


def main() -> None:
    folder = Path(sys.argv[1])
    listed = sys.argv[2] if len(sys.argv) > 2 else "driven"
    env = dict(os.environ)
    if env.get("DRIVE_PATH"):  # under `uv run`: the tests get the PATH and python test/run was started with
        env["PATH"] = env.pop("DRIVE_PATH")
        env.pop("VIRTUAL_ENV", None)
    files = lines_of(folder / "pytest") if listed == "driven" else []
    if files and not importlib.util.find_spec("pytest"):
        sys.exit(NO_PYTEST)  # before any test ran: test/run starts this again under `uv run`
    chosen = {}  # file: the names of its tests this run starts
    for line in lines_of(folder / "tests"):
        name, _, _, test = line.split("\t", 3)
        chosen.setdefault(name, []).append(test)
    top = folder / f"drive-{listed}"
    (top / "run").mkdir(parents=True)
    out = Out(folder, listed)
    for name in lines_of(folder / listed):
        drive(Path(name), chosen.get(name, []), top, out, env)
    out.close()
    shutil.rmtree(top, ignore_errors=True)
    if files:
        run_pytest(folder, files)


if __name__ == "__main__":
    main()
