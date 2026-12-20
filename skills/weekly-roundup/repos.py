"""This machine's part of the week: its repos, their commits, and the Claude sessions that belong to each."""

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from transcripts import scan_project_dir

# Project name -> folders whose sessions count toward it: where the repo lived in earlier weeks, and test and scratch
# folders. A path is relative to --files-dir, or starts with "~/" or "$TMPDIR/"; one with a "/" folds just that
# subfolder (and its own subfolders).
MOVED_FROM = json.loads(Path(__file__).with_name("people_and_folders.json").read_text(encoding="utf-8"))["moved_from"]
TMP_DIR = Path(os.path.realpath(tempfile.gettempdir()))
# Claude Code session scratchpads: <realpath /tmp>/claude-<uid>/<project slug>-<session>/scratchpad.
# Sessions started inside one count for the project whose slug it carries. Windows has no uid and no such folder.
SCRATCH_ROOT = Path(os.path.realpath("/tmp")) / f"claude-{os.getuid()}" if hasattr(os, "getuid") else None
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def git(repo: Path, *args):
    r = subprocess.run(
        ["git", "-C", str(repo), *args], check=False, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if r.returncode != 0:
        print(f"warning: git {args[0]} failed in {repo}: {r.stderr.strip()}", file=sys.stderr)
    return r.stdout.strip()


def slug_for(path: Path) -> str:
    # Claude Code maps every non-alphanumeric character (/, \, :, _, ., space) to "-":
    # /srv/x/repo -> -srv-x-repo, C:\Users\x\repo -> C--Users-x-repo
    return re.sub(r"[^A-Za-z0-9-]", "-", str(path).rstrip("/\\"))


def _is_under(dir_name: str, slug: str) -> bool:
    """Whether a Claude project folder is the one of `slug` or of a folder inside it."""
    return dir_name == slug or dir_name.startswith(slug + "-")


def find_repos(files_dir: Path, include_ai_sandbox: bool, project_dirs):
    """The project folders under files_dir: git repos, and folders without git that have a Claude transcript, so a
    project that is not in git yet does not end in Misc."""
    if not files_dir.is_dir():
        return
    for child in sorted(files_dir.iterdir()):
        if not child.is_dir() or (child.name == "ai-sandbox" and not include_ai_sandbox):
            continue
        slug = slug_for(child)
        if (child / ".git").exists() or any(_is_under(d.name, slug) and any(d.rglob("*.jsonl")) for d in project_dirs):
            yield child


def normalize_remote(url: str) -> str:
    if not url:
        return ""
    url = url.strip()
    if url.startswith("git@"):
        # git@github.com:user/repo.git -> https://github.com/user/repo
        m = re.match(r"git@([^:]+):(.+?)(\.git)?$", url)
        if m:
            url = f"https://{m.group(1)}/{m.group(2)}"
    elif url.endswith(".git"):
        url = url[:-4]
    return url


def remote_url(repo: Path) -> str:
    if "origin" not in git(repo, "remote").splitlines():
        return ""
    return normalize_remote(git(repo, "remote", "get-url", "origin"))


def find_screenshot(repo: Path):
    """The newest picture in the repo's usual places, or None."""
    folders = [repo / sub for sub in ("docs", "screenshots", "screenshot", "assets", ".")]
    pictures = [
        f
        for folder in folders
        if folder.exists()
        for f in folder.glob("*")
        if f.suffix.lower() in IMAGE_EXTS and f.is_file()
    ]
    return str(max(pictures, key=lambda f: f.stat().st_mtime)) if pictures else None


def repo_commits(repo: Path, start: str, end: str):
    """[{hash, subject}] for commits in the window; hashes let pooled devices dedupe shared repos."""
    if not git(repo, "rev-list", "-n1", "--all"):
        return []  # a new repo: `git log` fails when there is no commit at all
    log = git(repo, "log", f"--since={start} 00:00:00", f"--until={end} 23:59:59", "--format=%H %s")
    return [{"hash": line[:40], "subject": line[41:]} for line in log.splitlines() if line.strip()]


def _moved_path(files_dir: Path, old: str) -> Path:
    if old.startswith("$TMPDIR/"):
        return TMP_DIR / old[len("$TMPDIR/") :]
    return files_dir / Path(old).expanduser()


def _slugs_of(repo: Path, files_dir: Path):
    """The Claude project folders (and what is under them) whose sessions belong to this repo."""
    slugs = [slug_for(repo)] + [slug_for(_moved_path(files_dir, old)) for old in MOVED_FROM.get(repo.name, [])]
    if SCRATCH_ROOT is None:
        return slugs
    scratch = slug_for(SCRATCH_ROOT)
    return slugs + [slug_for(SCRATCH_ROOT / slug) for slug in slugs if not slug.startswith(scratch)]


def collect(args, person):
    """This machine's contribution to the week: per-project sessions with raw token counts,
    commits, remotes, plus Misc sessions, all attributed to `person`. Pricing is applied later,
    so contributions from several devices merge losslessly."""
    files_dir = Path(args.files_dir).expanduser()
    project_dirs = [d for d in Path(args.claude_projects).expanduser().iterdir() if d.is_dir()]
    window_start = datetime.fromisoformat(args.token_window_start)
    window_end = datetime.fromisoformat(args.token_window_end) if args.token_window_end else None
    moved = {old for olds in MOVED_FROM.values() for old in olds}
    owner_of_slug = {slug_for(_moved_path(files_dir, old)): new for new, olds in MOVED_FROM.items() for old in olds}

    def belongs(dir_name, repo, slugs):
        if not any(_is_under(dir_name, slug) for slug in slugs):
            return False
        return all(owner == repo.name for slug, owner in owner_of_slug.items() if _is_under(dir_name, slug))

    projects = []
    matched = set()
    for repo in find_repos(files_dir, args.include_ai_sandbox, project_dirs):
        if repo.name in moved:
            continue
        is_git = (repo / ".git").exists()
        commits = repo_commits(repo, args.window_start, args.window_end) if is_git else []
        if is_git and not commits and repo.name not in args.include_project:
            continue
        slugs = _slugs_of(repo, files_dir)
        sessions = {}
        for d in project_dirs:
            if belongs(d.name, repo, slugs):
                matched.add(d.name)
                scan_project_dir(d, window_start, window_end, sessions)
        sessions = {sid: s for sid, s in sessions.items() if s["usage"]}
        if not is_git and not sessions:
            continue  # nothing left once MOVED_FROM folded its subfolders elsewhere
        projects.append(
            {
                "name": repo.name,
                "path": str(repo),
                "remote_url": remote_url(repo) if is_git else "",
                "screenshot": find_screenshot(repo),
                "commits": commits,
                "sessions": sessions,
            }
        )

    misc = {}
    for d in project_dirs:
        if d.name not in matched:
            scan_project_dir(d, window_start, window_end, misc)
    return {
        "device": args.device,
        "person": person,
        "collected_at": datetime.now().isoformat(timespec="minutes"),
        "projects": projects,
        "misc_sessions": {
            sid: {"start": s["start"], "usage": s["usage"], "days": s["days"]} for sid, s in misc.items() if s["usage"]
        },
    }
