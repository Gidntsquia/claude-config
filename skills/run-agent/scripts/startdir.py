#!/usr/bin/env python3
"""startdir.py: the one rule for the folder a run-agent start uses (every path: the MCP run tool now and with a
time, run-agent.sh, /run-agent and its confirm step, the handoff, a waiting job's relaunch, a new window). Stdlib.

  start folder = the nearest folder at or above the caller's folder that holds plans/ (from inside plans/, its
                 parent), never ~/files or a folder above it (~, /home, /);
                 else the caller's git root, unless that is ~/files or above;
                 else the caller's folder.
  A folder named in the call (--cwd, `in <dir>`, the run tool's dir) is used as named; this rule is not asked.
  The start folder also names the session (`<agent>: <basename>`), is the trust key's fallback (trust.py) and is
  where a handoff writes its note and commit. A scheduled job stores it at booking, so the runner replays it.

  startdir.py <caller dir>         prints "<start folder>\t<note>"; the note is `started in <start> (you were in
                                   <caller>)` when the two differ, else empty. Both are shown relative to ~/files
                                   (else ~/..., else absolute).
  startdir.py --banned <dir>       exit 0 when <dir> is ~/files or above it (never a start folder, session name,
                                   trust key or commit target), else 1.
~ is $HOME, so a test's temp home stands in for the real one.
"""
import os
import sys


def _home():
    return os.path.abspath(os.path.expanduser("~"))


def _files():
    return os.path.join(_home(), "files")


def banned(d):
    """~/files, or a folder above it (~, /home, /): checked on the path as given and with links resolved"""
    files = {_files(), os.path.realpath(_files())}
    for p in {os.path.abspath(d), os.path.realpath(d)}:
        for f in files:
            if p == f or f.startswith(p.rstrip("/") + "/"):
                return True
    return False


def git_root(d):
    import subprocess   # loaded only when git is asked: jobs.py loads this file at every start
    try:
        r = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def _ancestors(d):
    """d, its parent, ... up to / (the path as given: no links resolved)"""
    while True:
        yield d
        up = os.path.dirname(d)
        if up == d:
            return
        d = up


def here():
    """this process's folder as the shell spells it ($PWD, links kept) when $PWD is where it is, else getcwd()"""
    pwd = os.environ.get("PWD", "")
    try:
        if pwd and os.path.samefile(pwd, "."):
            return os.path.abspath(pwd)
    except OSError:
        pass
    return os.getcwd()


def start_dir(caller):
    """the start folder for a call made in <caller> (see the module text)"""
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
    """p relative to ~/files, else ~/..., else as is"""
    files, home = _files(), _home()
    if p.startswith(files + "/"):
        return p[len(files) + 1:]
    if p == home or p.startswith(home + "/"):
        return "~" + p[len(home):]
    return p


def note(start, caller):
    """`started in <start> (you were in <caller>)` when they differ, else "" """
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
    s = start_dir(caller)
    print(f"{s}\t{note(s, caller)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
