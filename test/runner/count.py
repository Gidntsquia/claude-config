"""count.py <folder> [words]   the files the tests are in, and how many tests there may be: the first step of test/run.

Into <folder> go `bats`, `driven` and `pytest` (the test files, one a line, in the order they run: `driven` are the
.bats files test/runner/drive.py runs without bats, which is every one without a `# stays bats: <why>` line (`# stays
bats in CI: <why>` keeps a file on bats only with CI=true), and none on Windows or with TEST_DRIVER=bats), `bats-filter` (the names bats is held to, when not every test runs),
`stories` (the scenarios the run starts beside them), `tests` (file, slow, reads a scenario, name: the tests of .bats
files this run starts), `machine` (times.py) and `last-line`.
With TEST_CHANGED naming a file of changed paths (a plain run), only the tests test/map.txt gives for those paths
start, and `ran-line` says how many of the local ones that is; a path under no line of the map starts them all.
A line of test/map.txt that names a missing file, and a test file in no line of it, is a FAIL.
Prints a FAIL line for each thing wrong; more tests than test/ceiling.txt allows, or more `slow` ones than
test/limits.txt allows, ends the run (exit 1). With words (test/run --test) no file waits for a scenario: each runs
its own. A test tagged `slow` (`# bats test_tags=slow` above it, or `# bats file_tags=slow`) and a scenario read by
`slow_story` run only with CI=true. A ceiling or limit looser than at the merge-base with origin/main is a FAIL.
"""

import fnmatch
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple, Optional

import times

TEST_FILES = ["*.bats", "*/test_*.py", ":!test/fixtures"]
CEILING = Path("test/ceiling.txt")
LIMITS = Path("test/limits.txt")
MAP = Path("test/map.txt")
STAYS_BATS = re.compile(r"^# stays bats( in CI)?: \S", re.M)
# the order drive.py takes its files in; the others follow by name, and the last one waits for a window of some seconds
DRIVE_ORDER = ["statusline", "hooks-missing", "judge-loop", "agents", "skills"]
DRIVE_LAST = "tmux"
# driven too, but by a second start of drive.py beside the lane, before the files that need bats: the two streams are
# about equally long that way (2026-12-29)
DRIVEN_FIRST_STREAM = ["judge-loop", "tools", "skills", "tmux"]
# the scenario that begins before the others: its panes sleep while the rest of the run goes on
FIRST_STORY = "panes"
FILTER_SPECIAL = re.compile(r"[][\\.*^$()+?{}|]")
ONLY_USER = "only the user raises it"
TEST_TAGS = re.compile(r" *# bats test_tags=(.*)")
FILE_TAGS = re.compile(r"^# bats file_tags=(.*)", re.M)
BATS_TEST = re.compile(r"@test +[\"']?(.*[^\"' ])[\"']? *\{")
PYTHON_TEST = re.compile(r" *(?:async )?def (test_\w+)")
REASON = re.compile(r" *#.*why: (?:bug \S|branch [^ ]+:\S)")
BETWEEN_REASON_AND_TEST = re.compile(r" *[#@]")
READS_STORY = re.compile(r"^[^#\n]*\b(slow_)?story ([a-z]+)(?:;|$)", re.M)
NO_REASON = (
    'new since origin/main, and no line above it says "# why: bug <commit or issue>" or "# why: branch <file:function>"'
)


class Test(NamedTuple):
    name: str
    has_reason: bool
    slow: bool = False


def tagged_slow(tags: str) -> bool:
    return "slow" in [tag.strip() for tag in tags.split(",")]


KEPT = {}  # `<commit>:<path>`: that file's text then, or None


def keep(specs: list[str]) -> None:
    """Reads these files of earlier commits in one start of git, for `then`."""
    run = subprocess.run(
        ["git", "cat-file", "--batch"],
        check=False,
        capture_output=True,
        input="".join(f"{spec}\n" for spec in specs).encode(),
    )
    rest = run.stdout
    for spec in specs:
        head, _, rest = rest.partition(b"\n")
        words = head.split()
        if len(words) == 3 and words[1] == b"blob":
            size = int(words[2])
            KEPT[spec] = rest[:size].decode("utf-8", "replace")
            rest = rest[size + 1 :]
        else:
            KEPT[spec] = None


def then(commit: str, path: Path) -> Optional[str]:
    """The file as that commit has it, or None."""
    spec = f"{commit}:{path.as_posix()}"
    if spec not in KEPT:
        keep([spec])
    return KEPT[spec]


class Both:
    """What this prints goes to the terminal and to <folder>/count, which the end of the run reads."""

    def __init__(self, path: Path) -> None:
        self.file = path.open("w", encoding="utf-8", newline="\n")
        self.out = sys.stdout

    def write(self, text: str) -> int:
        self.file.write(text)
        self.file.flush()
        return self.out.write(text)

    def flush(self) -> None:
        self.out.flush()


def stop(why: str) -> None:
    print(why)
    sys.exit(1)


def is_test_file(name: str) -> bool:
    """*.bats anywhere and test_*.py in a folder, but no fixture."""
    if name.startswith("test/fixtures/"):
        return False
    return name.endswith(".bats") or (
        "/" in name and name.rsplit("/", 1)[1].startswith("test_") and name.endswith(".py")
    )


def git(*words: str) -> Optional[str]:
    """What git prints, or None when it fails: no origin/main, or nothing found."""
    run = subprocess.run(["git", *words], check=False, capture_output=True, encoding="utf-8")
    return run.stdout if run.returncode == 0 else None


def tests_in(text: str) -> list[Test]:
    """The tests of one file's text. The reason stands in a comment right above the test."""
    tests = []
    has_reason = slow = False
    file_tags = FILE_TAGS.search(text)
    file_slow = bool(file_tags) and tagged_slow(file_tags[1])
    for line in text.splitlines():
        test = BATS_TEST.match(line) or PYTHON_TEST.match(line)
        tags = TEST_TAGS.match(line)
        if test:
            tests.append(Test(test[1], has_reason, slow or file_slow))
            has_reason = slow = False
        elif tags:
            slow = tagged_slow(tags[1])
        elif REASON.match(line):
            has_reason = True
        elif not BETWEEN_REASON_AND_TEST.match(line):
            has_reason = slow = False
    return tests


def numbers(text: Optional[str]) -> dict[str, float]:
    """The `name number` lines of test/limits.txt."""
    found = {}
    for line in (text or "").splitlines():
        words = line.split("#")[0].split()
        if len(words) == 2:
            found[words[0]] = float(words[1])
    return found


def looser(base: Optional[str], now: int) -> list[str]:
    """What this tree allows that the merge-base with origin/main, or for the ceiling the last commit, does not."""
    if not base:
        return []
    found = []
    # the last commit too: fewer tests lower the ceiling there before origin/main has it
    for commit, where in ((base, "on origin/main"), ("HEAD", "at the last commit")):
        before = then(commit, CEILING)
        if before and now > int(before):
            found.append(f"{CEILING.as_posix()} is {now}, and {int(before)} {where}")
            break
    limits = numbers(LIMITS.read_text(encoding="utf-8")) if LIMITS.exists() else {}
    there = numbers(then(base, LIMITS))
    # a number origin/main does not have yet (the aims, until they are pushed) is held to the last commit's
    last = {name: was for name, was in numbers(then("HEAD", LIMITS)).items() if name not in there}
    for numbers_then, where in ((there, "on origin/main"), (last, "at the last commit")):
        for name, was in numbers_then.items():
            if limits.get(name, float("inf")) > was:
                found.append(f"{LIMITS.as_posix()}: {name} is {limits.get(name, 'gone')}, and {was:g} {where}")
    return found


class Rule(NamedTuple):
    number: int
    pattern: str
    targets: list[str]

    def holds(self, path: str) -> bool:
        if self.pattern.endswith("/"):
            return path.startswith(self.pattern)
        if any(sign in self.pattern for sign in "*?["):
            return fnmatch.fnmatchcase(path, self.pattern)
        return path == self.pattern


def rules_of(text: str) -> list[Rule]:
    """The lines of test/map.txt: a path, a folder (ends in /) or a pattern, then what a change under it runs."""
    rules = []
    for number, line in enumerate(text.splitlines(), 1):
        words = line.split("#")[0].split()
        if words:
            rules.append(Rule(number, words[0], words[1:]))
    return rules


def map_faults(rules: list[Rule], test_files: list[str], every_file: list[str]) -> list[str]:
    """What is wrong in test/map.txt, a line each."""
    found = []
    in_a_line = set()
    for rule in rules:
        where = f"{MAP.as_posix()} line {rule.number} ({rule.pattern})"
        if not rule.targets:
            found.append(f"{where}: names no test file, `all` or `-`")
        for target in rule.targets:
            file = target.split(":")[0]
            in_a_line.add(file)
            if file not in ("all", "-") and not Path(file).is_file():
                found.append(f"{where}: no such test file: {file}")
        if not any(rule.holds(path) for path in every_file):
            found.append(f"{where}: no file is under it")
    found += [f"{MAP.as_posix()}: {file} stands in no line" for file in test_files if file not in in_a_line]
    return found


def touched(rules: list[Rule], changed: list[str], test_files: list[str]) -> Optional[dict]:
    """Per test file the words one of its tests must hold (an empty set: every test), or None: run them all."""
    chosen: dict[str, set] = {}
    for path in changed:
        targets = [target for rule in rules if rule.holds(path) for target in rule.targets]
        if path in test_files:
            targets.append(path)
        if not targets or "all" in targets:
            return None
        for target in targets:
            file, _, words = target.partition(":")
            if file == "-":
                continue
            if not words or chosen.get(file) == set():
                chosen[file] = set()
            else:
                chosen.setdefault(file, set()).add(words)
    return chosen


def by_drive_order(name: str) -> tuple:
    stem = Path(name).stem
    return (stem == DRIVE_LAST, DRIVE_ORDER.index(stem) if stem in DRIVE_ORDER else len(DRIVE_ORDER), name)


def names_at(commit: str) -> Counter:
    """How often each test name stood in the test files of that commit."""
    lines = git("grep", "-hE", "^@test |^ *(async )?def test_", commit, "--", *TEST_FILES)
    return Counter(test.name for test in tests_in(lines or ""))


def ceiling_for(count: int) -> int:
    """The most tests there may be; fewer tests lower it, only the user raises it."""
    ceiling = int(CEILING.read_text(encoding="utf-8")) if CEILING.exists() else 0
    if count > ceiling:
        stop(f"FAIL tests {count} over ceiling {ceiling}: delete a test or ask the user to raise {CEILING.as_posix()}")
    if count < ceiling:
        CEILING.write_text(f"{count}\n", encoding="utf-8")
        print(f"ceiling lowered to {count}")
    return count


def ceiling_change(ceiling: int, base: Optional[str]) -> str:
    before = then(base, CEILING) if base else None
    return f"raised from {before.strip()}" if before and ceiling > int(before) else "same"


def write_lines(path: Path, lines: list[str]) -> None:
    path.write_bytes("".join(f"{line}\n" for line in lines).encode())


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")
    folder = Path(sys.argv[1])
    words = "".join(sys.argv[2:])
    sys.stdout = Both(folder / "count")
    (folder / "said").mkdir()  # the static checks' (checks.sh)
    times.machine(folder)

    every_file = (git("ls-files", "--cached", "--others", "--exclude-standard") or "").splitlines()
    listed = [name for name in every_file if is_test_file(name)]
    texts = {name: Path(name).read_text(encoding="utf-8") for name in listed if Path(name).is_file()}
    tests = [test for text in texts.values() for test in tests_in(text)]
    written = int(CEILING.read_text(encoding="utf-8")) if CEILING.exists() else 0  # before fewer tests lower it
    ceiling = ceiling_for(len(tests))
    limits = numbers(LIMITS.read_text(encoding="utf-8")) if LIMITS.exists() else {}
    slow = sum(test.slow for test in tests)
    if slow > limits.get("slow_tests", float("inf")):
        stop(
            f"FAIL slow tests {slow} over ceiling {limits['slow_tests']:g}: make one short or delete one; "
            f"{ONLY_USER} ({LIMITS.as_posix()})"
        )
    if slow < limits.get("slow_tests", slow):  # as with test/ceiling.txt, fewer tests leave no room to grow back
        print(
            f"FAIL {LIMITS.as_posix()}: slow_tests is {limits['slow_tests']:g} and {slow} tests are slow: "
            f"lower it to {slow}; {ONLY_USER}"
        )

    # test/run asked git for the merge-base already (TEST_BASE, empty without an origin/main)
    base = os.environ.get("TEST_BASE")
    if base is None:
        base = (git("merge-base", "HEAD", "origin/main") or "").strip()
    if base:
        keep([f"{commit}:{path.as_posix()}" for commit in (base, "HEAD") for path in (CEILING, LIMITS)])
    now = Counter(test.name for test in tests)
    before = names_at(base) if base else Counter()
    added = now - before
    if base:
        for test in tests:
            if test.name in added and not test.has_reason:
                print(f"FAIL {test.name}: {NO_REASON}")

        for line in looser(base, written):
            print(f"FAIL {line}: {ONLY_USER}")

    rules = rules_of(MAP.read_text(encoding="utf-8")) if MAP.exists() else []
    changed_file = os.environ.get("TEST_CHANGED", "")
    for line in map_faults(rules, list(texts), every_file) if MAP.exists() else []:
        print(f"FAIL {line}")
    plain = bool(changed_file and not words and MAP.exists())
    part = None  # a plain run: what the map gives for the changed paths, or None for every test
    if plain:
        part = touched(rules, Path(changed_file).read_text(encoding="utf-8").splitlines(), list(texts))

    def named(name: str, test: Test) -> bool:
        if part is not None:
            return name in part and (not part[name] or any(word in test.name for word in part[name]))
        return words in test.name

    everything = os.environ.get("CI") == "true"
    reads = {name: story for name, text in texts.items() if (story := READS_STORY.search(text))}
    local = {name: [test for test in tests_in(text) if everything or not test.slow] for name, text in texts.items()}
    starts = {name: [test for test in found if named(name, test)] for name, found in local.items()}
    left_out = sum(1 for name, text in texts.items() for test in tests_in(text) if test.slow and named(name, test))
    if left_out and not everything:
        print(f"skipped: {left_out} slow tests: CI runs them, and so does CI=true test/run")
    chosen = [name for name, found in starts.items() if found]
    stories = {}
    if not words:
        stories = {name: story[2] for name, story in reads.items() if name in chosen and (everything or not story[1])}
    no_driver = sys.platform == "win32" or os.environ.get("TEST_DRIVER") == "bats"

    def stays_bats(name: str) -> bool:
        stays = STAYS_BATS.search(texts[name])
        return no_driver or bool(stays and (everything or not stays[1]))

    with_bats = [name for name in chosen if name.endswith(".bats") and stays_bats(name)]
    bats = sorted(with_bats, key=lambda name: name in stories)
    driven = sorted((name for name in chosen if name.endswith(".bats") and name not in with_bats), key=by_drive_order)
    write_lines(folder / "bats", bats)
    beside_lane = [name for name in driven if Path(name).stem in DRIVEN_FIRST_STREAM]
    write_lines(folder / "driven", [name for name in driven if name not in beside_lane])
    write_lines(folder / "driven-first", beside_lane)
    if words or part is not None:
        names = [FILTER_SPECIAL.sub(lambda sign: "\\" + sign[0], test.name) for name in bats for test in starts[name]]
        write_lines(folder / "bats-filter", [f"^({'|'.join(names)})$"])
    write_lines(folder / "stories", sorted(stories.values(), key=lambda story: story != FIRST_STORY))
    write_lines(
        folder / "tests",
        [
            f"{name}\t{int(test.slow)}\t{int(name in reads)}\t{test.name}"
            for name in bats + driven
            for test in starts[name]
        ],
    )
    write_lines(folder / "pytest", [name for name in chosen if name.endswith(".py")])
    if plain:
        ran, of = (sum(len(found) for found in group.values()) for group in (starts, local))
        write_lines(folder / "ran-line", [f"ran {ran} of {of} local tests; --all runs the rest"])
    last_line = (
        f"tests: {len(tests)} of {ceiling}; added {sum(added.values())}, deleted {sum((before - now).values())}, "
        f"ceiling {ceiling_change(ceiling, base)}"
    )
    write_lines(folder / "last-line", [last_line])


if __name__ == "__main__":
    main()
