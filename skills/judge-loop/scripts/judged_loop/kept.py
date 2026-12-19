"""The kept best: its first score (`baseline`), and what follows when it changes or reaches a pass."""

import os
import time

from judged_loop.anchors import anchor_misses, find_anchors
from judged_loop.faults import log_faults, write_faults
from judged_loop.files import Stop, next_number, now_et, pieces_of, read_text, remove_if_there, score_text
from judged_loop.judges import JudgedSet, judge_sets


def baseline(loop):
    """Score HEAD as the kept best: the first attempt, or the same one again under changed prompts."""
    loop.need_check("baseline")
    state = loop.state()
    hashes = loop.hashes()
    if state and state.get("passed"):
        return passed_line(state)
    if state and (not loop.judged or state["kept"]["hashes"] == hashes):
        kept = state["kept"]
        raise Stop(f"baseline: the kept best {kept['sha']} is already scored ({score_text(kept['score'])})")
    need_clean_repo(loop)

    if not state:
        state = {
            "start": time.time(),
            "start_et": now_et(),
            "home": loop.branch(),
            "round": 1,
            "cands": {},
        }
    sha = loop.head()
    rescore = f"rescore-{next_number(loop.dir, 'rescore')}" if state.get("kept") else None
    folder = f"{rescore or 'round-0'}/kept"
    score, cost = score_head(loop, folder, rescore or "0.kept")
    number = state["round"] - 1
    loop.add_row(
        round=number,
        cand="kept",
        commit=sha,
        score=score_text(score),
        verdict="keep",
        cost=f"{cost:.2f}",
        time=now_et(),
        prompt=hashes["prompt"],
        filter=hashes["filter"],
        fault="the kept best scored again under changed prompts" if rescore else "the first attempt",
        change="-",
        dir=folder,
    )
    state.setdefault("ends", {"0": time.time()})
    state["kept"] = kept_record(sha, score, folder, hashes)
    state["pending"] = False
    clauses = follow_up(loop, state, number)
    loop.save(state)
    return f"baseline: {sha} score {score_text(score)}{clauses}"


def need_clean_repo(loop):
    """A git repository with nothing uncommitted, which ignores plans/loop/ from here on."""
    if loop.try_git("rev-parse", "--is-inside-work-tree").returncode:
        raise Stop("baseline: the project is not a git repository: run git init and commit the first attempt")
    exclude = os.path.join(loop.git("rev-parse", "--absolute-git-dir"), "info", "exclude")
    excluded = read_text(exclude) if os.path.exists(exclude) else ""
    if "plans/loop/" not in excluded.split():
        os.makedirs(os.path.dirname(exclude), exist_ok=True)
        with open(exclude, "a", encoding="utf-8") as f:
            f.write("plans/loop/\n" if excluded.endswith("\n") or not excluded else "\nplans/loop/\n")
    if loop.git("status", "--porcelain", "--", ".", ":(exclude)plans"):
        raise Stop("baseline: uncommitted changes: commit the kept best first")


def score_head(loop, folder, label):
    """(score, cost) of the tree as it is, captured into the folder."""
    out = loop.path(folder, "out")
    error = loop.capture(out)
    if error:
        raise Stop(f"baseline: {error}")
    if not loop.judged:
        score, error = loop.metric()
        if error:
            raise Stop(f"baseline: {error}")
        return score, 0.0
    [result] = judge_sets(loop, [JudgedSet(pieces_of(out), loop.path(folder))])
    if result["error"]:
        raise Stop(f"baseline: not judged: {result['error']}: run baseline again")
    log_faults(loop, label, result)
    return result["score"], result["cost"]


def kept_record(sha, score, folder, hashes):
    return {"sha": sha, "score": score, "out": f"{folder}/out", "result": folder, "hashes": hashes}


def follow_up(loop, state, number, is_new=True):
    """Whether the kept best passes after round `number`, and its faults for the next candidates; returns the clauses
    for the caller's line. Only a new kept best can pass."""
    kept = state["kept"]
    if not loop.judged:
        if not is_new or kept["score"] > loop.section.goal:
            return ""
        state["passed"] = {"sha": kept["sha"], "score": kept["score"], "time": now_et(), "round": number}
        return f"; PASS: the target {loop.section.target} is met"
    clauses = f"; {confirm_pass(loop, state)}" if is_new and kept["score"] == 0 else ""
    write_faults(loop, kept)
    return clauses if state.get("passed") else clauses + "; faults in plans/loop/faults.md"


def confirm_pass(loop, state):
    """A kept best that scored 0 is judged once more, and the anchors with it. The pass stands only if it scores 0
    again, every judge fails every wrong anchor and no reference anchor has a confirmed major. Returns the clause for
    the caller's line."""
    kept = state["kept"]
    record, result = second_judging(loop, state)
    state.setdefault("confirms", []).append(record)
    state["pending"] = False
    if record["ok"]:
        state["passed"] = {"sha": kept["sha"], "score": 0, "time": record["time"], "round": record["round"]}
        return f"PASS: {kept['sha']} scored 0 twice and the anchors held"
    if record["score"]:
        kept["score"] = record["score"]
        kept["result"] = f"confirm/run-{record['run']}/kept"
        log_faults(loop, f"confirm-{record['run']}", result)
        return f"pass not confirmed: the second judging scored {record['score']}, which is the kept best's score now"
    # the result held but the judges misjudged an anchor: the prompts are not to be trusted until a check passes
    state["pending"] = True
    remove_if_there(loop.checked)
    return (
        f"pass not confirmed: {'; '.join(record['misses'])}: tighten plans/loop/judge_prompt.txt, run check, "
        "then baseline to judge the kept best again"
    )


def second_judging(loop, state):
    """(what the state keeps of it, the kept best's result)"""
    kept = state["kept"]
    anchors = find_anchors(loop)
    run = next_number(loop.path("confirm"), "run")
    folder = f"confirm/run-{run}"
    kept_set = JudgedSet(pieces_of(loop.path(kept["out"])), loop.path(folder, "kept"))
    anchor_sets = [JudgedSet(a.pieces, loop.path(folder, a.name), a.person_item) for a in anchors]
    result, *anchor_results = judge_sets(loop, [kept_set, *anchor_sets])
    cost = result["cost"] + sum(anchor_result["cost"] for anchor_result in anchor_results)
    state["extra_cost"] = round(state.get("extra_cost", 0) + cost, 4)
    if result["error"]:
        state["pending"] = True
        loop.save(state)
        raise Stop(f"the kept best scored 0 but its second judging failed ({result['error']}): run round again")

    misses = anchor_misses(anchors, anchor_results)
    record = {
        "run": run,
        "round": state["round"] - 1,
        "sha": kept["sha"],
        "score": result["score"],
        "time": now_et(),
        "cost": round(cost, 4),
        "misses": misses,
        "anchors": [
            {"name": a.name, "kind": a.kind, "marks": r.get("marks", ["ERROR"]), "score": r.get("score")}
            for a, r in zip(anchors, anchor_results)
        ],
        "ok": result["score"] == 0 and not misses,
    }
    return record, result


def passed_line(state):
    passed = state["passed"]
    return (
        f"passed: kept best {passed['sha']} score {score_text(passed['score'])} at {passed['time']}; "
        "nothing is left to run"
    )
