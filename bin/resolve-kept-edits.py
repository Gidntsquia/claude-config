#!/usr/bin/env python3
"""Resolve the conflicts an update leaves, keeping your lines and adding the release's (UPDATING.md steps 6 and 7).

Usage: resolve-kept-edits.py [clone] [--mine theirs|ours]

Run it when `git stash pop` (step 7) or `git merge <tag>` (step 6) stops on a conflict. For every conflicted file:
  - a .json file is merged value by value from the three versions git holds (the old release, yours, the new
    release): a value you changed keeps your value, a list keeps the release's entries and adds the ones you
    added, an entry you edited stays one entry (your values in it, the release's other changes beside them),
    everything else is the release's. The result must parse as JSON.
  - any other text file keeps both sides' lines where they clash (yours first), with no conflict markers.
After a stash pop (--mine theirs, the default) every edit is left uncommitted and unstaged, as a clean pop
would leave it; drop the stash afterwards with `git stash drop`. After a merge (--mine ours) each resolved file is
staged; finish with `git commit --no-edit`.
Exits 0 when every conflicted file was resolved. Exits 1 and names each file it left alone (one side deleted it,
it is binary, or its JSON does not parse): ask the user about those. It never discards a file. Standard library only.
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


class Unresolved(Exception):
    """Why a conflicted file was left alone."""


def git(repo, *args, check=True):
    done = subprocess.run(["git", "-C", repo, *args], check=False, capture_output=True)
    if check and done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done


def conflicted_files(repo):
    names = git(repo, "diff", "--name-only", "--diff-filter=U", "-z").stdout.decode()
    return [name for name in names.split("\0") if name]


def version(repo, stage, path):
    """The file's bytes at an index stage (1 old release, 2 ours, 3 theirs), or None when that side has no file."""
    done = git(repo, "show", f":{stage}:{path}", check=False)
    return done.stdout if done.returncode == 0 else None


# --- JSON, value by value: base is the old release, mine is the user's, release is the new one ---


def shared_values(one, other):
    """How many keys two entries share with equal values; 0 when they are not both objects."""
    if not (isinstance(one, dict) and isinstance(other, dict)):
        return 0
    return sum(1 for key in one if key in other and one[key] == other[key])


def most_like(entry, entries):
    """The one of entries most like entry (an edited copy of it), or None."""
    best = max(entries, key=lambda other: shared_values(entry, other), default=None)
    return best if shared_values(entry, best) else None


def pair_edits(removed, added):
    """The user's edits as (old entry, edited entry) pairs, and the added entries that are no edit of an old one."""
    edits, new = [], list(added)
    for old in removed:
        edited = most_like(old, new)
        if edited is not None:
            edits.append((old, edited))
            new.remove(edited)
    return edits, new


def merge_list(base, mine, release):
    """The release's entries without the ones the user removed, an edited entry in its place, then the user's new ones.

    An entry the user edited is one entry afterwards, never two: where the release edited the same entry, the two
    edits are merged value by value (the user's value wins where both changed it), so no hook ends up listed twice.
    """
    removed = [entry for entry in base if entry not in mine]
    edits, new = pair_edits(removed, [entry for entry in mine if entry not in base])
    merged = []
    for entry in release:
        edited = next((after for before, after in edits if before == entry), None)
        if edited is not None:
            merged.append(edited)
        elif entry not in removed:
            merged.append(entry)
    release_new = [entry for entry in release if entry not in base]
    for before, after in edits:
        if before in release:
            continue
        twin = most_like(before, [entry for entry in release_new if entry in merged])
        if twin is None:  # the release dropped it after the user changed it
            merged.append(after)
        else:  # the release edited it too
            merged[merged.index(twin)] = merge(before, after, twin)
            release_new.remove(twin)
    return merged + [entry for entry in new if entry not in merged]


def merge_object(base, mine, release):
    merged = {}
    for key, value in release.items():
        if key in mine:
            merged[key] = merge(base.get(key), mine[key], value)
        elif key not in base or base[key] != value:
            merged[key] = value
        # else the user removed a key the release did not change: it stays removed
    for key, value in mine.items():
        # the user's own key, or one the release dropped after the user changed it
        if key not in release and (key not in base or base[key] != value):
            merged[key] = value
    return merged


def merge(base, mine, release):
    """The user's changes since base, applied on top of release."""
    if isinstance(mine, dict) and isinstance(release, dict):
        return merge_object(base if isinstance(base, dict) else {}, mine, release)
    if isinstance(mine, list) and isinstance(release, list):
        return merge_list(base if isinstance(base, list) else [], mine, release)
    return release if mine == base else mine


def resolve_json(base, mine, release):
    try:
        release_text = release.decode("utf-8-sig")
        merged = merge(*(json.loads(text.decode("utf-8-sig")) for text in (base or b"{}", mine, release)))
    except ValueError as error:
        raise Unresolved(str(error)) from error
    escaped = "\\u" in release_text or release_text.isascii()
    return (json.dumps(merged, indent=2, ensure_ascii=escaped) + "\n").encode("utf-8")


# --- any other text ---


def resolve_text(base, mine, release):
    versions = {"mine": mine, "base": base or b"", "release": release}
    if any(b"\0" in text for text in versions.values()):
        raise Unresolved("binary file")
    with tempfile.TemporaryDirectory(prefix="cc-resolve.") as folder:
        paths = [Path(folder, name) for name in versions]
        for path, text in zip(paths, versions.values()):
            path.write_bytes(text)
        command = ["git", "merge-file", "-p", "--union", *map(str, paths)]
        done = subprocess.run(command, check=False, capture_output=True)
    if not 0 <= done.returncode <= 127:  # above 127 is an error, below it the number of conflicts
        raise Unresolved("git merge-file: " + done.stderr.decode("utf-8", "replace").strip())
    return done.stdout


def resolve(repo, path, mine_side):
    """Write the resolved file and print how; raise Unresolved when the user has to decide."""
    base, ours, theirs = (version(repo, stage, path) for stage in (1, 2, 3))
    mine, release = (theirs, ours) if mine_side == "theirs" else (ours, theirs)
    if mine is None or release is None:
        raise Unresolved("one side deleted it")
    if path.lower().endswith(".json"):
        resolved = resolve_json(base, mine, release)
        how = "your values kept, the release's keys and entries added; an entry you edited stays one entry with your value"
    else:
        resolved = resolve_text(base, mine, release)
        how = "both sides' lines kept"
    Path(repo, path).write_bytes(resolved)
    git(repo, "add", "--", path)
    if mine_side == "theirs":
        git(repo, "reset", "-q", "--", path)
    print(f"resolved {path} ({how})")


def read_arguments(argv):
    mine_side, folders = "theirs", []
    words = iter(argv)
    for word in words:
        if word == "--mine":
            mine_side = next(words, "")
        elif word in {"-h", "--help"}:
            print(__doc__)
            sys.exit(0)
        else:
            folders.append(word)
    if mine_side not in {"theirs", "ours"} or len(folders) > 1:
        sys.exit(__doc__)
    return folders[0] if folders else ".", mine_side


def main(argv):
    folder, mine_side = read_arguments(argv)
    repo = git(folder, "rev-parse", "--show-toplevel").stdout.decode().strip()
    paths = conflicted_files(repo)
    if not paths:
        print(f"resolve-kept-edits: no conflicted file in {repo}")
        return 0
    left = {}
    for path in paths:
        try:
            resolve(repo, path, mine_side)
        except Unresolved as reason:
            left[path] = reason
    if mine_side == "theirs" and not left:
        git(repo, "reset", "-q")  # a clean pop leaves every edit unstaged; so does this
    for path, reason in left.items():
        print(f"LEFT {path}: {reason}; ask the user about this file")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
