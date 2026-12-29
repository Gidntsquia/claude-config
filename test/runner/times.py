"""times.py stamp|report ...   the seconds of a test run and what came of it, for test/run.

machine(<folder>)       (count.py calls it) writes <folder>/machine: `busy` or `quiet`, then the load per core, the power
                        source and Low Power Mode in one line. Busy is a load per core of 0.5 or more, battery power or
                        Low Power Mode, read before the first test because the suite raises the load. CI=true is never
                        busy; TEST_RUN_BUSY=1 or 0 says which it is, for a test of the limits.
stamp <out> <file>      passes stdin on and keeps it in <out>, and in <file> each line with the moment it came, so a
                        setup_file's seconds show
report <folder> <results> <all|part> [words]
                        the end of a run, in one start of python where bash started some thirty small programs:
                        prints what the lane left (the static checks, the tests drive.py ran, pytest's output when it
                        failed), a FAIL line (quiet) or a WARN line (busy) for each test, setup_file and lane step over
                        its limit in test/limits.txt, the five slowest tests, `PASS <n> tests` or the failed names and
                        `FAIL <failed> of <n>`, `time: <s> s; <machine>; <n> processes` (the processes the machine
                        started since count.py ran: the repeatable number, because seconds move with the load), and
                        the `tests:` and `ran` lines of count.py. Exits 1 when something failed.
                        Writes <folder>/summary (the lines from the slowest tests on, for the replay) and
                        <results>/last-times.tsv: a `#` line (the moment, the run's seconds, the machine's state, all or
                        part), then a line a test: ms, `-`, its file, its name.
                        agents/worker/wait.py reads that file; no line here speaks of the aims.
"""

import itertools
import os
import re
import subprocess
import sys
import time
from pathlib import Path

LIMITS = Path("test/limits.txt")
# seconds, where test/limits.txt has no line for one
DEFAULTS = {"test": 12, "slow": 60, "setup_file": 30, "lane": 120}
BUSY_LOAD = 0.5
TEST_LINE = re.compile(r"^(?:not )?ok \d+ (.*) in (\d+)ms(?: # .*)?$")
PASSED_LINE = re.compile(r"^ok \d+ (.*) in (\d+)ms$")
SKIPPED_LINE = re.compile(r"^ok \d+ (.*) in \d+ms # skip ?(.*)$")
NOT_OK_LINE = re.compile(r"^not ok \d+ (.*?)(?: in \d+ms.*)?$")
PLAN_LINE = re.compile(r"^1\.\.\d+$")


def said(*words: str) -> str:
    try:
        return subprocess.run(words, check=False, capture_output=True, encoding="utf-8", timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def machine(folder: Path) -> None:
    busy = False
    try:
        load = os.getloadavg()[0] / (os.cpu_count() or 1)
        parts = [f"load {load:.2f} per core"]
        busy = load >= BUSY_LOAD
    except (OSError, AttributeError):  # Windows
        parts = ["load unknown"]
    if sys.platform == "darwin":
        power = os.environ.get("TEST_POWER")  # a run started by a test: the run around it has asked (drive.py)
        battery = "battery" in power if power else "Battery Power" in said("pmset", "-g", "batt")
        low = "Mode on" in power if power else bool(re.search(r"lowpowermode\s+1", said("pmset", "-g")))
        parts += ["battery power" if battery else "AC power", f"Low Power Mode {'on' if low else 'off'}"]
        busy = busy or battery or low
    else:
        parts += ["power source unknown", "Low Power Mode unknown"]
    forced = os.environ.get("TEST_RUN_BUSY")
    if os.environ.get("CI") == "true":
        busy = False
    elif forced in ("0", "1"):
        busy = forced == "1"
    state = "busy" if busy else "quiet"
    (folder / "pid").write_text(f"{os.getpid()}\n", encoding="utf-8")
    (folder / "machine").write_text(f"{state}\n{', '.join(parts)}: {state}\n", encoding="utf-8")


def stamp(plain: Path, stamped: Path) -> None:
    with plain.open("w", encoding="utf-8") as kept, stamped.open("w", encoding="utf-8") as out:
        for line in sys.stdin:
            kept.write(line)
            out.write(f"{time.time():.3f}\t{line}")
            sys.stdout.write(line)
            sys.stdout.flush()


def limits() -> dict:
    found = dict(DEFAULTS)
    if LIMITS.exists():
        for line in LIMITS.read_text(encoding="utf-8").splitlines():
            words = line.split("#")[0].split()
            if len(words) == 2:
                found[words[0]] = float(words[1])
    return found


def lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []


def moment(path: Path) -> float:
    return path.stat().st_mtime if path.exists() else 0.0


def lane_steps(folder: Path) -> list[tuple]:
    """(seconds, name) of each step of the lane: the scenarios, and the static checks from the two files around them."""
    steps = []
    for line in lines_of(folder / "lane-times"):
        name, _, seconds = line.partition("\t")
        steps.append((float(seconds or 0), name))
    if (folder / "checks.end").exists():
        steps.append((moment(folder / "checks.end") - moment(folder / "checks.start"), "the static checks"))
    return steps


def judged(folder: Path) -> tuple:
    """The WARN or FAIL line of each part over its limit, the `slowest:` lines, and a row a test for last-times.tsv."""
    limit = limits()
    busy = (lines_of(folder / "machine") or ["quiet"])[0] == "busy"
    about = {}  # a test's name: its file, whether it is slow, whether its file reads a scenario
    for line in lines_of(folder / "tests"):
        name, slow, story, test = line.split("\t", 3)
        about.setdefault(test, (name, slow == "1", story == "1"))
    over = []  # (what, seconds, limit)
    took = []
    apart = []  # what is no test: each file's setup_file and each lane step, with its seconds
    rows = []
    last = last_file = None
    stamped = [lines_of(folder / f"{stream}.stamped") for stream in ("bats", "driven", "driven-first")]
    for line in itertools.chain(*stamped):
        at, _, text = line.partition("\t")
        test = TEST_LINE.match(text)
        if not test:
            if PLAN_LINE.match(text):
                last = float(at)
            continue
        name, seconds = test[1], int(test[2]) / 1000
        file, slow, story = about.get(name, ("", False, False))
        took.append((int(test[2]), name))
        rows.append(f"{test[2]}\t-\t{file}\t{name}")
        allowed = limit["slow" if slow else "test"]
        if seconds > allowed:
            over.append((name, seconds, allowed))
        if file and file != last_file and last is not None:  # the first test of its file: what came before it
            before = float(at) - last - seconds
            allowed = limit["lane" if story else "setup_file"]
            apart.append((before, f"setup_file of {file}"))
            if before > allowed:
                over.append((f"setup_file of {file} (with the teardown_file before it)", before, allowed))
        last, last_file = float(at), file or last_file
    for seconds, name in lane_steps(folder):
        apart.append((seconds, name))
        if seconds > limit["lane"]:
            over.append((name, seconds, limit["lane"]))
    for line in lines_of(folder / "pytest.times"):
        ms, node, name = line.split("\t")
        rows.append(f"{ms}\t-\t{node.split('::')[0]}\t{name}")
    lines = []
    for what, seconds, allowed in over:
        if busy:
            lines.append(
                f"WARN {what}: took {seconds:.1f} s, over its limit of {allowed:g} s; a warning, because the machine is busy"
            )
        else:
            lines.append(f"FAIL {what}: took {seconds:.1f} s, over its limit of {allowed:g} s ({LIMITS.as_posix()})")
    slowest = [f"slowest: {ms} ms  {name}" for ms, name in sorted(took, reverse=True)[:5]]
    if apart:
        longest = ", ".join(f"{name} {seconds:.1f} s" for seconds, name in sorted(apart, reverse=True)[:3])
        slowest.append(f"beside the tests: {longest}")
    return lines, slowest, rows


def pid_span() -> int:
    """How many process ids the system has before it starts again, or 0 where they are not handed out in order."""
    if sys.platform == "darwin":
        return 99999
    try:
        return int(Path("/proc/sys/kernel/pid_max").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0


def shown(lines: list[str], part: str) -> list[str]:
    """The lines of the tests drive.py ran, as test/run shows bats' own: CI's log every one, a run of yours what
    failed or was skipped, and a run of some of the tests each test it ran."""
    if os.environ.get("CI") == "true":
        return lines
    kept = []
    for line in lines:
        skipped, passed = SKIPPED_LINE.match(line), PASSED_LINE.match(line)
        if skipped:
            kept.append(f"skipped: {skipped[1]}: {skipped[2]}")
        elif passed:
            if part != "all":
                kept.append(f"ran: {passed[2]} ms  {passed[1]}")
        elif not PLAN_LINE.match(line):
            kept.append(line)
    return kept


def fail_count(lines: list[str]) -> int:
    return sum(line.startswith("FAIL ") for line in lines)


def pytest_result(folder: Path) -> tuple:
    """(passed, not passed, the lines to show) of the pytest run, from its last line and its status."""
    if not (folder / "pytest.status").exists():
        return 0, 0, []
    said_lines = lines_of(folder / "pytest.out")
    last = said_lines[-1] if said_lines else ""

    def count(word: str) -> int:
        found = re.search(rf"(\d+) {word}", last)
        return int(found[1]) if found else 0

    not_passed = count("failed") + count("error")
    if (lines_of(folder / "pytest.status") or ["1"])[0] == "0":
        return count("passed"), not_passed, []
    return count("passed"), not_passed or 1, said_lines


def report(folder: Path, results: Path, part: str, words: str) -> int:
    out = []
    count = lines_of(folder / "count")  # count.py printed these itself
    checks = lines_of(folder / "checks")
    bats = lines_of(folder / "bats.out")
    driven = lines_of(folder / "driven.out") + lines_of(folder / "driven-first.out")
    drive_log = [line for log in ("first", "drive", "pytest") for line in lines_of(folder / f"{log}.log")]
    out += checks + shown(driven, part) + drive_log
    tests = [line for line in bats + driven if line.startswith(("ok ", "not ok "))]
    not_ok = [line for line in tests if line.startswith("not ok ")]
    failed = fail_count(count) + fail_count(checks) + fail_count(drive_log) + len(not_ok)
    status = (lines_of(folder / "bats.status") or ["0"])[0]
    if status != "0" and not any(line.startswith("not ok ") for line in bats):
        out.append(f"FAIL bats ended with status {status}")
        failed += 1
    passed, not_passed, pytest_said = pytest_result(folder)
    out += pytest_said
    ran = len(tests) + passed + not_passed
    failed += not_passed
    over, slowest, rows = judged(folder)
    out += over
    failed += fail_count(over)
    if ran == 0 and words:
        out.append(f'FAIL no test ran: no name holds "{words}"')
        failed += 1

    summary = list(slowest)
    if failed:
        summary += [f"failed: {NOT_OK_LINE.match(line)[1]}" for line in not_ok]
        summary += [f"failed: {line[5:]}" for line in count + checks + drive_log + over if line.startswith("FAIL ")]
        summary.append(f"FAIL {failed} of {ran}")
    else:
        summary.append(f"PASS {ran} tests")
    seconds = time.time() - moment(folder / "start")
    state = (lines_of(folder / "machine") + ["", "machine unknown"])[1]
    first = (lines_of(folder / "pid") or ["0"])[0]
    span = pid_span()
    processes = f"{(os.getpid() - int(first)) % span} processes" if span and first != "0" else "processes unknown"
    summary.append(f"time: {seconds:.1f} s; {state}; {processes}")
    summary += lines_of(folder / "last-line") + lines_of(folder / "ran-line")
    for line in out + summary:
        print(line)
    (folder / "summary").write_bytes("".join(f"{line}\n" for line in summary).encode())
    results.mkdir(parents=True, exist_ok=True)
    head = f"# {time.time():.0f}\t{seconds:.1f}\t{state}; {processes}\t{part}\n"
    (results / "last-times.tsv").write_bytes((head + "".join(f"{row}\n" for row in rows)).encode())
    return 1 if failed else 0


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")
    if sys.argv[1] == "stamp":
        stamp(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "report":
        sys.exit(report(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], "".join(sys.argv[5:])))
    else:
        sys.exit(f"times.py: no such step: {sys.argv[1]}")


if __name__ == "__main__":
    main()
