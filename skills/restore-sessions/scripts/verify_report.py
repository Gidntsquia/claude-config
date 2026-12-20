#!/usr/bin/env python3
"""Waits until every session apply.sh reopened is back, and prints the closing lines for the user.

A session is back when Claude's process file (~/.claude/sessions/<pid>.json) has its session id and its pane. What the
user does there meanwhile is no problem. See watch.py for the two things it types: the answer to the summary menu, and
`Continue` into a session that was cut off in the middle of a task.
Everything else goes to DIR/report.md: the panes, each session, the screens of the problems, the sessions left out.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from choose_sessions import short_path
from live_tmux import list_panes
from planned_pane import read_plan
from resumed_pane import capture, plain
from session_names import label
from watch import Watched, watch


def parse_args():
    parser = argparse.ArgumentParser(
        prog="verify.sh", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("dir", metavar="DIR", type=Path, help="the folder apply.sh ran on")
    parser.add_argument("--speed", metavar="TIMES", type=float, default=1, help="how fast its clock runs, for tests")
    return parser.parse_args()


def read_tsv(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as lines:
        return [line.rstrip("\n").split("\t") for line in lines]


def session_line(session):
    # a view grouped with a tmux session lists the same pane under another name: the planned session's counts
    tmux_session = session.row.target.partition(":")[0]
    place = f"{tmux_session}:{session.live.window}.{session.live.index}" if session.live else session.row.target
    note = f"now {session.now}" if session.now else session.note
    return f"{label(session.row)} → {place}{f', {note}' if note else ''}"


def closing_lines(sessions, rest):
    yield from (session_line(session) for session in sessions if not session.problem)
    if rest["recent"]:
        yield f'recent, say "also <name>": {", ".join(rest["recent"])}'
    if rest["others"]:
        yield f"{rest['others']} others not reopened"
    yield from rest["problems"]
    yield from (session.problem for session in sessions if session.problem)


def windows_part(sessions, panes):
    held = {session.pane_id: f"{label(session.row)} {session.row.id[:8]}" for session in sessions}
    names = {session.row.target.rpartition(".")[0] for session in sessions}
    yield "\n## Panes after the run\n"
    for pane in panes:
        if pane.window_name in names:
            yield f"- {pane.window_name}.{pane.index}: {held.get(pane.id, pane.command)}"


def sessions_part(sessions):
    yield "\n## Sessions\n"
    for session in sessions:
        row = session.row
        details = f"model {row.model or '?'}; mode {row.mode or '?'}; mid-task {row.midtask}; {short_path(row.cwd)}"
        yield f"- {row.id} {session.problem or session_line(session)}; {details}"
        if session.problem and session.live:
            yield from (f"    > {line}" for line in map(plain, capture(session.pane_id)) if line)


def rest_part(folder):
    yield "\n## Windows Terminal windows\n"
    yield from (f"- {title} (tmux {name}): {status}" for name, title, _, status in read_tsv(folder / "wt.tsv"))
    applied = folder / "apply.txt"
    lines = applied.read_text(encoding="utf-8").splitlines() if applied.exists() else []
    yield from (f"- {line}" for line in lines if line.startswith("WARNING:"))
    yield "\n## Not reopened\n"
    for session, cwd, why in read_tsv(folder / "skipped.tsv"):
        yield f"- {session[:8]} {short_path(cwd)}: {why}"


def main():
    args = parse_args()
    rows = {row.key: row for row in read_plan(args.dir / "plan.tsv") if row.role == "claude"}
    sessions = [Watched(rows[key], pane) for key, pane, _, _ in read_tsv(args.dir / "panes-final.tsv") if key in rows]
    watch(sessions, args.speed)
    rest = json.loads((args.dir / "rest.json").read_text(encoding="utf-8"))
    closing = "\n".join(closing_lines(sessions, rest)) + "\n"
    report = [closing, *windows_part(sessions, list_panes() or []), *sessions_part(sessions), *rest_part(args.dir)]
    (args.dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(closing, end="")


if __name__ == "__main__":
    main()
