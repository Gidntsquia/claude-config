#!/usr/bin/env python3
"""Lists the Claude Code sessions a WSL/Windows stop ended, and the ones that had ended in the day before it.

Column `why` of a top-level <projects-dir>/<project>/<id>.jsonl:
  open at stop  its process file <sessions-dir>/<pid>.json was left behind by a dead process, last written in
                [since, stop + 5 s]; or its transcript was last written in [stop - 60 s, stop + 5 s], because an
                orderly shutdown lets Claude delete that file and write its closing lines.
                since = --since (the stopped boot's start), else stop - 24 h.
  recent        any other one last written in the 24 hours before the stop.
sessions-dir is $RS_SESSIONS, else ~/.claude/sessions
unless a projects dir was given (tests): then process files are not read.
A session whose last prompt was /exit or /quit was closed on purpose and is never listed.
Prints one TSV line per session, oldest first; the columns are the fields of candidate.py.
Times are anything `date -d` reads, e.g. '2026-10-15 04:56:11' (local = ET) or 'Thu 2026-10-15 04:56:11 EDT'.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from arguments import Parser
from candidate import OPEN, RECENT, candidate_of
from clock import HOUR, read_time
from live_claude import HOME_FOLDER, is_alive, read_processes
from transcript import read_transcript, transcripts

AFTER_STOP = 5  # seconds: the last writes of a dying session
SHUTDOWN = 60  # seconds: seen between a session's closing lines and the stop: 1 to 12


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


def left_behind(folder, since, until):
    """The ids of the interactive sessions whose process file outlived their process."""
    return {
        process.session
        for process in read_processes(folder)
        if process.interactive and since <= process.written <= until and not is_alive(process)
    }


def ended_sessions(projects, sessions, stop, since):
    """(last write, id, path, why) of every session that was open at the stop or ended in the day before it."""
    until = stop + AFTER_STOP
    killed = left_behind(sessions, since, until) if sessions and sessions.is_dir() else set()
    for session, path in transcripts(projects):
        written = path.stat().st_mtime
        if session in killed or stop - SHUTDOWN <= written <= until:
            yield written, session, path, OPEN
        elif stop - 24 * HOUR <= written <= until:
            yield written, session, path, RECENT


def sessions_folder(projects_given):
    if os.environ.get("RS_SESSIONS"):
        return Path(os.environ["RS_SESSIONS"])
    if projects_given or os.environ.get("RS_PROJECTS"):
        return None
    return HOME_FOLDER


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

    for written, _, path, why in sorted(
        ended_sessions(projects.resolve(), sessions_folder(args.projects), stop, since)
    ):
        found = read_transcript(path)
        if not found.closed:
            print(candidate_of(path, found, written, why).line())


if __name__ == "__main__":
    main()
