"""count.py <folder> [words]   the files the tests are in, and how many tests there may be: the first step of test/run.

Into <folder> go `bats` and `pytest` (the test files, one a line, in the order they run), `stories` (the scenarios the
run starts beside them), `tests` (file, slow, reads a scenario, name: the bats tests this run starts) and `last-line`.
Prints a FAIL line for each thing wrong; more tests than test/ceiling.txt allows, or more `slow` ones than
test/limits.txt allows, ends the run (exit 1). With words (test/run --test) no file waits for a scenario: each runs
its own. A test tagged `slow` (`# bats test_tags=slow` above it, or `# bats file_tags=slow`) and a scenario read by
`slow_story` run only with CI=true. A ceiling or limit looser than at the merge-base with origin/main is a FAIL.
"""

import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple, Optional

TEST_FILES = ["*.bats", "*/test_*.py", ":!test/fixtures"]
CEILING = Path("test/ceiling.txt")
LIMITS = Path("test/limits.txt")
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
        before = git("show", f"{commit}:{CEILING.as_posix()}")
        if before and now > int(before):
            found.append(f"{CEILING.as_posix()} is {now}, and {int(before)} {where}")
            break
    limits = numbers(LIMITS.read_text(encoding="utf-8")) if LIMITS.exists() else {}
    for name, was in numbers(git("show", f"{base}:{LIMITS.as_posix()}")).items():
        if limits.get(name, float("inf")) > was:
            found.append(f"{LIMITS.as_posix()}: {name} is {limits.get(name, 'gone')}, and {was:g} on origin/main")
    return found


def names_at(commit: str) -> Counter:
    """How often each test name stood in the test files of that commit."""
    lines = git("grep", "-hE", "^@test |^ *(async )?def test_", commit, "--", *TEST_FILES)
    return Counter(test.name for test in tests_in(lines or ""))


def ceiling_for(count: int) -> int:
    """The most tests there may be; fewer tests lower it, only the user raises it."""
    ceiling = int(CEILING.read_text(encoding="utf-8")) if CEILING.exists() else 0
    if count > ceiling:
        sys.exit(
            f"FAIL tests {count} over ceiling {ceiling}: delete a test or ask the user to raise {CEILING.as_posix()}"
        )
    if count < ceiling:
        CEILING.write_text(f"{count}\n", encoding="utf-8")
        print(f"ceiling lowered to {count}")
    return count


def ceiling_change(ceiling: int, base: Optional[str]) -> str:
    before = git("show", f"{base}:{CEILING.as_posix()}") if base else None
    return f"raised from {before.strip()}" if before and ceiling > int(before) else "same"


def write_lines(path: Path, lines: list[str]) -> None:
    path.write_bytes("".join(f"{line}\n" for line in lines).encode())


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")
    folder = Path(sys.argv[1])
    words = "".join(sys.argv[2:])

    listed = git("ls-files", "--cached", "--others", "--exclude-standard", "--", *TEST_FILES) or ""
    texts = {name: Path(name).read_text(encoding="utf-8") for name in listed.splitlines() if Path(name).is_file()}
    tests = [test for text in texts.values() for test in tests_in(text)]
    written = int(CEILING.read_text(encoding="utf-8")) if CEILING.exists() else 0  # before fewer tests lower it
    ceiling = ceiling_for(len(tests))
    limits = numbers(LIMITS.read_text(encoding="utf-8")) if LIMITS.exists() else {}
    slow = sum(test.slow for test in tests)
    if slow > limits.get("slow_tests", float("inf")):
        sys.exit(
            f"FAIL slow tests {slow} over ceiling {limits['slow_tests']:g}: make one short or delete one; "
            f"{ONLY_USER} ({LIMITS.as_posix()})"
        )
    if slow < limits.get("slow_tests", slow):  # as with test/ceiling.txt, fewer tests leave no room to grow back
        print(
            f"FAIL {LIMITS.as_posix()}: slow_tests is {limits['slow_tests']:g} and {slow} tests are slow: "
            f"lower it to {slow}; {ONLY_USER}"
        )

    base = (git("merge-base", "HEAD", "origin/main") or "").strip()
    now = Counter(test.name for test in tests)
    before = names_at(base) if base else Counter()
    added = now - before
    if base:
        for test in tests:
            if test.name in added and not test.has_reason:
                print(f"FAIL {test.name}: {NO_REASON}")

        for line in looser(base, written):
            print(f"FAIL {line}: {ONLY_USER}")

    everything = os.environ.get("CI") == "true"
    reads = {name: story for name, text in texts.items() if (story := READS_STORY.search(text))}
    named = {name: [test for test in tests_in(text) if words in test.name] for name, text in texts.items()}
    starts = {name: [test for test in found if everything or not test.slow] for name, found in named.items()}
    left_out = sum(len(named[name]) - len(starts[name]) for name in named)
    if left_out:
        print(f"skipped: {left_out} slow tests: CI runs them, and so does CI=true test/run")
    chosen = [name for name, found in starts.items() if found]
    stories = {}
    if not words:
        stories = {name: story[2] for name, story in reads.items() if name in chosen and (everything or not story[1])}
    bats = sorted((name for name in chosen if name.endswith(".bats")), key=lambda name: name in stories)
    write_lines(folder / "bats", bats)
    write_lines(folder / "stories", list(stories.values()))
    write_lines(
        folder / "tests",
        [f"{name}\t{int(test.slow)}\t{int(name in reads)}\t{test.name}" for name in bats for test in starts[name]],
    )
    write_lines(folder / "pytest", [name for name in chosen if name.endswith(".py")])
    last_line = (
        f"tests: {len(tests)} of {ceiling}; added {sum(added.values())}, deleted {sum((before - now).values())}, "
        f"ceiling {ceiling_change(ceiling, base)}"
    )
    write_lines(folder / "last-line", [last_line])


if __name__ == "__main__":
    main()
