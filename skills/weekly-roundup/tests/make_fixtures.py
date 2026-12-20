#!/usr/bin/env python3
"""make_fixtures.py <a|b> [--root DIR] [--expected FILE]
Generate fake git repos + Claude session jsonl for one machine, under DIR (default /root).
With --expected, write the expected totals for BOTH machines to FILE."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pricing import PRICING  # noqa: E402  the price table only: a total from gather_data's own code would prove nothing


class Session(NamedTuple):
    id: str
    model: str
    input: int
    output: int
    cache_read: int
    cache_5m: int


SONNET, FABLE = "claude-sonnet-4-5", "claude-fable-5-1"
SESSIONS = {
    "a": {
        "alpha-app": [
            Session("aaaaaaa1-0000-4000-8000-000000000001", SONNET, 100_000, 200_000, 50_000, 0),
            Session("aaaaaaa1-0000-4000-8000-000000000002", FABLE, 10_000, 20_000, 400_000, 100_000),
        ],
        "scratch": [Session("aaaaaaa1-0000-4000-8000-000000000003", SONNET, 30_000, 60_000, 0, 0)],
    },
    "b": {
        "beta-tool": [Session("bbbbbbb1-0000-4000-8000-000000000001", FABLE, 50_000, 100_000, 200_000, 0)],
        "scratch": [
            Session("bbbbbbb1-0000-4000-8000-000000000002", SONNET, 40_000, 80_000, 10_000, 0),
            Session("bbbbbbb1-0000-4000-8000-000000000003", FABLE, 5_000, 10_000, 0, 20_000),
        ],
    },
}
REPOS = {"a": ("alpha-app", 3), "b": ("beta-tool", 2)}  # its name, and its commits within the week
BEFORE_THE_WEEK = 1_000_000  # tokens of a message before the week's first hour: they must not be counted


def cost_of(session):
    price = PRICING.get(session.model) or PRICING["claude-sonnet-5"]  # unknown models priced as sonnet-5
    return (
        session.input * price["in"]
        + session.output * price["out"]
        + session.cache_read * price["in"] * price.get("cache_read_mult", 0.1)
        + session.cache_5m * price["in"] * 1.25
    ) / 1e6


def expected():
    out = {
        "window_start": "2026-10-04",
        "token_window_start": "2026-10-04T22:00:00",
        "cap_pct": {"S1": 55, "S2": 40, "S3": 55},
        "machines": {},
        "projects": {},
        "person": {"root@machine-a": "Jet", "root@machine-b": "Jaxon"},  # run.sh varies the spelling per run
    }
    for letter, projects in SESSIONS.items():
        device = f"root@machine-{letter}"
        machine = {"sessions": 0, "fe_tokens": 0.0, "cost": 0.0, "misc_sessions": 0, "misc_fe_tokens": 0.0}
        for name, sessions in projects.items():
            for session in sessions:
                cost = cost_of(session)
                tokens = cost / 10.0 * 1e6
                machine["sessions"] += 1
                machine["fe_tokens"] += tokens
                machine["cost"] += cost
                if name == "scratch":
                    machine["misc_sessions"] += 1
                    machine["misc_fe_tokens"] += tokens
                else:
                    new = {"device": device, "commits": REPOS[letter][1], "fe_tokens": 0.0, "sessions": 0}
                    project = out["projects"].setdefault(name, new)
                    project["fe_tokens"] += tokens
                    project["sessions"] += 1
        out["machines"][device] = machine
    return out


def git(repo, *words, env=None):
    command = ["git", "-C", str(repo), *words]
    subprocess.run(command, check=True, capture_output=True, env={**os.environ, **(env or {})})


def make_repo(root, letter):
    name, commits = REPOS[letter]
    repo = Path(root) / "files" / name
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "Test")
    git(repo, "remote", "add", "origin", f"https://github.com/test/{name}")
    before_the_week = "2026-10-01T12:00:00+00:00"
    within_it = [f"2026-10-0{5 + day}T12:00:00+00:00" for day in range(commits)]
    for number, date in enumerate([before_the_week, *within_it]):
        (repo / f"f{number}.txt").write_text(f"{name} {number}\n", encoding="utf-8")
        git(repo, "add", ".")
        dates = {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        git(repo, "commit", "-q", "-m", f"{name} commit {number}", env=dates)


def usage(tokens_in, tokens_out, cache_read=0, cache_5m=0):
    return {
        "input_tokens": tokens_in,
        "output_tokens": tokens_out,
        "cache_read_input_tokens": cache_read,
        "cache_creation": {"ephemeral_5m_input_tokens": cache_5m, "ephemeral_1h_input_tokens": 0},
    }


def write_session(folder, session, number):
    """One transcript: the prompt, a message before the week, and the session's tokens in two messages within it."""

    def line(role, when, uuid, message):
        head = {"type": role, "timestamp": when, "uuid": uuid, "sessionId": session.id}
        return json.dumps({**head, "message": {"role": role, **message}})

    def answer(when, uuid, counts):
        return line("assistant", when, uuid, {"id": uuid, "model": session.model, "usage": counts})

    half = usage(session.input // 2, session.output // 2, session.cache_read // 2, session.cache_5m // 2)
    prompt = {"content": f"fixture task {number} for {session.id[:8]}"}
    lines = [
        line("user", "2026-10-06T14:00:00Z", f"u{session.id}", prompt),
        answer("2026-10-03T14:00:00Z", f"old{session.id}", usage(BEFORE_THE_WEEK, BEFORE_THE_WEEK)),
        answer("2026-10-06T14:05:00Z", f"m0{session.id}", half),
        answer("2026-10-07T09:00:00Z", f"m1{session.id}", half),
    ]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{session.id}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("machine", nargs="?", choices=["a", "b"])
    parser.add_argument("--root", default="/root")
    parser.add_argument("--expected")
    args = parser.parse_args()
    if args.expected:
        Path(args.expected).write_text(json.dumps(expected(), indent=1) + "\n", encoding="utf-8")
    if args.machine:
        make_repo(args.root, args.machine)
        for name, sessions in SESSIONS[args.machine].items():
            slug = "-root-scratch" if name == "scratch" else f"-root-files-{name}"
            for number, session in enumerate(sessions):
                write_session(Path(args.root) / ".claude" / "projects" / slug, session, number)
        print(f"fixtures for machine {args.machine} under {args.root}")


if __name__ == "__main__":
    main()
