"""times.py machine|stamp|judge ...   the seconds of a test run, for test/run.

machine <folder>        writes <folder>/machine: `busy` or `quiet`, then the load per core, the power source and Low
                        Power Mode in one line. Busy is a load per core of 0.5 or more, battery power or Low Power
                        Mode, read before the first test because the suite raises the load. CI=true is never busy;
                        TEST_RUN_BUSY=1 or 0 says which it is, for a test of the limits.
stamp <file>            passes stdin on and keeps each line with the moment it came, so a setup_file's seconds show
judge <folder>          prints a FAIL line (quiet) or a WARN line (busy) for each test, setup_file and lane step over
                        its limit in test/limits.txt, and writes the five slowest tests to <folder>/slowest
"""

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
        battery = "Battery Power" in said("pmset", "-g", "batt")
        low = bool(re.search(r"lowpowermode\s+1", said("pmset", "-g")))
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
    (folder / "machine").write_text(f"{state}\n{', '.join(parts)}: {state}\n", encoding="utf-8")


def stamp(kept: Path) -> None:
    with kept.open("w", encoding="utf-8") as out:
        for line in sys.stdin:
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
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def judge(folder: Path) -> None:
    limit = limits()
    busy = (lines_of(folder / "machine") or ["quiet"])[0] == "busy"
    about = {}  # a test's name: its file, whether it is slow, whether its file reads a scenario
    for line in lines_of(folder / "tests"):
        name, slow, story, test = line.split("\t", 3)
        about.setdefault(test, (name, slow == "1", story == "1"))
    over = []  # (what, seconds, limit)
    took = []
    apart = []  # what is no test: each file's setup_file and each lane step, with its seconds
    last = last_file = None
    for line in lines_of(folder / "bats.stamped"):
        at, _, text = line.partition("\t")
        test = TEST_LINE.match(text)
        if not test:
            if PLAN_LINE.match(text):
                last = float(at)
            continue
        name, seconds = test[1], int(test[2]) / 1000
        file, slow, story = about.get(name, ("", False, False))
        took.append((int(test[2]), name))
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
    for line in lines_of(folder / "lane-times"):
        name, _, seconds = line.partition("\t")
        apart.append((float(seconds or 0), name))
        if float(seconds or 0) > limit["lane"]:
            over.append((name, float(seconds), limit["lane"]))
    for what, seconds, allowed in over:
        if busy:
            print(
                f"WARN {what}: took {seconds:.1f} s, over its limit of {allowed:g} s; a warning, because the machine is busy"
            )
        else:
            print(f"FAIL {what}: took {seconds:.1f} s, over its limit of {allowed:g} s ({LIMITS.as_posix()})")
    slowest = [f"slowest: {ms} ms  {name}" for ms, name in sorted(took, reverse=True)[:5]]
    if apart:
        longest = ", ".join(f"{name} {seconds:.1f} s" for seconds, name in sorted(apart, reverse=True)[:3])
        slowest.append(f"beside the tests: {longest}")
    (folder / "slowest").write_bytes("".join(f"{line}\n" for line in slowest).encode())


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")
    if sys.argv[1] == "stamp":
        stamp(Path(sys.argv[2]))
    elif sys.argv[1] == "machine":
        machine(Path(sys.argv[2]))
    else:
        judge(Path(sys.argv[2]))


if __name__ == "__main__":
    main()
