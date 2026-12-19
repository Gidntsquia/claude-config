"""The anchors: results whose verdict is known, which the judges have to get right before they are trusted."""

import os
import re
import shutil
from typing import NamedTuple

from judged_loop.files import Stop, count, pieces_of


class Anchor(NamedTuple):
    name: str
    kind: str  # "wrong": every judge has to fail it; "ref": no major may be confirmed on it
    pieces: list
    person_item: int  # the number of the `Rejected:` or `Accepted:` line it was copied from, or None


def find_anchors(loop):
    if not os.path.isdir(loop.anchors_dir):
        return []
    anchors = []
    for file_name in sorted(os.listdir(loop.anchors_dir)):
        kind = re.match(r"(wrong|ref)-", file_name)
        if not kind:
            continue
        path = os.path.join(loop.anchors_dir, file_name)
        name = file_name if os.path.isdir(path) else os.path.splitext(file_name)[0]
        person = re.match(r"(?:wrong|ref)-person-(\d+)$", name)
        anchors.append(Anchor(name, kind.group(1), pieces_of(path), int(person.group(1)) if person else None))
    return anchors


def person_anchor_name(item):
    return f"{item.kind}-person-{item.number}"


def person_anchor(loop, item):
    """The path of a person's item among the anchors, or None."""
    if not os.path.isdir(loop.anchors_dir):
        return None
    wanted = person_anchor_name(item)
    for name in sorted(os.listdir(loop.anchors_dir)):
        if wanted in (name, os.path.splitext(name)[0]):
            return os.path.join(loop.anchors_dir, name)
    return None


def copy_person_items(loop):
    """Make an anchor of every item a person judged that is no reference, and take away those of earlier lines."""
    for item in loop.section.person:
        if not os.path.exists(item.full_path):
            raise Stop(f"check: missing: {item.path}", 2)
    os.makedirs(loop.anchors_dir, exist_ok=True)
    for name in os.listdir(loop.anchors_dir):
        if re.match(r"(wrong|ref)-person-\d+(\.[^.]*)?$", name):
            remove(os.path.join(loop.anchors_dir, name))
    for item in loop.section.person:
        if item.is_reference:
            continue
        copy = os.path.join(loop.anchors_dir, person_anchor_name(item))
        if os.path.isdir(item.full_path):
            shutil.copytree(item.full_path, copy)
        else:
            shutil.copyfile(item.full_path, copy + os.path.splitext(item.full_path)[1])


def remove(path):
    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)


def anchor_misses(anchors, results):
    """Why the judges cannot be trusted on these anchors: one text per anchor judged wrongly."""
    misses = []
    for anchor, result in zip(anchors, results):
        if result["error"]:
            misses.append(f"{anchor.name} could not be judged ({result['error']})")
        elif anchor.kind == "wrong":
            passed = [str(judge) for judge, mark in enumerate(result["marks"], 1) if mark == "PASS"]
            if passed:
                misses.append(f"{anchor.name} passed by judge {', '.join(passed)}")
        elif result["score"]:
            misses.append(f"{anchor.name} has {count(result['score'], 'confirmed major')}")
    return misses
