"""The ledger's line for a report: which opening form it took and what shape its title has, so the next one can differ."""

import datetime
import hashlib
import json
import os
import re

from report_text import FORMS, ledger_path, notes_section

KEEP = set(
    """a an the of to in on at by for from with without into onto over under after before since until than as and or but
nor so yet if when while that which who whom whose what where why how this these those it its it's is are was were be been
being am do does did done has have had not no never more most less least one two three every each all some any half twice
you your yours i me my we us our they them their he she his her cost costs beat won lost took ran made got went
came found left paid ate saved broke waited stayed kept outweighed outran passed failed carried grew fell rose doubled
halved everything nothing something anything wrote said asked wanted needed used""".split()
)
TITLE_FIGURE = re.compile(r"\{[A-Za-z0-9_]+@?\}|\[\[.+?\]\]|[−+-]?\d[\d,.]*%?")


def title_shape(title):
    """the title with figures as N and nouns (every word outside a short list of function words and verbs) as _"""
    shape = []
    for word in re.findall(r"N|[A-Za-z][A-Za-z'’-]*", TITLE_FIGURE.sub(" N ", title)):
        token = word if word == "N" or _keeps_its_place(word.lower()) else "_"
        if token != "_" or shape[-1:] != ["_"]:
            shape.append(token)
    return " ".join(shape)


def _keeps_its_place(word):
    return word in KEEP or (word.endswith("ed") and len(word) > 4)


def notes_form(outdir):
    """the form named on NOTES.md's '## Openings' line 'pick: <form>' (None when absent)"""
    openings = notes_section(outdir, "Openings") or ""
    pick = re.search(r"^\W*pick\W*\s*[:=]?\s*\**`?([a-z-]+)", openings, re.M | re.I)
    form = pick.group(1).lower() if pick else None
    return form if form in FORMS else None


def first_sentence(blocks):
    """the first sentence of the opening: the first paragraph after the who line, skipping a short label line"""
    kinds = [kind for kind, _ in blocks]
    if "who" not in kinds:
        return ""
    for kind, body in blocks[kinds.index("who") + 1 :]:
        is_label = len(str(body).split()) <= 8 and "{" not in body
        if kind == "p" and not is_label:
            return re.split(r"(?<=[.!?])\s+(?=[A-Z])", body.strip())[0]
    return ""


def write_ledger(outdir, blocks):
    """Put this report's line last in the ledger, in place of the one it had. → the line's fields"""
    title = next((body for kind, body in blocks if kind == "h1"), "")
    row = {
        "ts": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "out": os.path.realpath(outdir),
        "form": notes_form(outdir),
        "title": title,
        "title_shape": title_shape(title),
        "first_sentence_sha1": hashlib.sha1(first_sentence(blocks).encode("utf-8")).hexdigest(),
    }
    path = ledger_path()
    lines = _other_lines(path, row["out"]) + [json.dumps(row, ensure_ascii=False)]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(line + "\n" for line in lines)
    return row


def _other_lines(path, outdir):
    """The ledger's lines about other reports. A line that is no JSON is kept and named."""
    if not os.path.exists(path):
        return []
    kept = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                print(f"ledger: {path} line {number} is not JSON, kept as it is")
                kept.append(line.rstrip("\n"))
                continue
            if row.get("out") != outdir:
                kept.append(json.dumps(row, ensure_ascii=False))
    return kept
