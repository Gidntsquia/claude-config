"""Project folders: their names, their git roots, and the paths as people write them."""

import os
import subprocess

from settings import FILES, HOME


def mtime(p: str) -> float:
    try:
        return os.stat(p).st_mtime
    except OSError:
        return 0.0


def project_folders() -> list[str]:
    out = []
    try:
        names = sorted(os.listdir(FILES))
    except OSError:
        return out
    for n in names:
        d = os.path.join(FILES, n)
        if os.path.isdir(os.path.join(d, ".git")):
            out.append(d)
    return out


def repo_root(cwd: str) -> str:
    """the project a folder belongs to: the nearest folder at or above it that holds `.git` (a worker started in
    `plans/` belongs to the repo, not to a project called plans); the folder itself when none does"""
    try:
        p = os.path.realpath(cwd)
    except OSError:
        return cwd
    q = p
    while q and q != os.path.dirname(q):
        if os.path.exists(os.path.join(q, ".git")):
            return q
        if q in (os.path.realpath(HOME), os.path.realpath(FILES)):
            break
        q = os.path.dirname(q)
    return p


def project_name(cwd: str) -> str:
    """how replies name a project: its repo root's folder name"""
    return os.path.basename(repo_root(cwd or "").rstrip("/")) or "a"


def make_project(path: str) -> bool:
    """create the folder and its git repo where they are missing; True when anything was made"""
    if os.path.isdir(os.path.join(path, ".git")):
        return False
    os.makedirs(path, exist_ok=True)
    subprocess.run(["git", "init", "-q", path], capture_output=True)
    return True


def tilde(p: str) -> str:
    return "~" + p[len(HOME) :] if p == HOME or p.startswith(HOME + "/") else p


def same_dir(a: str, b: str) -> bool:
    try:
        return os.path.realpath(a) == os.path.realpath(b)
    except OSError:
        return a == b
