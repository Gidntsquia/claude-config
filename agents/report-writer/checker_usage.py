#!/usr/bin/env python3
"""Sums the tokens and wall seconds of the subagents started since a time, by every session on this machine.

    python3 -I checker_usage.py <since ISO-8601 UTC, e.g. 2026-10-21T18:02:11Z> [--json]

Looks under ${CLAUDE_CONFIG_DIR:-~/.claude}/projects/*/<session>/subagents/agent-*.jsonl for subagent transcripts
whose first event is at or after <since>, and prints "tokens=N seconds=N agents=N" (every assistant event's
input + cache creation + cache read + output tokens; wall = first to last event timestamp, summed over agents).
Prints tokens=0 seconds=0 agents=0 when no subagent ran. Stdlib only.
"""

import glob
import json
import os
import sys
from datetime import datetime, timezone

TOKEN_FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def instant(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def timed_events(path):
    """(when, event) of every event with a time; a line still being written is not JSON yet and is left out."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("timestamp"):
                yield instant(event["timestamp"]), event


def tokens_of(event):
    if event.get("type") != "assistant":
        return 0
    usage = (event.get("message") or {}).get("usage") or {}
    return sum(int(usage.get(field) or 0) for field in TOKEN_FIELDS)


def agents_since(since):
    """{file, tokens, seconds} of every subagent whose first event is at or after that time."""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    for path in glob.glob(os.path.join(home, "projects", "*", "*", "subagents", "agent-*.jsonl")):
        if datetime.fromtimestamp(os.path.getmtime(path), timezone.utc) < since:
            continue
        events = list(timed_events(path))
        times = [when for when, _ in events]
        if times and min(times) >= since:
            tokens = sum(tokens_of(event) for _, event in events)
            yield {"file": path, "tokens": tokens, "seconds": round((max(times) - min(times)).total_seconds())}


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    agents = list(agents_since(instant(args[0])))
    tokens = sum(agent["tokens"] for agent in agents)
    seconds = sum(agent["seconds"] for agent in agents)
    if "--json" in args:
        print(json.dumps({"tokens": tokens, "seconds": seconds, "agents": len(agents), "per_agent": agents}))
    else:
        print(f"tokens={tokens} seconds={seconds} agents={len(agents)}")


if __name__ == "__main__":
    main()
