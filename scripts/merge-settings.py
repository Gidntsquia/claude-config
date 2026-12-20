#!/usr/bin/env python3
"""Merge this repo's settings.json into a user's settings.json without changing anything they set.

Usage: merge-settings.py <repo settings.json> <user settings.json> <out> [--drop-key KEY ...]

Every key in the user's file keeps the user's value. Keys only the repo has are added. Objects are merged
key by key, lists of strings (permissions.allow/deny/ask, ...) are unioned with the user's entries first.
--drop-key leaves a top-level repo key out (statusLine when the user keeps their own status line).
A missing or empty user file counts as {}. Standard library only.
"""

import json
import sys
from pathlib import Path


def merge(user, repo):
    if isinstance(user, dict) and isinstance(repo, dict):
        merged = dict(user)
        for key, value in repo.items():
            merged[key] = merge(user[key], value) if key in user else value
        return merged
    if isinstance(user, list) and isinstance(repo, list):
        return user + [entry for entry in repo if entry not in user]
    return user


def load(path):
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return {}
    return json.loads(text) if text.strip() else {}


def load_user(path):
    advice = "fix it or rerun with --settings keep"
    try:
        user = load(path)
    except json.JSONDecodeError as error:
        sys.exit(f"{path} is not valid JSON ({error}); {advice}")
    if not isinstance(user, dict):
        sys.exit(f"{path} is not a JSON object; {advice}")
    return user


def main(argv):
    paths, dropped = [], set()
    words = iter(argv)
    for word in words:
        if word == "--drop-key":
            dropped.add(next(words, None))
        else:
            paths.append(word)
    if len(paths) != 3:
        sys.exit(__doc__)
    repo_path, user_path, out_path = paths
    repo = {key: value for key, value in load(repo_path).items() if key not in dropped}
    user = load_user(user_path)
    text = json.dumps(merge(user, repo), indent=2, ensure_ascii=False) + "\n"
    Path(out_path).write_text(text, encoding="utf-8")
    added = [key for key in repo if key not in user]
    names = f" ({', '.join(added)})" if added else ""
    print(f"settings merge: kept {len(user)} of your keys, added {len(added)}{names}")


if __name__ == "__main__":
    main(sys.argv[1:])
