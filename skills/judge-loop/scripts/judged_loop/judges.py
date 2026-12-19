"""Three fresh judges and one second pass on each set of captured files."""

import os
import random
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from typing import NamedTuple

from judged_loop.files import now_et, one_line, read_json, write_json
from judged_loop.messages import (
    Briefing,
    after_comma,
    file_blocks,
    parse_claims,
    parse_piece,
    prompt_sections,
    text_block,
)
from judged_loop.session import launch, no_session

JUDGES = 3  # an odd panel, so a majority is always there
AT_ONCE = 2  # the usage guard allows two headless sessions at once
# Outside the project, so that no project file, path or commit message reaches a judge.
JUDGE_HOME = os.path.join(os.path.expanduser("~"), ".cache", "judge-loop")


class JudgedSet(NamedTuple):
    pieces: list  # from pieces_of
    out: str  # the folder for its result.json and the judges' logs
    person_item: int = None  # set when this is the item of a `Rejected:` or `Accepted:` line


def judge_sets(loop, sets):
    """One result per set, each also written as its result.json. A set that was judged without error under the same
    prompts is read back."""
    hashes = loop.hashes()
    results = [earlier_result(judged_set, hashes) for judged_set in sets]
    fresh = [i for i, result in enumerate(results) if not result]
    if not fresh:
        return results

    references = file_blocks(loop.section.references)
    judging = Briefing(loop, prompt_sections(loop.judge_prompt, "judge.txt"), references)
    checking = Briefing(loop, prompt_sections(loop.filter_prompt, "filter.txt"), references)
    with ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
        tasks = [(judging, sets[i], number) for i in fresh for number in range(1, JUDGES + 1)]
        records = list(pool.map(lambda task: judge(*task), tasks))
        panels = [records[start : start + JUDGES] for start in range(0, len(records), JUDGES)]
        second_passes = list(pool.map(lambda i, panel: second_pass(checking, sets[i], panel), fresh, panels))

    for i, panel, confirmation in zip(fresh, panels, second_passes):
        results[i] = result_of(sets[i], hashes, panel, confirmation)
        write_json(os.path.join(sets[i].out, "result.json"), results[i])
    return results


def earlier_result(judged_set, hashes):
    result = read_json(os.path.join(judged_set.out, "result.json"))
    if not result or result["error"] or result["hashes"] != hashes:
        return None
    return dict(result, cost=0.0, launches=0, reused=True)


def judge(briefing, judged_set, number):
    """One judge's session, with a turn for each piece of the set."""
    texts = briefing.texts
    turns = []
    for i, (name, files) in enumerate(judged_set.pieces, 1):
        text = texts["ITEM"].replace("{I}", str(i)).replace("{K}", str(len(judged_set.pieces)))
        content = [text_block(text.replace("{NAME}", after_comma(name))), *file_blocks(files)]
        if not turns:
            content = briefing.opening(judged_set.person_item) + content
        turns.append((f"piece-{i}", content, parse_piece))
    cwd = os.path.join(JUDGE_HOME, f"j{number}")
    record = launch(f"judge {number}", cwd, turns, texts["RETRY"], os.path.join(judged_set.out, f"judge-{number}"))
    record["judge"] = number
    return record


def second_pass(briefing, judged_set, panel):
    """One fresh session sees every major the judges claimed, beside the files, and answers CONFIRM or REJECT; the
    answer goes on each major. Returns the session's record."""
    if any(record["error"] for record in panel):
        return no_session()
    texts = briefing.texts
    turns = []
    claims_of_turns = []
    for i, (name, files) in enumerate(judged_set.pieces, 1):
        claims = [
            fault
            for record in panel
            for turn in record["turns"]
            if turn["name"] == f"piece-{i}"
            for fault in turn["faults"]
            if fault["sev"] == "major"
        ]
        if not claims:
            continue
        random.shuffle(claims)  # no claim's place says which judge made it
        text = texts["CLAIMS"].replace("{NAME}", after_comma(name)).replace("{CLAIMS}", claim_list(claims))
        content = [text_block(text), *file_blocks(files)]
        if not turns:
            content = briefing.opening(judged_set.person_item) + content
        turns.append((f"piece-{i}", content, partial(parse_claims, expected=len(claims))))
        claims_of_turns.append(claims)
    if not turns:
        return no_session()

    cwd = os.path.join(JUDGE_HOME, "f")
    record = launch("second pass", cwd, turns, texts["RETRY"], os.path.join(judged_set.out, "filter"))
    if not record["error"]:
        for claims, turn in zip(claims_of_turns, record["turns"]):
            for fault, answer in zip(claims, turn["claims"]):
                fault["confirmed"] = answer["confirm"]
                fault["filter"] = answer["why"]
    return record


def claim_list(claims):
    return "\n".join(
        f"{number}. {one_line(fault['part'])}: {one_line(fault['wanted'])} / {one_line(fault['shown'])}"
        for number, fault in enumerate(claims, 1)
    )


def result_of(judged_set, hashes, panel, confirmation):
    errors = [f"judge {record['judge']}: {record['error']}" for record in panel if record["error"]]
    if confirmation["error"]:
        errors.append(f"second pass: {confirmation['error']}")
    records = [*panel, confirmation]
    result = {
        "error": errors[0] if errors else None,
        "hashes": hashes,
        "judges": panel,
        "filter": confirmation,
        "pieces": [name for name, _ in judged_set.pieces],
        "cost": round(sum(record["cost"] for record in records), 4),
        "launches": sum(record["launches"] for record in records),
        "time": now_et(),
    }
    if not errors:
        majors = [len(confirmed_faults(record)) for record in panel]
        result["marks"] = ["FAIL" if number else "PASS" for number in majors]
        result["score"] = sum(majors)
        result["claimed"] = sum(
            fault["sev"] == "major" for record in panel for turn in record["turns"] for fault in turn["faults"]
        )
    return result


def confirmed_faults(record):
    """[(piece number, fault)] for one judge's confirmed majors."""
    return [
        (int(turn["name"].split("-")[1]), fault)
        for turn in record["turns"]
        for fault in turn["faults"]
        if fault.get("confirmed")
    ]
