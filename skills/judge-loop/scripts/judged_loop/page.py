"""`page`: plans/loop/page.html, the loop round by round for a person to read."""

import html
import itertools
import os

from judged_loop.faults import faults_of_piece
from judged_loop.files import one_line, picture_data, picture_type, pieces_of, read_json, read_text, score_text

TEXT_SHOWN = 20000  # characters of one text file
CSS = """
body{font:16px/1.5 system-ui,sans-serif;margin:0;background:#f6f5f1;color:#1c1b19}
main{max-width:1180px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:26px;margin:0 0 4px} h2{font-size:21px;margin:40px 0 8px;padding-top:16px;border-top:2px solid #d9d6cc}
h3{font-size:15px;margin:16px 0 6px;color:#5b584f;text-transform:uppercase;letter-spacing:.04em}
.wanted{background:#fff;border-left:4px solid #2f6f5e;padding:10px 14px;margin:12px 0;white-space:pre-wrap}
.sum{color:#5b584f;margin:0 0 4px}
.pair{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}
.pair>div{flex:1 1 420px;min-width:0;background:#fff;border:1px solid #d9d6cc;border-radius:6px;padding:10px}
img{max-width:100%;height:auto;display:block;margin:6px 0;border:1px solid #e6e3da}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#faf9f5;padding:8px;margin:6px 0;font-size:13px;max-height:420px;overflow:auto}
.name{font-size:13px;color:#5b584f}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:#fff;font-size:14px}
th,td{text-align:left;padding:6px 8px;border:1px solid #d9d6cc;vertical-align:top}
th{background:#eceae2}
.keep{color:#1d6b3f;font-weight:600} .discard{color:#8a3324} .pass{color:#1d6b3f;font-weight:700} .fail{color:#8a3324;font-weight:700}
ul{margin:4px 0 0;padding-left:20px}
@media (prefers-color-scheme:dark){body{background:#191917;color:#e9e6dd}.pair>div,table,.wanted{background:#232320}
th{background:#2d2d29}th,td,.pair>div,img{border-color:#3b3a35}pre{background:#1e1e1b}.sum,.name,h3{color:#a8a497}
h2{border-color:#3b3a35}.keep,.pass{color:#6fcf97}.discard,.fail{color:#f0907c}}
"""
CANDIDATES_HEAD = (
    "<h3>Candidates</h3><div class='scroll'><table><tr><th>#</th><th>Commit</th><th>Score</th>"
    "<th>Verdict</th><th>Fault worked on</th><th>Change</th><th>Cost</th><th>Result</th></tr>"
)
ANCHORS_HEAD = (
    "<div class='scroll'><table><tr><th>Anchor</th><th>Kind</th><th>Judges</th>"
    "<th>Confirmed majors</th><th>As it should be</th></tr>"
)


def esc(value):
    return html.escape(str(value))


def write_page(loop):
    state = loop.need_state("page")
    rows = loop.rows()
    total = sum(float(row["cost"]) for row in rows) + state.get("extra_cost", 0)
    by_round = [(number, list(group)) for number, group in itertools.groupby(rows, key=lambda row: int(row["round"]))]
    built_rounds = sum(number > 0 for number, _ in by_round)
    references = show_files(loop.section.references)
    parts = [
        "<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width,"
        f"initial-scale=1'><title>Judged loop</title><style>{CSS}</style><main>",
        "<h1>Judged loop, round by round</h1>",
        summary(loop, state, rows, built_rounds, total),
    ]
    if loop.section.wanted:
        parts.append(f'<h3>Wanted</h3><div class="wanted">{esc(loop.section.wanted)}</div>')
    kept = None
    for number, round_rows in by_round:
        kept = next((row for row in round_rows if row["verdict"] == "keep"), kept)
        confirms = [confirm for confirm in state.get("confirms", []) if confirm["round"] == number]
        parts += round_parts(loop, state, number, round_rows, kept, confirms, references)
    parts.append("</main></html>")
    with open(loop.path("page.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    return f"page: plans/loop/page.html, {built_rounds} round(s), ${total:.2f}"


def summary(loop, state, rows, built_rounds, total):
    if state.get("passed"):
        standing = f'<span class="pass">Passed</span> at {esc(state["passed"]["time"])}'
    elif loop.is_over(state):
        standing = '<span class="fail">Stopped at the time limit</span>'
    else:
        standing = "Running"
    goal = "0 passes" if loop.judged else f"target {esc(loop.section.target)}"
    candidates = sum(row["cand"] != "kept" for row in rows)
    used = (max(state["ends"].values()) - state["start"]) / 3600
    return (
        f'<p class="sum">{standing}. Kept best {esc(state["kept"]["sha"])}, score '
        f"{esc(score_text(state['kept']['score']))} (lower is better, {goal}). "
        f"{built_rounds} round(s), {candidates} candidates, "
        f"${total:.2f}, {used:.1f} h of {loop.section.time_limit / 3600:.1f} h.</p>"
    )


def round_parts(loop, state, number, rows, kept, confirms, references):
    """A round: its heading, the kept result beside the references, the faults, the candidates, the second judgings."""
    candidates = [row for row in rows if row["cand"] != "kept"]
    cost = sum(float(row["cost"]) for row in rows) + sum(confirm["cost"] for confirm in confirms)
    facts = f"${cost:.2f}{duration(state, number)}, judged {esc(rows[-1]['time'])}.</p>"
    if number == 0:
        heading = f"<h2>Start: the first attempt</h2><p class='sum'>Score {esc(kept['score'])}, {facts}"
    else:
        heading = (
            f"<h2>Round {number}: {outcome(candidates, kept)}</h2><p class='sum'>{len(candidates)} candidates, {facts}"
        )
    result = show_result(loop, kept["dir"])
    left = f"<div><h3>Kept result after this round ({esc(kept['commit'])})</h3>{result}</div>"
    right = f"<div><h3>References</h3>{references}</div>" if references else ""
    parts = [heading, f'<div class="pair">{left}{right}</div>']
    if loop.judged:
        parts.append(show_faults(loop, kept["dir"]))
    if candidates:
        parts += [CANDIDATES_HEAD, *map(candidate_row, candidates), "</table></div>"]
    for confirm in confirms:
        parts += confirm_parts(confirm)
    return parts


def duration(state, number):
    """The time from the round before to the end of this one."""
    ends = state["ends"]
    if str(number) not in ends:
        return ""
    began = ends.get(str(number - 1), state["start"])
    return f", {max(0, ends[str(number)] - began) / 60:.0f} min"


def outcome(candidates, kept):
    if kept in candidates:
        return f"candidate {esc(kept['cand'])} kept, score {esc(kept['score'])}"
    return f"nothing kept, the best stays at {esc(kept['score'])}"


def candidate_row(row):
    word = "kept" if row["verdict"] == "keep" else "discarded"
    return (
        f"<tr><td>{esc(row['cand'])}</td><td>{esc(row['commit'])}</td><td>{esc(row['score'])}</td>"
        f"<td class='{esc(row['verdict'])}'>{word}</td><td>{esc(row['fault'])}</td>"
        f"<td>{esc(row['change'])}</td><td>${esc(row['cost'])}</td>"
        f"<td><a href='{esc(row['dir'])}/out/'>files</a></td></tr>"
    )


def confirm_parts(confirm):
    verdict = (
        '<span class="pass">the pass stands</span>'
        if confirm["ok"]
        else '<span class="fail">the pass does not stand</span>'
    )
    heading = (
        f"<h3>Second judging at the pass, {esc(confirm['time'])}</h3><p class='sum'>The kept result scored "
        f"{esc(confirm['score'])} when judged again; {verdict}. ${confirm['cost']:.2f}.</p>"
    )
    if not confirm["anchors"]:
        return [heading]
    return [heading, ANCHORS_HEAD, *map(anchor_row, confirm["anchors"]), "</table></div>"]


def anchor_row(anchor):
    if anchor["kind"] == "wrong":
        kind = "known wrong: every judge must fail it"
        is_right = all(mark == "FAIL" for mark in anchor["marks"])
    else:
        kind = "reference: no confirmed major"
        is_right = anchor["score"] == 0
    css_class, word = ("pass", "yes") if is_right else ("fail", "no")
    return (
        f"<tr><td>{esc(anchor['name'])}</td><td>{kind}</td><td>{esc(' '.join(anchor['marks']))}</td>"
        f"<td>{esc(anchor['score'])}</td><td class='{css_class}'>{word}</td></tr>"
    )


def show_files(files):
    """[(label, path)] as the page shows them: a picture built in as a data: URI, so the page alone still shows it;
    anything else as its text."""
    return "".join(f'<div class="name">{esc(label)}</div>{show_file(label, path)}' for label, path in files)


def show_file(label, path):
    media_type = picture_type(path)
    try:
        if media_type:
            return f'<img src="data:{media_type};base64,{picture_data(path)}" alt="{esc(label)}">'
        return f"<pre>{esc(read_text(path, TEXT_SHOWN))}</pre>"
    except OSError:
        return "<pre>(file is gone)</pre>"


def show_result(loop, folder):
    out = loop.path(folder, "out")
    pieces = pieces_of(out) if os.path.isdir(out) else []
    if not pieces:
        return "<p>(nothing captured)</p>"
    return "".join(
        (f'<div class="name"><b>{esc(name)}</b></div>' if name else "") + show_files(files) for name, files in pieces
    )


def show_faults(loop, folder):
    result = read_json(loop.path(folder, "result.json"))
    if not result:
        return ""
    items = []
    for piece, name in enumerate(result["pieces"], 1):
        place = esc(f"{name}: ") if name else ""
        for judge, fault in faults_of_piece(result, piece):
            items.append(
                f"<li>{place}<b>{esc(one_line(fault['part']))}</b>, judge {judge}: "
                f"wanted {esc(one_line(fault['wanted']))}; shown instead {esc(one_line(fault['shown']))}</li>"
            )
    if not items:
        return "<h3>Confirmed faults</h3><p>None: no judge's major was confirmed.</p>"
    return f"<h3>Confirmed faults ({len(items)})</h3><ul>{''.join(items)}</ul>"
