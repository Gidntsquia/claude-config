"""`check`: whether the judges, or the metric and the guard, can be trusted before anything is scored."""

import os
import shutil

from judged_loop.anchors import anchor_misses, copy_person_items, find_anchors
from judged_loop.files import (
    Stop,
    count,
    next_number,
    now_et,
    paths_in,
    remove_if_there,
    score_text,
    unreadable,
    write_json,
)
from judged_loop.judges import JudgedSet, judge_sets
from judged_loop.messages import template


def check(loop):
    return check_judges(loop) if loop.judged else check_metric(loop)


def check_metric(loop):
    score, error = loop.metric()
    if error:
        raise Stop(f"check: {error}")
    printed = score_text(-score if loop.section.direction == "higher" else score)
    code, _, _ = loop.run(loop.section.guard)
    if code:
        raise Stop(f"check: the metric prints {printed} but Guard exits {code} on the tree as it is")
    write_json(loop.checked, {"mode": "number", "time": now_et()})
    return f"check: number mode, the metric prints {printed} and Guard exits 0"


def check_judges(loop):
    """A clean check freezes the prompts: their hashes are what baseline, cand and round compare with."""
    anchors = prepare_anchors(loop)
    run = next_number(loop.path("check"), "run")
    sets = [JudgedSet(a.pieces, loop.path("check", f"run-{run}", a.name), a.person_item) for a in anchors]
    results = judge_sets(loop, sets)
    log_check(loop, run, anchors, results)
    cost = sum(result["cost"] for result in results)
    misses = anchor_misses(anchors, results)
    if misses:
        remove_if_there(loop.checked)
        raise Stop(
            f"check: missed: {'; '.join(misses)}: tighten plans/loop/judge_prompt.txt "
            f"(or filter_prompt.txt) and run check again (${cost:.2f})"
        )
    hashes = loop.hashes()
    write_json(loop.checked, dict(hashes, mode="judge", run=run, time=now_et()))
    return (
        f"check: clean, every judge failed {count(number_of(anchors, 'wrong'), 'wrong anchor')}"
        f"{reference_clause(loop, number_of(anchors, 'ref'))}"
        f"; prompts frozen at {hashes['prompt']} and {hashes['filter']} (${cost:.2f})"
    )


def prepare_anchors(loop):
    """The anchors, with the project's copies of the two prompts and the person's items put in place first."""
    os.makedirs(loop.dir, exist_ok=True)
    for name, copy in (("judge.txt", loop.judge_prompt), ("filter.txt", loop.filter_prompt)):
        if not os.path.exists(copy):
            shutil.copyfile(template(name), copy)
    copy_person_items(loop)
    anchors = find_anchors(loop)
    if not number_of(anchors, "wrong"):
        raise Stop("check: no wrong-* anchor in plans/loop/anchors/ (a damaged first attempt and an off-subject item)")
    for anchor in anchors:
        paths = paths_in(anchor.pieces)
        why = unreadable(paths) if paths else "it holds no file"
        if why:
            raise Stop(f"check: anchor {anchor.name}: {why}")
    return anchors


def number_of(anchors, kind):
    return sum(anchor.kind == kind for anchor in anchors)


def reference_clause(loop, number):
    if number:
        return f" and confirmed no major on {count(number, 'reference anchor')}"
    return " (no reference anchor)" if loop.section.references else ""


def log_check(loop, run, anchors, results):
    with open(loop.path("check.tsv"), "a", encoding="utf-8") as f:
        for anchor, result in zip(anchors, results):
            cells = [
                str(run),
                anchor.name,
                anchor.kind,
                " ".join(result.get("marks", ["ERROR"])),
                str(result.get("score", "")),
                f"{result['cost']:.2f}",
                result["time"],
                result["hashes"]["prompt"],
                result["hashes"]["filter"],
            ]
            f.write("\t".join(cells) + "\n")
