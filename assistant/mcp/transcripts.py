"""Claude Code's transcripts: the newest interactive one of a project folder."""

import datetime
import json
import os
import re
from collections.abc import Iterator

from folders import mtime
from settings import PROJECTS
from times import short_time


def transcript_slug(path: str) -> str:
    """Claude Code's folder name under ~/.claude/projects: every non-alphanumeric character becomes '-'"""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(path))


def latest_transcript(path: str) -> dict | None:
    """{id, agent, model, last_time_et, last_line, transcript}; headless runs (`claude -p`) are skipped"""
    folder = os.path.join(PROJECTS, transcript_slug(path))
    try:
        files = [os.path.join(folder, name) for name in os.listdir(folder) if name.endswith(".jsonl")]
    except OSError:
        return None  # no session ever ran there
    summaries = map(_summary, sorted(files, key=mtime, reverse=True))
    return next((s for s in summaries if s), None)


def _summary(file: str) -> dict | None:
    """None for a headless or unreadable transcript, or one the user wrote nothing in"""
    agent = model = last_time = last_line = ""
    user_entries = 0
    try:
        for entry in _entries(file):
            kind = entry.get("type")
            if kind == "agent-setting":
                agent = entry.get("agentSetting") or agent
            elif kind == "user":
                if entry.get("entrypoint") == "sdk-cli" or entry.get("promptSource") == "sdk":
                    return None
                user_entries += 1
                last_time = entry.get("timestamp") or last_time
            elif kind == "assistant":
                message = entry.get("message") or {}
                if message.get("model") != "<synthetic>":  # Claude Code's own words, such as an API error
                    model = message.get("model") or model
                last_time = entry.get("timestamp") or last_time
                last_line = _last_line(message.get("content") or []) or last_line
    except OSError:
        return None
    if not user_entries:
        return None
    return {
        "id": os.path.basename(file).removesuffix(".jsonl"),
        "agent": agent,
        "model": model,
        "last_time_et": _in_eastern(last_time),
        "last_line": last_line,
        "transcript": file,
    }


def _entries(file: str) -> Iterator[dict]:
    with open(file, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue  # the line being written right now


def _last_line(content: list) -> str:
    texts = [c.get("text", "").strip() for c in content if isinstance(c, dict) and c.get("type") == "text"]
    return next((text.split("\n")[-1][:200] for text in reversed(texts) if text), "")


def _in_eastern(timestamp: str) -> str:
    if not timestamp:
        return ""
    try:
        return short_time(datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return timestamp
