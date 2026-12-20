#!/usr/bin/env python3
"""Proposes where each session of find-sessions.sh goes, from the live tmux panes and claude processes.

Never changes tmux. Writes DIR/plan.tsv (a row per pane: the fields of planned_pane.py), DIR/skipped.tsv (id cwd
reason), DIR/ops.tsv (what apply.sh runs), DIR/rest.json (what the closing lines say of the others) and
DIR/before.txt (the panes now), and prints the plan as markdown.
Every session that was open at the stop comes back. Not reopened, but `keep` brings one back: the recent ones (the 5
newest are offered), headless `claude -p` runs, /restore-sessions runs, sessions with no Claude reply and, when the
restore is typed in an assistant session, other assistant sessions.
The pane the restore is typed in ($TMUX_PANE) is never moved, and no window gets a fifth pane.
RS_TMUX_L=<name> uses a private tmux server (tmux -L <name>), for tests. RS_SEED fixes the pets.

Corrections (--fix, any number, applied in order); exit 3 when one could not be applied:
  drop <id-prefix|words>    leave that session out
  keep <id-prefix|words>    bring back any session with a transcript; words name its project and agent, and the newest
                            that fits and is not open is taken
  <id-prefix> -> S:W        put it in tmux session S, window W (next free pane; a new window if W does not exist)
  <id-prefix> -> S:W.P      put it in pane P of S:W: an idle shell there, or the next new pane; any other is refused
  <id-prefix> -> S          put it in the first window of session S with room
"""

import json
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from arguments import Parser
from candidate import read_candidates
from choose_sessions import RunningSessions, choose, short_path
from clock import read_time
from corrections import apply_corrections
from layout import Layout, session_order
from live_tmux import base_index, list_panes, own_pane, write_pane_list
from plan_steps import plan_rows, plan_steps
from session_names import Library, label
from transcript import read_transcript


def time_given(flag, text):
    """Seconds since 1970, 0 for a time that is not given or cannot be read."""
    seconds = read_time(text) if text else 0
    if seconds is None:
        print(f"plan.sh: planned without {flag}: cannot read {text!r}", file=sys.stderr)
    return seconds or 0


def parse_args():
    parser = Parser(prog="plan.sh", description=__doc__)
    parser.add_argument("--candidates", metavar="FILE", help="what find-sessions.sh printed")
    parser.add_argument("--out", metavar="DIR", type=Path)
    parser.add_argument("--boot", metavar="TIME", default="", help="when this boot started")
    parser.add_argument("--projects", metavar="DIR", type=Path, help="default: $RS_PROJECTS or ~/.claude/projects")
    parser.add_argument("--fix", metavar="CORRECTION", action="append", default=[])
    parser.add_argument("--only", action="store_true", help="reopen nothing but what --fix names")
    args, unknown = parser.parse_known_args()
    if unknown:
        parser.error(f"unknown argument: {unknown[0]}")
    if not args.candidates or not os.path.isfile(args.candidates):
        parser.error("--candidates FILE is required")
    if not args.out:
        parser.error("--out DIR is required")
    args.projects = args.projects or Path(os.environ.get("RS_PROJECTS") or Path.home() / ".claude/projects")
    return args


def live_panes(out):
    """The panes of the tmux server. Without one every target session is simply new."""
    panes = list_panes()
    if panes is None:
        (out / "before.txt").write_text("(no tmux server running)\n", encoding="utf-8")
        return []
    write_pane_list(panes, out / "before.txt")
    return panes


def own_agent(projects):
    """The agent of the session the restore is typed in. A resumed one is told by its transcript only."""
    session = os.environ.get("CLAUDE_CODE_SESSION_ID")
    given = os.environ.get("CLAUDE_CODE_AGENT", "")
    if given or not session:
        return given
    path = next(projects.glob(f"*/{session}.jsonl"), None)
    return read_transcript(path).agent if path else ""


def write_tsv(path, rows):
    path.write_text("".join("\t".join(map(str, row)) + "\n" for row in rows), encoding="utf-8")


def table_row(row):
    if row.role == "pet":
        return f"| {row.target} | pet: {row.pet} ({row.how}) | ~ | | | | |"
    model = row.model.replace("claude-", "") or "?"
    details = [row.agent or "(none)", model, row.mode or "?", row.midtask]
    return f"| {' | '.join([row.target, row.id, short_path(row.cwd), *details])} |"


def print_table(rows):
    print("| tmux session:window.pane | session id | cwd | agent | model | mode | mid-task |")
    print("|---|---|---|---|---|---|---|")
    for row in rows:
        print(table_row(row))
    if not rows:
        print("| (nothing to open) | | | | | | |")


def print_list(title, items):
    if items:
        print(f"{title}: {', '.join(items)}")


def print_notes(rows, layout):
    print_list(
        "Idle shell panes reused (nothing running in them now)",
        [row.target for row in rows if row.how == "idle shell reused"],
    )
    print_list(
        "New tmux sessions (each gets a new Windows Terminal window)", sorted(layout.new_sessions, key=session_order)
    )
    print_list("New tmux windows", layout.new_windows)
    for note in layout.notes:
        print(f"Note: {note}")


def main():
    args = parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    layout = Layout(live_panes(args.out), base_index(), random.Random(os.environ.get("RS_SEED") or None), own_pane())
    running = RunningSessions()
    candidates = read_candidates(args.candidates)
    choice = choose(candidates, time_given("--boot", args.boot), running, own_agent(args.projects))
    if args.only:
        choice.recent, choice.chosen = choice.recent + choice.chosen, []

    places, errors = apply_corrections(choice, args.fix, Library(args.projects), running)
    errors += layout.place(choice.chosen, places)

    rows = plan_rows(layout.changed_windows() if choice.chosen else [])
    skipped = [(one.id, one.cwd, why) for one, why in choice.running + choice.others()]
    rest = {"recent": [label(one) for one in choice.offered()], "others": len(choice.others()), "problems": errors}
    if args.only:  # the others were told with the first restore
        rest.update(recent=[], others=0)
    write_tsv(args.out / "plan.tsv", [[row.line()] for row in rows])
    write_tsv(args.out / "skipped.tsv", skipped)
    write_tsv(args.out / "ops.tsv", plan_steps(layout) if choice.chosen else [])
    (args.out / "rest.json").write_text(json.dumps(rest, ensure_ascii=False), encoding="utf-8")

    print_table(rows)
    print_list("\nRecent, not reopened", [f"{label(one)} ({one.id[:8]})" for one in choice.offered()])
    print("\nSkipped (not reopened):" if skipped else "\nSkipped: none")
    for session, cwd, why in skipped:
        print(f"- {session[:8]} {short_path(cwd)}: {why}")
    print_notes(rows, layout)
    for error in errors:
        print(f"CORRECTION NOT APPLIED: {error}")
    sys.exit(3 if errors else 0)


if __name__ == "__main__":
    main()
