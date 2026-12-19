"""Files, times and one-line texts that every part of the loop uses."""

import base64
import datetime
import hashlib
import json
import os
import re
from zoneinfo import ZoneInfo

PICTURES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


class Stop(Exception):
    """One line for the caller and an exit code."""

    def __init__(self, line, code=1):
        super().__init__(line)
        self.line = line
        self.code = code


def now_et():
    return datetime.datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M %Z")


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def score_text(score):
    """A score as written: 6, -9.5."""
    return f"{score:g}" if isinstance(score, float) else str(score)


def count(number, noun):
    return f"{number} {noun}" if number == 1 else f"{number} {noun}s"


def read_text(path, limit=-1):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read(limit)


def read_json(path):
    """The file's data, or None when there is no such file."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(path + ".tmp", path)


def append_row(path, columns, cells):
    """Add a row to a tab-separated table, which starts with its column names."""
    is_new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8") as f:
        if is_new:
            f.write("\t".join(columns) + "\n")
        f.write("\t".join(cells) + "\n")


def remove_if_there(path):
    if os.path.exists(path):
        os.remove(path)


def short_hash(data):
    return hashlib.sha256(data).hexdigest()[:16]


def file_hash(path):
    with open(path, "rb") as f:
        return short_hash(f.read())


def picture_type(path):
    """The media type of a picture, or None for any other file."""
    return PICTURES.get(os.path.splitext(path)[1].lower())


def picture_data(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def unreadable(paths):
    """Why a judge cannot be sent one of these files, or None: pictures go as pictures, everything else as text."""
    for path in paths:
        if picture_type(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                f.read()
        except UnicodeDecodeError:
            return (
                f"{os.path.basename(path)} is neither a picture ({', '.join(sorted(PICTURES))}) nor text: "
                "a judge cannot read it"
            )
    return None


def pieces_of(path):
    """What is judged, piece by piece: [(piece name, [(file label, path)])]. A file is one piece; in a folder
    the files at the top are one piece and every subfolder is a piece of its own."""
    if os.path.isfile(path):
        return [("", [(os.path.basename(path), path)])]
    names = sorted(name for name in os.listdir(path) if not name.startswith("."))
    top = [(name, os.path.join(path, name)) for name in names if os.path.isfile(os.path.join(path, name))]
    pieces = [("", top)] if top else []
    for name in names:
        files = files_under(os.path.join(path, name))
        if files:
            pieces.append((name, files))
    return pieces


def files_under(folder):
    """[(path inside the folder, path)] for every file in the folder that is not hidden; none for a file."""
    files = []
    for base, folders, names in os.walk(folder):
        folders.sort()
        for name in sorted(names):
            if not name.startswith("."):
                path = os.path.join(base, name)
                files.append((os.path.relpath(path, folder), path))
    return files


def paths_in(pieces):
    return [path for _, files in pieces for _, path in files]


def next_number(folder, prefix):
    """The number after the highest <prefix>-<n> in the folder."""
    names = os.listdir(folder) if os.path.isdir(folder) else []
    matches = [re.match(rf"{prefix}-(\d+)$", name) for name in names]
    return max((int(match.group(1)) for match in matches if match), default=0) + 1
