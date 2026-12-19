"""Reading and writing files, calling git, and the two errors that end a subcommand."""

import json
import os
import subprocess


class Refused(Exception):
    """a subcommand does not go on; its text is the line the caller reads"""


class GitFailed(Exception):
    """a git command that had to work did not"""


def read(path, default=""):
    """the file's text; `default` when there is no such file"""
    try:
        with open(path, encoding="utf-8", errors="replace") as file:
            return file.read()
    except (FileNotFoundError, NotADirectoryError):
        return default


def read_lines(path):
    """the file's lines that are not blank"""
    return [line for line in read(path).splitlines() if line.strip()]


def read_json(path, default):
    """the file's JSON; `default` when there is no such file or it is empty"""
    text = read(path)
    if not text.strip():
        return default
    try:
        return json.loads(text)
    except ValueError as error:
        raise Refused(f"refused: {path} is not JSON ({error})") from error


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = f"{path}.tmp{os.getpid()}"
    with open(part, "w", encoding="utf-8") as file:
        file.write(text)
    os.replace(part, path)


def write_json(path, data):
    write(path, json.dumps(data, indent=1) + "\n")


def append(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as file:
        file.write(text)


def git(cwd, *args, check=True):
    # a file in another encoding shows in a diff, and its bytes are no reason to fail
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", check=False)
    if check and done.returncode != 0:
        raise GitFailed(f"git {' '.join(args)}: {(done.stderr or done.stdout).strip()}")
    return done.stdout.strip()


def git_ok(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False).returncode == 0


def changed_files(cwd):
    """`git status` of what is not committed, a line per file"""
    return [line for line in git(cwd, "status", "--porcelain").splitlines() if line.strip()]
