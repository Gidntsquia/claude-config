#!/usr/bin/env python3
"""The one rule for the folder a run-agent start uses, however it is started.

start folder = the nearest folder at or above the caller's that holds plans/ (from inside plans/, its parent), never
               ~/files or a folder above it;
               else the caller's git root, unless that is ~/files or above;
               else the caller's folder.

A folder named in the call is used as named, without this rule. The start folder also names the session, is where a
handoff writes its note and commits, and is stored in a scheduled job.

startdir.py <caller dir>    <start folder> TAB <note>: `started in <start> (you were in <caller>)`, empty when equal
startdir.py --banned <dir>  exit 0 when <dir> is ~/files or above it: never a start folder, trust key or commit target
"""

import os
import sys


def _home():
    return os.path.abspath(os.path.expanduser("~"))


def _files():
    return os.path.join(_home(), "files")


def banned(d):
    """Is this ~/files or a folder above it (~, /home, /), as given or with its links resolved?"""
    files = {_files(), os.path.realpath(_files())}
    for p in {os.path.abspath(d), os.path.realpath(d)}:
        for f in files:
            if p == f or f.startswith(p.rstrip("/") + "/"):
                return True
    return False


def git_root(d):
    """The root of <d>'s repo, "" outside one or without git."""
    import subprocess  # here, because jobs.py loads this file at every start and most starts never ask git

    command = ["git", "-C", d, "rev-parse", "--show-toplevel"]
    try:
        r = subprocess.run(command, check=False, capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def _ancestors(d):
    """<d>, its parent, ... up to /, no link resolved."""
    while True:
        yield d
        up = os.path.dirname(d)
        if up == d:
            return
        d = up


def here():
    """This process's folder as the shell spells it, links kept; os.getcwd() when $PWD is not where it is."""
    pwd = os.environ.get("PWD", "")
    try:
        if pwd and os.path.samefile(pwd, "."):
            return os.path.abspath(pwd)
    except OSError:
        pass
    return os.getcwd()


def start_dir(caller):
    """The start folder for a call made in <caller>."""
    caller = os.path.abspath(caller)
    for d in _ancestors(caller):
        if banned(d):
            break
        if os.path.isdir(os.path.join(d, "plans")):
            return d
    top = git_root(caller)
    if top and not banned(top):
        # git prints the root with links resolved: keep the caller's spelling of it when one of its folders is it
        real = os.path.realpath(top)
        return next((d for d in _ancestors(caller) if os.path.realpath(d) == real), top)
    return caller


def shown(p):
    """<p> relative to ~/files, else ~/..., else as it is."""
    files, home = _files(), _home()
    if p.startswith(files + "/"):
        return p[len(files) + 1 :]
    if p == home or p.startswith(home + "/"):
        return "~" + p[len(home) :]
    return p


def note(start, caller):
    """`started in <start> (you were in <caller>)` when they differ, else ""."""
    if os.path.abspath(start) == os.path.abspath(caller):
        return ""
    return f"started in {shown(start)} (you were in {shown(os.path.abspath(caller))})"


def main(argv):
    if len(argv) == 2 and argv[0] == "--banned":
        return 0 if banned(argv[1]) else 1
    if len(argv) != 1 or not argv[0]:
        print("usage: startdir.py <caller dir> | --banned <dir>", file=sys.stderr)
        return 2
    caller = os.path.abspath(argv[0])
    start = start_dir(caller)
    print(f"{start}\t{note(start, caller)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
