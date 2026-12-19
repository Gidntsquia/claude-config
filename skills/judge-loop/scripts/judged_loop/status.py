"""`history` and `status`: where the loop stands."""

import time

from judged_loop.files import Stop, score_text

BEST_ROWS = 20
TABLE_HEAD = "| round.cand | commit | score | verdict | fault worked on | change |\n|---|---|---|---|---|---|"


def history(loop):
    rows = loop.rows()
    if not rows:
        raise Stop("history: no scored row yet: run baseline")
    best = sorted(rows, key=score_of, reverse=True)[-BEST_ROWS:]
    parts = [
        "# Scored history",
        "Lower is better. A change in a discard row did not help: try another.",
        f"## The {len(best)} best rows, best last",
        table(best),
        "## Every row, in order",
        table(rows),
    ]
    with open(loop.path("history.md"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(parts) + "\n")
    top = best[-1]
    return (
        f"history: {len(rows)} rows, best {top['round']}.{top['cand']} {top['commit']} score {top['score']}; "
        "plans/loop/history.md"
    )


def score_of(row):
    return float("inf") if row["score"] == "crash" else float(row["score"])


def table(rows):
    lines = [TABLE_HEAD]
    for row in rows:
        fault = row["fault"].replace("|", "/")
        change = row["change"].replace("|", "/")
        lines.append(
            f"| {row['round']}.{row['cand']} | {row['commit']} | {row['score']} | {row['verdict']} | {fault} | {change} |"
        )
    return "\n".join(lines)


def status(loop):
    state = loop.need_state("status")
    kept = state["kept"]
    used = (time.time() - state["start"]) / 3600
    built = ", ".join(f"{key} {candidate['sha']}" for key, candidate in sorted(state["cands"].items()))
    kinds = [item.kind for item in loop.section.person if not item.is_reference]
    return (
        f"round {state['round']}, {standing(loop, state)}; kept best {kept['sha']} score {score_text(kept['score'])}; "
        f"started {state['start_et']}, {used:.2f} h used of {loop.section.time_limit / 3600:.2f} h; "
        f"candidates built: {built or 'none'}; "
        f"person anchors: {kinds.count('wrong')} rejected, {kinds.count('ref')} accepted"
    )


def standing(loop, state):
    if state.get("passed"):
        return "passed"
    if loop.is_over(state):
        return "stopped at the time limit"
    if state.get("pending"):
        return "waits for the second judging of a 0"
    return "running"
