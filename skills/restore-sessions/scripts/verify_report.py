#!/usr/bin/env python3
"""Checks every pane apply.sh filled, about 12 s after it ran, and prints the report (also DIR/report.md).

A resumed pane must show the Claude prompt with an empty input box, the expected label on it (the session's --name if
it has one, else its agent), and the expected mode and model on the status line; a pet pane must run terminal-pet.
Then it takes a screenshot (~/.claude/local-tools/screen-capture.sh restore-sessions). Nothing is retried.
Captures go to DIR/capture-<pane>.txt.
"""

import argparse
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from captured_pane import capture
from choose_sessions import short_path
from live_tmux import list_panes, write_pane_list
from planned_pane import read_plan
from resumed_pane import check_claude, check_pet

CLAUDE_STARTS_IN = 12  # seconds
LOCAL_TOOLS = Path.home() / ".claude/local-tools"


@dataclass
class TerminalWindow:
    """A line of wt.tsv: a Windows Terminal window apply.sh opened."""

    tmux_name: str
    title: str
    handle: str
    status: str


def parse_args():
    parser = argparse.ArgumentParser(
        prog="verify.sh", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("dir", metavar="DIR", type=Path, help="the folder apply.sh ran on")
    parser.add_argument("--no-wait", action="store_true")
    parser.add_argument("--no-screenshot", action="store_true")
    return parser.parse_args()


def read_tsv(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as lines:
        return [line.rstrip("\n").split("\t") for line in lines]


def check_panes(folder, plan, panes):
    live = {pane.id: pane for pane in panes}
    rows = {row.key: row for row in plan}
    checks = []
    for key, pane_id, target, _ in read_tsv(folder / "panes-final.tsv"):
        row = rows[key]
        pane = capture(folder, pane_id, target, live.get(pane_id), row.id)
        checks.append((row, (check_pet if row.role == "pet" else check_claude)(row, pane)))
    return checks


def run_local_tool(name, *args):
    """What one of ~/.claude/local-tools printed; nothing when it is not installed or fails."""
    tool = LOCAL_TOOLS / name
    if not tool.exists():
        return ""
    done = subprocess.run([tool, *args], check=False, capture_output=True, text=True, errors="replace")
    if done.returncode:
        print(f"verify.sh: {name} {' '.join(args)}: {(done.stderr or done.stdout).strip()}", file=sys.stderr)
    return done.stdout.strip()


def bullets(items):
    for item in items or ["none"]:
        yield f"- {item}"


def windows_part(checks, panes):
    holds = {}
    for row, check in checks:
        holds[check.target] = f"pet: {row.pet}" if row.role == "pet" else f"claude {row.id[:8]} ({short_path(row.cwd)})"
    windows = {name: [] for name in sorted({target.rsplit(".", 1)[0] for target in holds if target != "gone"})}
    for pane in sorted(panes, key=lambda pane: pane.index):
        if pane.window_name in windows:
            held = holds.get(f"{pane.window_name}.{pane.index}", f"{pane.command} (was already here)")
            windows[pane.window_name].append(held)
    most = max(map(len, windows.values()), default=0)
    yield "## Panes after the run (window x pane)\n"
    yield f"| window | {' | '.join(f'pane {number}' for number in range(1, most + 1))} |"
    yield "|---" * (1 + most) + "|"
    for name, held in windows.items():
        yield f"| {name} | {' | '.join(held)} |"


def checks_part(checks):
    yield "\n## Checks (capture-pane, ~12 s after the last resume)\n"
    for _, check in checks:
        result = "FAIL" if check.problems else "PASS"
        yield f"- {result} {check.target} {check.what}: {'; '.join(check.problems) or check.seen}"
        for line in check.evidence:
            yield f"    > {line}"


def rest_part(folder, plan, checks):
    sessions = [row for row in plan if row.role == "claude"]
    yield "\n## Not reopened"
    yield from bullets(
        [f"{session[:8]} {short_path(cwd)}: {why}" for session, cwd, why in read_tsv(folder / "skipped.tsv")]
    )
    yield "\n## Stopped mid-task (say `continue` in that pane)"
    yield from bullets([f"{row.id[:8]} {short_path(row.cwd)}" for row in sessions if row.midtask == "yes"])
    yield "\n## Agent or model differs from the transcript"
    no_agent = "no agent in the transcript (/clear-ed session), came back without one"
    changed = [line for _, check in checks for line in check.changed]
    yield from bullets(changed + [f"{row.id[:8]}: {no_agent}" for row in sessions if not row.agent])


def main():
    args = parse_args()
    if not args.no_wait:
        time.sleep(CLAUDE_STARTS_IN)
    plan = read_plan(args.dir / "plan.tsv")
    panes = list_panes() or []
    write_pane_list(panes, args.dir / "after.txt")
    checks = check_panes(args.dir, plan, panes)

    picture = "" if args.no_screenshot else run_local_tool("screen-capture.sh", "restore-sessions")
    windows = [TerminalWindow(*line) for line in read_tsv(args.dir / "wt.tsv")]
    for window in windows:
        if window.handle:  # brought to the front by apply.sh; it stays there, but no longer on top of everything
            run_local_tool("win.sh", "untop", window.handle)

    report = [
        *windows_part(checks, panes),
        *checks_part(checks),
        f"\nCaptures: {args.dir}/capture-<pane>.txt (Claude screen) and capture-<pane>-shell.txt (shell screen)",
        f"Screenshot: {picture.splitlines()[-1] if picture else '(none taken)'}",
        *(f'Windows Terminal window "{window.title}" (tmux {window.tmux_name}): {window.status}' for window in windows),
        *rest_part(args.dir, plan, checks),
    ]
    text = "\n".join(report) + "\n"
    (args.dir / "report.md").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
