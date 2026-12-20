#!/usr/bin/env python3
"""Lists the Claude Code sessions a WSL/Windows stop killed.

A top-level <projects-dir>/<project>/<id>.jsonl counts if
 (a) it was last written within [stop - 60 min, stop + 5 s] ("recent"), or
 (b) Claude's process file <sessions-dir>/<pid>.json for it survived (Claude deletes it on a clean exit), last
     written in [since, stop + 5 s] ("open at stop"). since = --since (the stopped boot's start), else stop - 24 h.
sessions-dir is $RS_SESSIONS, else ~/.claude/sessions
unless a projects dir was given (tests): then (b) is off.
A session whose last prompt was /exit or /quit was closed on purpose and is never listed.
Prints one TSV line per session, oldest first; the columns are the fields of candidate.py.
Times are anything `date -d` reads, e.g. '2026-10-15 04:56:11' (local = ET) or 'Thu 2026-10-15 04:56:11 EDT'.
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from arguments import Parser
from candidate import Candidate
from clock import HOUR, read_time, show_time
from transcript import read_transcript

AFTER_STOP = 5  # seconds: the last writes of a dying session


def fail(message):
    print(f"find-sessions: {message}", file=sys.stderr)
    sys.exit(2)


def parse_args():
    parser = Parser(
        prog="find-sessions.sh",
        usage="find-sessions.sh <stop-time> [projects-dir] [--since <time>]",
        description=__doc__,
    )
    parser.add_argument("stop", metavar="stop-time", nargs="?", help="when WSL or Windows stopped")
    parser.add_argument(
        "projects", metavar="projects-dir", nargs="?", help="default: $RS_PROJECTS or ~/.claude/projects"
    )
    parser.add_argument("--since", metavar="<time>", default="", help="when the stopped boot started")
    args = parser.parse_args()
    if args.stop is None:
        parser.print_help()
        sys.exit(2)
    return args


def transcripts(projects):
    """(session id, path) of every top-level transcript."""
    for path in sorted(projects.glob("*/*.jsonl")):
        if path.parent.name != "memory" and path.is_file():
            yield path.stem, path


def is_alive(process):
    """The process of a process file still runs: the same pid with the same start time."""
    try:
        stat = Path(f"/proc/{int(process.get('pid'))}/stat").read_text(encoding="utf-8")
    except (OSError, TypeError, ValueError):
        return False
    start_time = stat.rsplit(")", 1)[1].split()[19]
    return start_time == str(process.get("procStart"))


def open_sessions(folder, since, until):
    """The ids of the interactive sessions whose process file outlived their process."""
    for path in sorted(folder.glob("*.json")):
        try:
            written = path.stat().st_mtime
            process = json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:  # its session has just ended
            continue
        except (OSError, ValueError) as error:
            print(f"find-sessions: process file left out: {path}: {error}", file=sys.stderr)
            continue
        if not isinstance(process, dict) or not since <= written <= until:
            continue
        if process.get("kind", "interactive") == "interactive" and process.get("sessionId") and not is_alive(process):
            yield process["sessionId"]


def killed_sessions(projects, sessions, stop, since):
    """(last write, id, path, why) of every session the stop killed, oldest first."""
    known = dict(transcripts(projects))
    written = {session: path.stat().st_mtime for session, path in known.items()}
    until = stop + AFTER_STOP
    why = {session: "recent" for session in known if stop - HOUR <= written[session] <= until}
    if sessions and sessions.is_dir():
        for session in open_sessions(sessions, since, until):
            if session in known:
                why.setdefault(session, "open at stop")
    return sorted((written[session], session, known[session], reason) for session, reason in why.items())


def sessions_folder(projects_given):
    if os.environ.get("RS_SESSIONS"):
        return Path(os.environ["RS_SESSIONS"])
    if projects_given or os.environ.get("RS_PROJECTS"):
        return None
    return Path.home() / ".claude/sessions"


def main():
    args = parse_args()
    stop = read_time(args.stop)
    if stop is None:
        fail(f"cannot read stop time: {args.stop}")
    since = read_time(args.since) if args.since else stop - 24 * HOUR
    if since is None:
        fail("cannot read --since time")
    projects = Path(args.projects or os.environ.get("RS_PROJECTS") or Path.home() / ".claude/projects")
    if not projects.is_dir():
        fail(f"no such projects dir: {projects}")

    for written, session, path, why in killed_sessions(projects.resolve(), sessions_folder(args.projects), stop, since):
        found = read_transcript(path)
        if found.closed:
            continue
        candidate = Candidate(
            id=session,
            cwd=found.cwd,
            agent=found.agent,
            model=found.model,
            mode=found.mode,
            midtask="yes" if found.midtask else "no",
            written=show_time(written),
            transcript=str(path),
            why=why,
            name=found.name,
            entrypoint=found.entrypoint,
            first_command=found.first_command,
            replies=str(found.replies),
        )
        print(candidate.line())


if __name__ == "__main__":
    main()
