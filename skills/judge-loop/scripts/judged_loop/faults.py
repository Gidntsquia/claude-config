"""The confirmed faults as files: faults.md for the next candidates, faults.tsv for the record."""

import os

from judged_loop.files import append_row, one_line, read_json, score_text
from judged_loop.judges import confirmed_faults

COLUMNS = ("set", "piece", "judge", "part", "wanted", "shown", "confidence")


def write_faults(loop, kept):
    """plans/loop/faults.md: what the judges confirmed on the kept best, which the next candidates work from."""
    result = read_json(os.path.join(loop.path(kept["result"]), "result.json"))
    lines = [f"# Confirmed faults of the kept best {kept['sha']} (score {score_text(kept['score'])})", ""]
    with open(loop.path("faults.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines + fault_lines(result)) + "\n")


def fault_lines(result):
    lines = []
    for piece, name in enumerate(result["pieces"], 1):
        faults = faults_of_piece(result, piece)
        lines.append(f"## {name or 'the result'}: {len(faults)} confirmed major(s)")
        for judge, fault in faults:
            lines.append(
                f"- judge {judge}, {one_line(fault['part'])}: wanted {one_line(fault['wanted'])}; shown instead "
                f"{one_line(fault['shown'])} (confidence {fault['conf']})"
            )
        for record in result["judges"]:
            overall = record["turns"][piece - 1]["overall"]
            lines.append(f"- judge {record['judge']} on the whole: {one_line(overall)}")
    return lines


def faults_of_piece(result, piece):
    """[(judge, fault)] for the confirmed majors of one piece, counted from 1."""
    return [
        (record["judge"], fault)
        for record in result["judges"]
        for number, fault in confirmed_faults(record)
        if number == piece
    ]


def log_faults(loop, label, result):
    """Every confirmed major of a judged set as a row of plans/loop/faults.tsv."""
    for record in result["judges"]:
        for piece, fault in confirmed_faults(record):
            words = [one_line(fault[key]) for key in ("part", "wanted", "shown")]
            name = result["pieces"][piece - 1] or "-"
            append_row(
                loop.path("faults.tsv"), COLUMNS, [label, name, str(record["judge"]), *words, str(fault["conf"])]
            )
