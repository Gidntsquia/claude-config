"""The folder the user means by an idea phrase: `a new badminton simulator (same style as archery and curling)`."""

import os
import re
from typing import NamedTuple

from folders import is_repo, project_folders
from settings import FILES

FILLER = set("a an the new for of project repo folder app in to on my called named".split())
WORD = re.compile(r"[A-Za-z0-9]+")


class ProjectMatch(NamedTuple):
    path: str = ""  # '' when nothing was given, or `note` asks which project is meant
    siblings: tuple[str, ...] = ()  # the repos the phrase names as examples
    candidates: tuple[str, ...] = ()
    note: str = ""  # what to ask the user


def resolve_project(project: str) -> ProjectMatch:
    """an absolute path as it is; a phrase as the repo it spells, else the folder a new project gets"""
    project = (project or "").strip()
    if not project:
        return ProjectMatch()
    if project.startswith(("/", "~")):
        return ProjectMatch(os.path.abspath(os.path.expanduser(project)))
    words, siblings = _words_and_siblings(project)
    spelled = [r for r in project_folders() if _spells(project, words, os.path.basename(r).lower())]
    if len(spelled) == 1:
        return ProjectMatch(spelled[0], siblings)
    if spelled:
        return ProjectMatch("", siblings, tuple(spelled), "two repos spell this idea; ask which one")
    if not words:
        return ProjectMatch("", siblings, note=f"{project!r} names no project; ask what it is called")
    separator = _separator(siblings, words)
    path = os.path.join(FILES, separator.join(words))
    if not os.path.isdir(path) or is_repo(path) or not os.listdir(path):
        return ProjectMatch(path, siblings)
    other = "-" if separator == "_" else "_"
    candidates = (path, f"{path}{separator}2", os.path.join(FILES, other.join(words)))
    note = f"{path} exists with unrelated content (not a git repo); ask which folder to use"
    return ProjectMatch("", siblings, candidates, note)


def _words_and_siblings(phrase: str) -> tuple[list[str], tuple[str, ...]]:
    """(the words that name the idea, the repos named in parentheses)"""
    folders = project_folders()
    in_parentheses = " ".join(re.findall(r"\(([^)]*)\)", phrase)).lower()
    siblings: list[str] = []
    for word in WORD.findall(in_parentheses):
        hits = [r for r in folders if word in (_first_word(r), os.path.basename(r).lower())]
        if len(hits) == 1 and hits[0] not in siblings:
            siblings.append(hits[0])
    spoken = re.sub(r"\([^)]*\)", " ", phrase).lower().split()
    words = [w for part in spoken for w in WORD.findall(part) if w != part or w not in FILLER]
    own = [w for w in words if not any(os.path.basename(r).lower().startswith(w) for r in siblings)]
    return own or words, tuple(siblings)


def _spells(phrase: str, words: list[str], repo: str) -> bool:
    """the phrase's words are the repo's name, or they are but for a filler word of it that the phrase has too"""
    of_repo = WORD.findall(repo)
    if "".join(of_repo) == "".join(words):
        return True
    without_filler = [w for w in of_repo if w not in FILLER]
    return bool(words) and without_filler == words and set(of_repo) <= set(WORD.findall(phrase.lower()))


def _first_word(repo: str) -> str:
    return re.split(r"[-_]", os.path.basename(repo).lower())[0]


def _separator(siblings: tuple[str, ...], words: list[str]) -> str:
    """an underscore when the siblings, or else the repos that end in the idea's last word, are written with one"""
    names = [os.path.basename(r) for r in siblings]
    if not names:
        names = [n for n in map(os.path.basename, project_folders()) if n.lower().endswith(words[-1])]
    underscored = any("_" in n for n in names) and not any("-" in n and "_" not in n for n in names)
    return "_" if underscored else "-"
