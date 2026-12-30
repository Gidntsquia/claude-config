"""drive.py <folder> <stream>   the test files that need no bats, or the pytest files, one after the other in this process.

<stream> is `driven`, the start of it in test/run's lane, `driven-first`, the one beside the lane before the files that
need bats, or `pytest`.
<folder>/driven names the .bats files (one a line) and <folder>/tests the tests of them this run starts (count.py wrote
both). Both starts read that list: each takes the next file nobody has taken, so neither waits while files are left. A
file with a line `# runs beside the others: <why>` is one row of small programs, never two at once: it is started and the
stream goes on with its next file meanwhile. Each file is handed to test/runner/harness.bash once: one bash for the file, one
subshell a test, AT_ONCE of them side by side, those first that took longest in the last run
(test/results/last-times.tsv). bats itself took 170 to 390 ms a test before the test did anything.
Writes <folder>/<stream>.out (the lines bats would print: `ok <n> <name> in <ms>ms`, `not ok ...` with the test's output
under it, `# skip <why>`) and <folder>/<stream>.stamped (the same with the moment each came, for times.py).
`pytest`: loads pytest, waits until <folder>/driven.end or stream.end says the lane's other files or those beside it are
over (the pytest files follow the stream that ends first, so two run at a time and never three), and runs the files of
<folder>/pytest, with their output in <folder>/pytest.out, their status in pytest.status and each test's ms in
pytest.times. Where this python has no pytest it exits 3 before any test, and test/run starts it under `uv run`.
"""

import contextlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

HERE = Path(__file__).resolve().parent
TEST_LINE = re.compile(r"^@test +([\"'])(.*)\1 *\{")
BESIDE = re.compile(r"^# runs beside the others: \S", re.M)
NO_PYTEST = 3
# How many tests of one file run side by side: most of a test is waiting for a small program, and on a Mac with other
# work each gets only its share of a core. The files still run one after the other, so the machine stays usable.
AT_ONCE = 12
LAST_TIMES = Path("test/results/last-times.tsv")


def lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


class Out:
    """The lines of this run, numbered, to driven.out and with their moment to driven.stamped."""

    def __init__(self, folder: Path, files: str) -> None:
        self.plain = (folder / f"{files}.out").open("w", encoding="utf-8", newline="\n")
        self.stamped = (folder / f"{files}.stamped").open("w", encoding="utf-8", newline="\n")
        self.number = 0

    def line(self, text: str, at: float) -> None:
        self.plain.write(text + "\n")
        self.stamped.write(f"{at:.3f}\t{text}\n")

    def test(self, name: str, at: float, ms: int, passed: bool, skip: Optional[str], said: str) -> None:
        self.number += 1
        end = "" if skip is None else f" # skip {skip}".rstrip()
        self.line(f"{'ok' if passed else 'not ok'} {self.number} {name} in {ms}ms{end}", at)
        if not passed:
            for line in said.splitlines():
                self.plain.write(f"# {line}\n")

    def close(self) -> None:
        self.plain.close()
        self.stamped.close()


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


def last_ms() -> dict[str, int]:
    """What each test took in the last run that had it."""
    took = {}
    for line in lines_of(LAST_TIMES):
        ms, _, rest = line.partition("\t")
        if ms.isdigit():
            took[rest.split("\t")[-1]] = int(ms)
    return took


def drive(file: Path, names: list[str], top: Path, env: dict) -> Callable[[Out], None]:
    """Runs these tests of the file; what it returns writes their lines."""
    folder = top / file.stem
    (folder / "file").mkdir(parents=True)
    numbers = copy_of(file, folder / "copy.bash")
    chosen = [(numbers[name], name) for name in names if name in numbers]
    for number, _ in chosen:
        (folder / str(number) / "home").mkdir(parents=True)  # temp_home's: a `mkdir` less a test
    started = time.time()
    bash = os.environ.get("BASH") or "bash"
    if sys.platform == "win32" and not bash.endswith(".exe"):
        bash += ".exe"
    paths = (HERE / "harness.bash", folder / "copy.bash", file.resolve(), top / "run", folder / "file")
    # as_posix: harness.bash cuts folders off at `/`, on Windows too
    command = [bash, *(path.as_posix() for path in paths), str(AT_ONCE), *(str(number) for number, _ in chosen)]
    # what the file printed outside its tests; a file, because a process a test left would hold a pipe open
    loose = folder / "loose"
    with loose.open("wb") as said:
        subprocess.run(command, check=False, stdout=said, stderr=said, stdin=subprocess.DEVNULL, env=env)
    return lambda out: write_result(out, folder, chosen, started)


def write_result(out: Out, folder: Path, chosen: list[tuple], started: float) -> None:
    """The plan line and a line a test, from the files harness.bash left in the folder."""
    out.line(f"1..{len(chosen)}", started)
    ended = []  # (when, number, name), in the order they ended
    for number, name in chosen:
        end = folder / f"{number}.end"
        ended.append((end.stat().st_mtime if end.exists() else time.time(), number, name))
    for at, number, name in sorted(ended):
        status = said_in(folder / f"{number}.end").strip()
        if not status:  # setup_file failed, or the test's shell was killed
            why = said_in(folder / "loose") + said_in(folder / "setup_file.out") + said_in(folder / f"{number}.out")
            out.test(name, at, 0, False, None, f"this test did not run to its end\n{why}")
            continue
        ms = round((at - (folder / f"{number}.begin").stat().st_mtime) * 1000)
        skip = folder / f"{number}.skip"
        why_not = said_in(skip).strip() if skip.exists() else None
        out.test(name, at, ms, status == "0", why_not, said_in(folder / f"{number}.out"))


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


def run_pytest(folder: Path) -> None:
    if not importlib.util.find_spec("pytest"):
        sys.exit(NO_PYTEST)  # before any test ran: test/run starts this again under `uv run`
    import pytest  # only a run with pytest files has it

    while not ((folder / "driven.end").exists() or (folder / "stream.end").exists()):
        if not folder.exists():
            sys.exit("the run was stopped")
        time.sleep(0.02)
    words = os.environ.get("TEST_WORDS", "")
    options = ["-q", "-p", "no:cacheprovider", *(["-k", words] if words else []), *lines_of(folder / "pytest")]
    out = (folder / "pytest.out").open("w", encoding="utf-8")
    with out, contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        status = pytest.main(options, plugins=[Durations(folder / "pytest.times")])
    (folder / "pytest.status").write_text(f"{int(status)}\n", encoding="utf-8")


def next_file(folder: Path) -> Iterator[Path]:
    """The files of <folder>/driven the other stream has not taken: the one that makes `taken-<n>` has file n."""
    for number, name in enumerate(lines_of(folder / "driven")):
        try:
            (folder / f"taken-{number}").touch(exist_ok=False)
        except FileExistsError:
            continue
        yield Path(name)


def main() -> None:
    folder, stream = Path(sys.argv[1]), sys.argv[2]
    if stream == "pytest":
        run_pytest(folder)
        return
    took = last_ms()
    env = dict(os.environ)
    env["TEST_POWER"] = "".join(lines_of(folder / "machine")[1:]).partition(", ")[2]
    chosen = {}  # file: the names of its tests this run starts
    for line in lines_of(folder / "tests"):
        name, _, _, test = line.split("\t", 3)
        chosen.setdefault(name, []).append(test)
    top = folder / f"drive-{stream}"
    (top / "run").mkdir(parents=True)
    out = Out(folder, stream)
    with ThreadPoolExecutor() as beside:
        later = []
        for file in next_file(folder):
            longest_first = sorted(chosen.get(file.as_posix(), []), key=lambda test: -took.get(test, 0))
            if BESIDE.search(file.read_text(encoding="utf-8")):
                later.append(beside.submit(drive, file, longest_first, top, env))
            else:
                drive(file, longest_first, top, env)(out)
        for running in later:
            running.result()(out)
    out.close()
    shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    main()
