"""Project folders: their names, their git roots, and the paths as people write them."""

import os
import subprocess

from settings import FILES, HOME


def mtime(path: str) -> float:
    """0 when the file is not there"""
    try:
        return os.stat(path).st_mtime
    except OSError:
        return 0.0


def is_repo(path: str) -> bool:
    """`.git` is a folder, or a file in a worktree"""
    return os.path.exists(os.path.join(path, ".git"))


def project_folders() -> list[str]:
    """the git repos directly under the projects root"""
    try:
        names = sorted(os.listdir(FILES))
    except OSError:
        return []
    return [folder for folder in (os.path.join(FILES, name) for name in names) if is_repo(folder)]


def repo_root(cwd: str) -> str:
    """the project a folder belongs to: the nearest folder at or above it that holds `.git` (a worker started in
    `plans/` belongs to the repo, not to a project called plans); the folder itself when none does"""
    start = os.path.realpath(cwd)
    stops = (os.path.realpath(HOME), os.path.realpath(FILES))
    folder = start
    while folder != os.path.dirname(folder):
        if is_repo(folder):
            return folder
        if folder in stops:
            break
        folder = os.path.dirname(folder)
    return start


def project_name(cwd: str) -> str:
    """how replies name a project: its repo root's folder name"""
    root = repo_root(cwd)
    return os.path.basename(root) or root


def make_project(path: str) -> bool:
    """create the folder and its git repo where they are missing; True when anything was made"""
    if is_repo(path):
        return False
    os.makedirs(path, exist_ok=True)
    git = subprocess.run(["git", "init", "-q", path], check=False, capture_output=True, text=True)
    if git.returncode:
        raise RuntimeError(f"git init failed in {path}: {git.stderr.strip()}")
    return True


def tilde(path: str) -> str:
    return "~" + path[len(HOME) :] if path == HOME or path.startswith(HOME + "/") else path


def same_dir(a: str, b: str) -> bool:
    return os.path.realpath(a) == os.path.realpath(b)
