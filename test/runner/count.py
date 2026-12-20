"""count.py <folder> [words]   the files the tests are in, and how many tests there may be: the first step of test/run.

Into <folder> go `bats` and `pytest` (the test files, one a line, in the order they run), `stories` (the scenarios the
run starts beside them) and `last-line`. Prints a FAIL line for each thing wrong; more tests than test/ceiling.txt
allows ends the run (exit 1). With words (test/run --test) no file waits for a scenario: each runs its own.
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple, Optional

TEST_FILES = ["*.bats", "*/test_*.py", ":!test/fixtures"]
CEILING = Path("test/ceiling.txt")
BATS_TEST = re.compile(r"@test +[\"']?(.*[^\"' ])[\"']? *\{")
PYTHON_TEST = re.compile(r" *(?:async )?def (test_\w+)")
REASON = re.compile(r" *#.*why: (?:bug \S|branch [^ ]+:\S)")
BETWEEN_REASON_AND_TEST = re.compile(r" *[#@]")
READS_STORY = re.compile(r"^[^#\n]*\bstory ([a-z]+)(?:;|$)", re.M)
NO_REASON = (
    'new since origin/main, and no line above it says "# why: bug <commit or issue>" or "# why: branch <file:function>"'
)


class Test(NamedTuple):
    name: str
    has_reason: bool


def git(*words: str) -> Optional[str]:
    """What git prints, or None when it fails: no origin/main, or nothing found."""
    run = subprocess.run(["git", *words], check=False, capture_output=True, encoding="utf-8")
    return run.stdout if run.returncode == 0 else None


def tests_in(text: str) -> list[Test]:
    """The tests of one file's text. The reason stands in a comment right above the test."""
    tests = []
    has_reason = False
    for line in text.splitlines():
        test = BATS_TEST.match(line) or PYTHON_TEST.match(line)
        if test:
            tests.append(Test(test[1], has_reason))
            has_reason = False
        elif REASON.match(line):
            has_reason = True
        elif not BETWEEN_REASON_AND_TEST.match(line):
            has_reason = False
    return tests


def has_test(text: str, words: str) -> bool:
    return any(words in test.name for test in tests_in(text))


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
    ceiling = ceiling_for(len(tests))

    base = (git("merge-base", "HEAD", "origin/main") or "").strip()
    now = Counter(test.name for test in tests)
    before = names_at(base) if base else Counter()
    added = now - before
    if base:
        for test in tests:
            if test.name in added and not test.has_reason:
                print(f"FAIL {test.name}: {NO_REASON}")

    stories = {}
    if not words:
        stories = {name: story[1] for name, text in texts.items() if (story := READS_STORY.search(text))}
    chosen = [name for name, text in texts.items() if has_test(text, words)]
    bats = [name for name in chosen if name.endswith(".bats")]
    write_lines(folder / "bats", sorted(bats, key=lambda name: name in stories))
    write_lines(folder / "stories", list(stories.values()))
    write_lines(folder / "pytest", [name for name in chosen if name.endswith(".py")])
    last_line = (
        f"tests: {len(tests)} of {ceiling}; added {sum(added.values())}, deleted {sum((before - now).values())}, "
        f"ceiling {ceiling_change(ceiling, base)}"
    )
    write_lines(folder / "last-line", [last_line])


if __name__ == "__main__":
    main()
