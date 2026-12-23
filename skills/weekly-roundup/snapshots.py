#!/usr/bin/env python3
"""A picture of every project as it looked in one week, taken from its last commit of that week.

  snapshots.py --data <gather output.json> --pool <pool.json> [--page <this week's published page.html>]
  snapshots.py --backfill --files-dir <folder> [<folder> ...]     README pictures for the weeks of the archive

The originals and their list (pictures.json: repo, commit, commit date, capture date, source) are in
~/.claude/weekly-roundup/<weekStart>/. A week that has ended keeps the pictures it has; the running week is captured
anew. --page brings the pictures other machines captured. The pool gets every picture, small enough for a page;
embed_pool.py puts it into the page's <figure data-snapshot="<project>">.

Where a picture comes from, first that works, in a temporary worktree of that commit: the project's recipe
(capture_recipes.json), the README's picture, the README drawn as a page. A recipe has `setup` (commands), `env`, and
one of `serve` (a command with {port}; `path` is the page), `html` (a file the setup makes), `terminal` (a command
that draws in a terminal) or `picture` (files of the repo, for what cannot run here); `wait_ms` is how long it draws.
"""

import argparse
import base64
import contextlib
import hashlib
import html
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_archive import read_json, weeks_file  # noqa: E402
from pool import FIGURE_RE, picture_caption  # noqa: E402

NOT_HERE = "no snapshot: repo not on this machine"
SETUP_LIMIT_S = 900
START_LIMIT_S = 120
PAGE_WIDTH = 1680
BLANK_BYTES = 9000  # a 1680x640 PNG of one colour is about 5 KB, of a page with two lines of text over 15
TERMINAL_SIZE = ("134", "22")  # what fills a 21:8 picture
README_PICTURE_RE = re.compile(r"""!\[[^\]]*\]\(\s*<?([^)\s>]+)|<img\b[^>]*?\bsrc\s*=\s*["']([^"']+)""", re.I)
# code, which stays as it is, or an HTML tag that a README has for its layout
CODE_OR_TAG_RE = re.compile(
    r"(```.*?```|`[^`\n]*`)|</?(?:p|div|img|a|br|h[1-6]|picture|source|details|summary|center|sub|sup|kbd|b|i|em|strong)"
    r"\b[^>]*>",
    re.I | re.S,
)
NOT_A_PICTURE_RE = re.compile(r"icon|logo|badge", re.I)
MEDIA = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}


class NoPicture(Exception):
    """why this source gave none"""


def run(command, limit=120, **options):
    """The command's output; NoPicture with its last line when it fails."""
    try:
        done = subprocess.run(
            command, check=False, capture_output=True, text=True, errors="replace", timeout=limit, **options
        )
    except subprocess.TimeoutExpired:
        raise NoPicture(f"{command[-1]}: over {limit} s") from None
    except OSError as error:
        raise NoPicture(f"{command[0]}: {error.strerror}") from None
    if done.returncode != 0:
        said = (done.stderr.strip() or done.stdout.strip() or f"exit {done.returncode}").splitlines()[-1]
        raise NoPicture(f"{command[-1]}: {said}")
    return done.stdout.strip()


# ---- drawing


def shoot(out: Path, kind, source, wait_ms=500, env=None):
    """One 21:8 picture through phone-shot.sh."""
    tool = os.environ.get("ROUNDUP_PHONE_SHOT") or str(HERE.parents[1] / "local-tools" / "common" / "phone-shot.sh")
    base = str(out.with_suffix(""))
    settle = {**(env or os.environ), "PHONE_SETTLE_MS": str(wait_ms)}
    run(["bash", tool, "--desktop", base, kind, str(source)], env=settle)
    if not out.exists():
        raise NoPicture(f"{kind} {source}: phone-shot.sh wrote no file")
    if out.stat().st_size < BLANK_BYTES:
        raise NoPicture(f"{kind} {source}: the picture is blank")
    return out


def is_animated(picture: Path):
    if picture.suffix.lower() == ".gif":
        return True
    head = picture.read_bytes()[:65536]
    return b"ANMF" in head or b"acTL" in head.split(b"IDAT")[0]


def as_still(picture: Path, out: Path):
    """The picture itself, or one still of an animated one: whole, in front of itself blurred."""
    if not is_animated(picture):
        target = out.with_suffix(picture.suffix.lower())
        shutil.copyfile(picture, target)
        return target
    page = out.with_suffix(".html")
    url = html.escape(picture.resolve().as_uri())
    page.write_text(
        "<!doctype html><style>body{margin:0;overflow:hidden;background:#111}img{position:fixed;inset:0;width:100%;"
        "height:100%;object-fit:contain}img:first-child{object-fit:cover;filter:blur(40px) brightness(.6)}</style>"
        f'<img src="{url}"><img src="{url}">',
        encoding="utf-8",
    )
    return shoot(out, "html", page, wait_ms=2500)


@contextlib.contextmanager
def running(command, tree, env):
    """A program for as long as the block runs, then ended with everything it started."""
    quiet = subprocess.DEVNULL
    program = subprocess.Popen(
        ["bash", "-c", command], cwd=tree, env=env, stdin=quiet, stdout=quiet, stderr=quiet, start_new_session=True
    )
    try:
        yield program
    finally:
        with contextlib.suppress(ProcessLookupError):
            if hasattr(os, "killpg"):
                os.killpg(program.pid, signal.SIGTERM)
            else:
                program.terminate()
        try:
            program.wait(10)
        except subprocess.TimeoutExpired:
            program.kill()


def wait_for_page(url, program):
    until = time.monotonic() + START_LIMIT_S
    while time.monotonic() < until:
        if program.poll() is not None:
            raise NoPicture(f"the app ended with exit code {program.returncode}")
        try:
            urllib.request.urlopen(url, timeout=5).close()
            return
        except urllib.error.HTTPError as error:
            raise NoPicture(f"{url}: {error}") from None
        except OSError:
            time.sleep(0.3)
    raise NoPicture(f"the app gave no page in {START_LIMIT_S} s")


def from_app(recipe, tree, out, env):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    url = f"http://localhost:{port}{recipe.get('path', '/')}"
    with running(recipe["serve"].replace("{port}", str(port)), tree, env) as program:
        wait_for_page(url, program)
        return shoot(out, "url", url, recipe.get("wait_ms", 2000))


def from_terminal(recipe, tree, out, env):
    """The command in a tmux server of its own, so no session of the user is touched."""
    env = {**env, "TMUX_TMPDIR": env["SNAP_HOME"], "COLORTERM": "truecolor"}
    env.pop("TMUX", None)
    width, height = TERMINAL_SIZE
    tmux = ["tmux", "-f", os.devnull]
    try:
        run(
            [*tmux, "new-session", "-d", "-s", "shot", "-x", width, "-y", height, recipe["terminal"]], cwd=tree, env=env
        )
        time.sleep(recipe.get("wait_ms", 2000) / 1000)
        return shoot(out, "tmux", "shot", env=env)
    finally:
        subprocess.run([*tmux, "kill-server"], check=False, capture_output=True, env=env)


# ---- the sources, in order


def file_in(tree: Path, name):
    """The file of the repo with this name, or None: a link that leaves the repo is not followed."""
    path = (tree / name).resolve()
    return path if path.is_file() and path.is_relative_to(tree.resolve()) else None


def from_recipe(recipe, tree, out, scratch):
    home = scratch / "home"
    home.mkdir(exist_ok=True)
    env = {**os.environ, **recipe.get("env", {}), "SNAP_HOME": str(home)}
    for command in recipe.get("setup", []):
        run(["nice", "bash", "-c", command], SETUP_LIMIT_S, cwd=tree, env=env, stdin=subprocess.DEVNULL)
    if "serve" in recipe:
        return from_app(recipe, tree, out, env), "running app"
    if "terminal" in recipe:
        return from_terminal(recipe, tree, out, env), "terminal"
    if "html" in recipe:
        made = file_in(tree, recipe["html"])
        if not made:
            raise NoPicture(f"the setup made no {recipe['html']}")
        return shoot(out, "html", made, recipe.get("wait_ms", 1000)), "running app"
    for name in recipe["picture"]:
        if picture := file_in(tree, name):
            return as_still(picture, out), "repo picture"
    raise NoPicture(f"none of {', '.join(recipe['picture'])} at this commit")


def readme_of(tree: Path):
    found = sorted(
        f for f in tree.iterdir() if f.is_file() and f.name.lower() in ("readme.md", "readme.markdown", "readme")
    )
    if not found:
        raise NoPicture("no README")
    return found[0]


def from_readme_picture(tree, out):
    text = readme_of(tree).read_text(encoding="utf-8", errors="replace")
    for link in README_PICTURE_RE.finditer(text):
        address = urllib.parse.urlsplit(link[1] or link[2])
        name = urllib.parse.unquote(address.path).lstrip("/")
        if address.scheme or address.netloc or Path(name).suffix.lower() not in MEDIA:
            continue
        if not NOT_A_PICTURE_RE.search(Path(name).stem) and (picture := file_in(tree, name)):
            return as_still(picture, out), "README picture"
    raise NoPicture("no picture of the repo in the README")


def from_readme_page(tree, out):
    readme = readme_of(tree)
    text = readme.read_text(encoding="utf-8", errors="replace")
    drawn = readme.with_name("roundup-readme.md")  # beside the README, whose pictures have relative links
    drawn.write_text(CODE_OR_TAG_RE.sub(lambda found: found[1] or "", text), encoding="utf-8")
    return shoot(out, "md", drawn), "README page"


# ---- one project


def last_commit(repo: Path, start: datetime):
    """(hash, short hash, date) of the last commit before the end of the week that starts then, or None."""
    end = (start + timedelta(days=7)).isoformat()
    log = ["git", "-C", str(repo), "log", "-1", f"--until={end}", "--format=%H %h %cs"]
    with contextlib.suppress(NoPicture):
        return tuple(run(log).split()) or None
    return None


@contextlib.contextmanager
def checkout(repo: Path, commit, scratch: Path):
    tree = scratch / "tree"
    git = ["git", "-C", str(repo), "-c", f"core.hooksPath={os.devnull}", "worktree"]
    run([*git, "add", "--detach", str(tree), commit], SETUP_LIMIT_S)
    try:
        yield tree
    finally:
        subprocess.run([*git, "remove", "--force", str(tree)], check=False, capture_output=True)


def capture(name, repo: Path, commit, folder: Path, recipe=None, only_pictures=False):
    """The project's picture at this commit, in `folder`, and what the list says about it. `only_pictures`: nothing is
    run or drawn from text, the README's picture or none."""
    whole, short, day = commit
    with tempfile.TemporaryDirectory(prefix="roundup-") as made:
        scratch = Path(made).resolve()
        out = scratch / "picture.png"
        with checkout(repo, whole, scratch) as tree:
            tries = [lambda: from_readme_picture(tree, out)]
            if recipe:
                tries.insert(0, lambda: from_recipe(recipe, tree, out, scratch))
            if not only_pictures:
                tries.append(lambda: from_readme_page(tree, out))
            why = []
            for source in tries:
                try:
                    picture, kind = source()
                    break
                except NoPicture as reason:
                    why.append(str(reason))
                    print(f"{name}: {reason}", file=sys.stderr)
            else:
                raise NoPicture("; ".join(why))
        entry = {"repo": name, "commit": short, "commit_date": day, "captured": now(), "source": kind}
        return keep(folder, entry, picture.suffix, picture.read_bytes())


def now():
    return datetime.now().isoformat(timespec="seconds")


def file_name(name, suffix):
    return re.sub(r"[^A-Za-z0-9._-]", "-", name).lstrip(".") + suffix


def keep(folder: Path, entry, suffix, content):
    folder.mkdir(parents=True, exist_ok=True)
    entry = {**entry, "file": file_name(entry["repo"], suffix), "sha256": hashlib.sha256(content).hexdigest()}
    (folder / entry["file"]).write_bytes(content)
    return entry


# ---- one week


def stored_pictures(folder: Path):
    listed = folder / "pictures.json"
    entries = read_json(listed) if listed.exists() else []
    return {e["repo"]: e for e in entries if (folder / e["file"]).exists()}


def write_list(folder: Path, entries):
    if entries:
        text = json.dumps([entries[name] for name in sorted(entries)], indent=1, ensure_ascii=False)
        (folder / "pictures.json").write_text(text + "\n", encoding="utf-8")


def from_other_machines(page, pool, folder, stored):
    """Adds what the published page has and this machine has not, or has from an older commit."""
    figures = {html.unescape(f["name"]): f["body"] for f in FIGURE_RE.finditer(page)}
    for name, entry in pool.get("pictures", {}).items():
        data = re.search(r'src="data:(image/[a-z]+);base64,([^"]+)"', figures.get(name, ""))
        suffix = next((s for s, kind in MEDIA.items() if data and kind == data[1]), None)
        if suffix and entry["commit_date"] > stored.get(name, {}).get("commit_date", ""):
            told = {key: str(entry[key]) for key in ("commit", "commit_date", "captured", "source")}
            stored[name] = keep(folder, {"repo": name, **told}, suffix, base64.b64decode(data[2]))


def for_page(picture: Path):
    """The picture as a data URI: a JPEG no wider than the page where a converter is here, else the file itself."""
    with tempfile.TemporaryDirectory() as made:
        small = Path(made) / "small.jpg"
        for command in (
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                picture,
                "-frames:v",
                "1",
                "-vf",
                f"scale='min({PAGE_WIDTH},iw)':-2",
                "-q:v",
                "4",
                small,
            ],
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", picture, "--out", small],
        ):
            with contextlib.suppress(NoPicture):
                run([str(word) for word in command])
                if small.exists() and small.stat().st_size < picture.stat().st_size:
                    return data_uri(small)
    return data_uri(picture)


def data_uri(picture: Path):
    return f"data:{MEDIA[picture.suffix.lower()]};base64,{base64.b64encode(picture.read_bytes()).decode()}"


def recipe_for(recipes, project):
    names = (project["name"], Path(project.get("path") or "").name, project.get("remote_url", "").rsplit("/", 1)[-1])
    return next((recipes[name] for name in names if name in recipes), None)


def week_pictures(data, folder, stored, recipes, ended):
    """Fills `stored` for the week's projects. Returns {project: why it has no picture}."""
    missing = {}
    for project in data["projects"]:
        name = project["name"]
        have = stored.get(name)
        if ended and have:
            continue
        repo = Path(project["path"]) if project.get("path") else None
        commit = (
            last_commit(repo, datetime.fromisoformat(data["token_window_start"])) if repo and repo.is_dir() else None
        )
        if repo is None or not repo.is_dir():
            missing[name] = NOT_HERE
        elif not commit:
            missing[name] = "no snapshot: no commit yet"
        elif not have or commit[2] >= have["commit_date"]:  # else another machine has a later commit
            try:
                stored[name] = capture(name, repo, commit, folder, recipe_for(recipes, project))
            except NoPicture as why:
                missing[name] = f"no snapshot: {why}"
    return {name: why for name, why in missing.items() if name not in stored}


def snapshot_week(args, recipes):
    data, pool = read_json(args.data), read_json(args.pool)
    start = datetime.fromisoformat(data["token_window_start"])
    end = data.get("token_window_end")
    ended = datetime.now() >= (datetime.fromisoformat(end) if end else start + timedelta(days=7))
    folder = args.weeks_dir / start.date().isoformat()
    stored = stored_pictures(folder)
    if args.page:
        # a week that has ended keeps this machine's own pictures
        fixed = dict(stored) if ended else {}
        others = {**pool, "pictures": {n: e for n, e in pool.get("pictures", {}).items() if n not in fixed}}
        from_other_machines(Path(args.page).read_text(encoding="utf-8"), others, folder, stored)
    missing = week_pictures(data, folder, stored, recipes, ended)
    write_list(folder, stored)
    pool["pictures"] = {}
    for project in data["projects"]:
        name = project["name"]
        if name in stored:
            entry = {key: value for key, value in stored[name].items() if key not in ("file", "sha256")}
            pool["pictures"][name] = {**entry, "data": for_page(folder / stored[name]["file"])}
            print(f"{name}: {folder / stored[name]['file']} ({stored[name]['source']}, {picture_caption(entry)})")
        else:
            pool["pictures"][name] = {"repo": name, "missing": missing[name]}
            print(f"{name}: {missing[name]}")
    Path(args.pool).write_text(json.dumps(pool, separators=(",", ":")), encoding="utf-8")


def name_key(name):
    """One key for a folder and for what an archived week calls it: "Pokémon Go GBL Team Generator" is
    pogo-gbl-team-generator."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", plain).replace("pokemongo", "pogo")


def backfill(args):
    """The README's picture at the last commit of each archived week, for the repos in --files-dir."""
    clones = {}
    for git in (git for folder in args.files_dir for git in sorted(folder.glob("*/.git"))):
        clones.setdefault(name_key(git.parent.name), []).append(git.parent)
    for week in read_json(weeks_file()):
        start = datetime.fromisoformat(week["weekStart"] + "T22:00:00")
        folder = args.weeks_dir / week["weekStart"]
        stored = stored_pictures(folder)
        for key in dict.fromkeys(name_key(s["name"].split(" · ")[0]) for s in week["slices"]):
            found = [(commit, repo) for repo in clones.get(key, []) if (commit := last_commit(repo, start))]
            if not found:
                continue
            commit, repo = max(found, key=lambda one: one[0][2])  # an old clone may lack the week's commits
            name = repo.name
            if name not in stored:
                with contextlib.suppress(NoPicture):
                    stored[name] = capture(name, repo, commit, folder, only_pictures=True)
                    print(f"{week['weekStart']} {name}: {picture_caption(stored[name])}")
        write_list(folder, stored)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="gather_data.py's output")
    ap.add_argument("--pool", help="gather_data.py's --pool-out; the pictures are added to it")
    ap.add_argument("--page", help="this week's published page, for the pictures other machines captured")
    ap.add_argument("--backfill", action="store_true")
    ap.add_argument("--files-dir", type=lambda p: Path(p).expanduser(), nargs="+", default=[])
    ap.add_argument("--weeks-dir", type=Path, default=Path.home() / ".claude" / "weekly-roundup")
    ap.add_argument("--recipes", default=str(HERE / "capture_recipes.json"))
    args = ap.parse_args()
    if args.backfill:
        backfill(args)
    elif args.data and args.pool:
        snapshot_week(args, read_json(args.recipes))
    else:
        ap.error("--data and --pool, or --backfill")


if __name__ == "__main__":
    main()
