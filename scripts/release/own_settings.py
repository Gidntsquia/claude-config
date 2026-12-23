#!/usr/bin/env python3
"""The settings file of the dirty start state (install-dirty.bash): make the user's own edit, check what the update left.

usage: own_settings.py edit <settings.json> <the release's>    change one line the release changed too; print it
       own_settings.py holds-release <settings.json> <the release's>
                                                               every value of the release's is there but the one
                                                               the user changed, and no hook is listed twice
       own_settings.py holds-own <settings.json>               the keys of OWN_SETTINGS are there
"""

import difflib
import json
import re
import sys
from pathlib import Path

OWN_WORDS = ("my-own-hook", "my-own-tool")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def changed_lines(old, new):
    """The numbers of the old lines that the new text replaced or dropped."""
    for tag, start, end, _, _ in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag in {"replace", "delete"}:
            yield from range(start, end)


def own_version(line, line_before):
    """The line as the user would have changed it, or None when it holds neither a hook command nor a rule."""
    command = re.match(r'^(\s*)"command": "(.*)"(,?)$', line)
    if command:
        return '{}"command": "echo my-own-hook >/dev/null; {}"{}'.format(*command.groups())
    if re.match(r'^\s*"[^"]*",?$', line) and line_before.rstrip().endswith(("[", ",")):
        return re.sub(r'"[^"]*"', '"Bash(my-own-tool:*)"', line, count=1)
    return None


def edit(path, release_path):
    old = Path(path).read_text(encoding="utf-8").split("\n")
    new = Path(release_path).read_text(encoding="utf-8").split("\n")
    for number in changed_lines(old, new):
        changed = own_version(old[number], old[number - 1])
        if changed is not None:
            old[number] = changed
            Path(path).write_bytes("\n".join(old).encode("utf-8"))
            print(f"line {number + 1}: {changed.strip()[:100]}")
            return
    sys.exit("no line of the settings file that the release changed holds a rule or a hook command")


def missing(mine, release, path=""):
    """The paths of the release's values that mine lacks; a value the user wrote is none of them."""
    if isinstance(release, dict):
        if not isinstance(mine, dict):
            return [path]
        absent = [f"{path}/{key}" for key in release if key not in mine]
        return absent + [
            found for key in release if key in mine for found in missing(mine[key], release[key], f"{path}/{key}")
        ]
    if isinstance(release, list):
        if not isinstance(mine, list):
            return [path]
        return [
            found
            for number, entry in enumerate(release)
            if entry not in mine
            for found in missing_from_twin(mine, entry, f"{path}[{number}]")
        ]
    if mine == release or (isinstance(mine, str) and any(word in mine for word in OWN_WORDS)):
        return []
    return [path]


def missing_from_twin(mine, entry, path):
    """An entry that is not there as the release has it may be the one the user edited, which stays one entry."""
    twins = [
        other
        for other in mine
        if isinstance(entry, dict)
        and isinstance(other, dict)
        and any(key in other and other[key] == value for key, value in entry.items())
    ]
    return min((missing(twin, entry, path) for twin in twins), key=len, default=[path])


def holds_release(path, release_path):
    mine, release = read(path), read(release_path)
    gone = missing(mine, release)
    if gone:
        sys.exit(f"the release's values missing from the merged file: {gone[:6]}")
    for event, entries in release.get("hooks", {}).items():
        wanted = [entry.get("matcher") for entry in entries]
        found = [entry.get("matcher") for entry in mine.get("hooks", {}).get(event, [])]
        twice = sorted({str(matcher) for matcher in wanted if found.count(matcher) > wanted.count(matcher)})
        if twice:
            sys.exit(f"{event} lists more entries than the release for matcher {twice}")


def holds_own(path):
    settings = read(path)
    commands = [hook.get("command", "") for entry in settings["hooks"]["PreToolUse"] for hook in entry.get("hooks", [])]
    wrong = [
        name
        for name, right in {
            "model": settings.get("model") == "opus",
            "cleanupPeriodDays": settings.get("cleanupPeriodDays") == 365,
            "own deny rule": "Bash(rm -rf:*)" in settings["permissions"]["deny"],
            "own hook": any("my-own-settings-hook" in command for command in commands),
        }.items()
        if not right
    ]
    if wrong:
        sys.exit(f"not as the user left it: {', '.join(wrong)}")


COMMANDS = {"edit": edit, "holds-release": holds_release, "holds-own": holds_own}

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    COMMANDS[sys.argv[1]](*sys.argv[2:])
