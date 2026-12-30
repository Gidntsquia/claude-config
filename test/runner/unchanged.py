"""unchanged.py <kept> <version> <keys> <shell files>   which files shellcheck has to read, for test/runner/checks.sh.

Stdin names the files to check, one a line, and the file <shell files> every shell file here. Prints those of them
that did not pass before as they are now, and writes the key of each to <keys>; checks.sh adds those to <kept> when
shellcheck found nothing in them. ruff keeps such a list of its own; shellcheck has none, and reading the same 54 files
again was a quarter of a full run's processor time (2026-12-29).
A key is made of shellcheck's version, .shellcheckrc, the file's path and text, and the text of every shell file named
in a line that sources one (`. x`, `source x`, `# shellcheck source=x`), and of those these source: shellcheck follows
such lines, so what it says of a file can change with another one.
"""

import hashlib
import os
import re
import sys

SOURCES = re.compile(rb"^.*(?:(?:^|[\s;&|({])(?:\.|source)\s|source=).*$", re.M)
MOST = 4000  # lines in <kept>; the older ones go when there are more


def text_of(path: str) -> bytes:
    try:
        with open(path, "rb") as file:
            return file.read()
    except OSError:
        return b""


def lines_of(path: str) -> list[str]:
    return text_of(path).decode("utf-8", "replace").splitlines()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    kept, version, keys, listed = sys.argv[1:]
    asked = [line for line in sys.stdin.read().splitlines() if line]
    texts = {path: text_of(path) for path in {*lines_of(listed), *asked}}
    names = {path: os.path.basename(path).encode() for path in texts}
    named = {}  # a file: the shell files whose name stands in a line of it that sources one

    def reached_from(path: str) -> set:
        found, look = {path}, [path]
        while look:
            at = look.pop()
            if at not in named:
                lines = b"\n".join(SOURCES.findall(texts[at]))
                named[at] = [other for other, name in names.items() if name in lines]
            look += [other for other in named[at] if other not in found]
            found.update(named[at])
        return found

    rules = hashlib.sha256(version.encode() + b"\0" + text_of(".shellcheckrc")).hexdigest()
    hashes = {path: hashlib.sha256(text).hexdigest() for path, text in texts.items()}
    before = lines_of(kept)
    known = set(before)
    new = []
    for path in asked:
        parts = [rules, path, *(f"{other} {hashes[other]}" for other in sorted(reached_from(path)))]
        key = hashlib.sha256("\n".join(parts).encode()).hexdigest()
        if key not in known:
            new.append(key)
            print(path)
    with open(keys, "w", encoding="utf-8") as file:
        file.write("".join(f"{key}\n" for key in new))
    if len(before) > MOST:
        shorter = f"{kept}.{os.getpid()}"
        with open(shorter, "w", encoding="utf-8") as file:
            file.write("".join(f"{key}\n" for key in before[-MOST // 2 :]))
        os.replace(shorter, kept)


if __name__ == "__main__":
    main()
