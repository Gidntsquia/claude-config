"""criteria.json: what a run has to reach (each criterion with its phase and its check) and what its gallery shows."""

import hashlib
import json
import os
import re

from .files import Refused, read, write_json
from .settings import SHORT_MAX
from .wording import flat

INPUT_WORDS = 40
ID = re.compile(r"[a-z0-9][a-z0-9_-]*")
SCREEN = re.compile(r"(url|html|md|text) \S")


class Invalid(Exception):
    """criteria.json does not hold what a run needs"""


def load_criteria(run, strict=False):
    """(criteria, gallery items). strict: what a run needs before it starts (a phase and a `short` on each, a
    gallery); an earlier run given to `init --from` may lack them"""
    data = _parsed(run)
    items = data.get("criteria") if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        raise Invalid("criteria.json holds no criteria list")
    seen = set()
    for item in items:
        _check_criterion(item, seen, strict)
        seen.add(item["id"])
    if sorted({phase_no(item) for item in items}) != list(range(1, n_phases(items) + 1)):
        raise Invalid(f"the phases are numbered 1 to {n_phases(items)} with no gap")
    gallery = data.get("gallery") if isinstance(data, dict) else None
    if strict and not gallery:
        raise Invalid("criteria.json has no gallery (1 to 4 items: title, input, screen)")
    if gallery is not None:
        _check_gallery(gallery)
    return items, gallery or []


def _parsed(run):
    try:
        return json.loads(read(os.path.join(run, "criteria.json")))
    except ValueError as error:
        raise Invalid(f"criteria.json is not JSON ({error})") from error


def _check_criterion(item, seen, strict):
    if not isinstance(item, dict):
        raise Invalid("a criterion is not an object")
    cid = item.get("id", "")
    if not isinstance(cid, str) or not ID.fullmatch(cid) or cid in seen:
        raise Invalid(f"criterion id {cid!r} is missing, repeated or not lower-case letters, digits, - and _")
    if not str(item.get("text", "")).strip():
        raise Invalid(f"{cid} has no text")
    check, screen = (str(item.get(key) or "").strip() for key in ("check", "screen"))
    if not check and not screen:
        raise Invalid(f"{cid} has no check command and no screen capture")
    if screen and not SCREEN.match(screen):
        raise Invalid(f"{cid}: screen is '<url|html|md|text> <source>', not {screen!r}")
    if not isinstance(item.get("passes"), bool):
        raise Invalid(f"{cid}: passes is true or false")
    if not isinstance(item.get("model", False), bool):
        raise Invalid(f"{cid}: model is true or false")
    phase = item.get("phase", 1)
    if not isinstance(phase, int) or isinstance(phase, bool) or phase < 1:
        raise Invalid(f"{cid}: phase is a whole number from 1")
    if strict and "phase" not in item:
        raise Invalid(f"{cid} has no phase (the number of the phase that builds it)")
    short = flat(item.get("short") or "")
    if strict and not short:
        raise Invalid(f"{cid} has no short (what the report prints for it, {SHORT_MAX} characters at most)")
    if len(short) > SHORT_MAX:
        raise Invalid(f"{cid}: short is {len(short)} characters; {SHORT_MAX} at most")


def _check_gallery(gallery):
    if not isinstance(gallery, list) or not 1 <= len(gallery) <= 4:
        raise Invalid("gallery is a list of 1 to 4 items")
    for number, item in enumerate(gallery, 1):
        if not isinstance(item, dict):
            raise Invalid(f"gallery item {number} is not an object")
        title, given = (flat(item.get(key) or "") for key in ("title", "input"))
        if not 1 <= len(title) <= SHORT_MAX:
            raise Invalid(f"gallery item {number}: title is 1 to {SHORT_MAX} characters")
        if not 1 <= len(given.split()) <= INPUT_WORDS:
            raise Invalid(f"gallery item {number}: input is the text given to the app, 1 to {INPUT_WORDS} words")
        if not SCREEN.match(str(item.get("screen") or "").strip()):
            raise Invalid(f"gallery item {number}: screen is '<url|html|md|text> <source>' of the output")


def phase_no(item):
    return item.get("phase", 1)


def n_phases(items):
    return max(phase_no(item) for item in items)


def upto(items, phase):
    """the criteria of phases 1 to `phase`"""
    return [item for item in items if phase_no(item) <= phase]


def fingerprint(items, gallery):
    """a hash of everything in criteria.json but `passes`"""
    core = []
    for item in items:
        kept = {key: str(item.get(key) or "") for key in ("id", "text", "check", "screen", "serve", "short", "phase")}
        if item.get("model"):
            kept["model"] = "true"
        core.append(kept)
    shown = [
        {key: str(item.get(key) or "") for key in ("title", "input", "screen", "run", "serve")} for item in gallery
    ]
    return hashlib.sha256(json.dumps({"criteria": core, "gallery": shown}, sort_keys=True).encode()).hexdigest()


def frozen(run, st):
    """the criteria and gallery as fixed at the start; a later edit of anything but `passes` stops the run's commands"""
    try:
        items, gallery = load_criteria(run)
    except Invalid as error:
        raise Refused(f"refused: {error}") from error
    if st.get("criteria_sha") and fingerprint(items, gallery) != st["criteria_sha"]:
        raise Refused("refused: criteria.json changed after the start (only `passes` may change); restore it")
    return items, gallery


def write_passes(source, run, passing=()):
    """write the criteria.json of the run folder `source` into `run`, with `passes` true for the ids in `passing`"""
    data = _parsed(source)
    for item in data["criteria"] if isinstance(data, dict) else data:
        item["passes"] = item["id"] in passing
    write_json(os.path.join(run, "criteria.json"), data)


def in_words(items):
    """the criteria as a prompt lists them"""
    lines = []
    for item in items:
        lines.append(f"- {item['id']}: {item['text']}")
        if item.get("check"):
            lines.append(f"  check: `{item['check']}`")
        if item.get("serve"):
            lines.append(f"  started first and stopped after: `{item['serve']}`")
        if item.get("screen"):
            lines.append(f"  screen capture: {item['screen']}")
    return "\n".join(lines)
