"""Read Claude Code's transcripts (one .jsonl file per session) into token counts per session."""

import json
import sys
from datetime import datetime
from pathlib import Path

from pricing import new_counts, price_tier


def _prompt_text(message):
    content = message.get("content")
    if isinstance(content, list):
        texts = (b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
        content = " ".join(texts)
    return content.strip() if isinstance(content, str) else ""


def _first_prompt(record, message):
    """The user's own words of this record, cut to 200 characters, or "" when it holds none."""
    if record.get("type") != "user" or record.get("isMeta") or message.get("role") != "user":
        return ""
    text = _prompt_text(message)
    return "" if text.startswith("<") else " ".join(text.split())[:200]


def _local_time(timestamp):
    """A record's timestamp as naive local time, or None when there is none that can be read."""
    if not timestamp:
        return None
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
    except ValueError:
        return None


def _token_counts(usage):
    cache_writes = usage.get("cache_creation") or {}
    # older records have only the sum of the cache writes, which were all 5-minute ones
    undivided = 0 if cache_writes else usage.get("cache_creation_input_tokens", 0)
    return {
        "input": usage.get("input_tokens", 0),
        "output": usage.get("output_tokens", 0),
        "cache_read": usage.get("cache_read_input_tokens", 0),
        "cache_5m": cache_writes.get("ephemeral_5m_input_tokens", undivided),
        "cache_1h": cache_writes.get("ephemeral_1h_input_tokens", 0),
    }


def _records(jsonl: Path):
    try:
        lines = jsonl.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError as e:
        print(f"warning: transcript left out: {e}", file=sys.stderr)
        return
    for line in lines:
        if not line.strip():
            continue
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue  # the last line of a session that is being written right now


class _Requests:
    """The requests counted so far. One request has a record per block of its reply, each with the same prompt and
    the output up to then, so a later record adds only its extra output."""

    def __init__(self):
        self.counted = {}  # (message id, model) -> (price tier, output tokens)

    def uncounted(self, message_id, model, counts):
        """(price tier, the part of `counts` that was not counted yet)"""
        key = (message_id, model)
        if message_id and key in self.counted:
            tier, output = self.counted[key]
            if counts["output"] <= output:
                return tier, {}
            new = {"output": counts["output"] - output}
        else:
            tier = price_tier(model, counts)
            new = counts
        self.counted[key] = (tier, counts["output"])
        return tier, new


def _add_record(session, record, requests, window_start, window_end):
    message = record.get("message") or {}
    time = _local_time(record.get("timestamp"))
    if time and (time < window_start or (window_end and time >= window_end)):
        return
    if time and (session["start"] is None or time.isoformat() < session["start"]):
        session["start"] = time.isoformat(timespec="minutes")
    session["prompt"] = session["prompt"] or _first_prompt(record, message)
    usage = message.get("usage")
    model = message.get("model", "unknown")
    # "<synthetic>" is Claude Code's own placeholder message (errors, interrupts): no tokens.
    if not usage or model == "<synthetic>":
        return
    tier, new = requests.uncounted(message.get("id") or record.get("uuid"), model, _token_counts(usage))
    if not new:
        return
    effort = session["usage"].setdefault(tier, {}).setdefault(record.get("effort") or "", new_counts())
    day = session["days"].setdefault(time.date().isoformat() if time else "", {}).setdefault(tier, new_counts())
    for kind, count in new.items():
        effort[kind] += count
        day[kind] += count


def scan_project_dir(dir_path: Path, window_start: datetime, window_end, sessions):
    """Fill sessions[session_id] = {start, prompt, usage: {model: {effort: counts}},
    days: {YYYY-MM-DD: {model: counts}}} for one Claude-project jsonl directory.
    prompt = first real user message in the window; effort is "" when the record has none.
    `days` splits the same usage by local calendar day of each record's timestamp."""
    requests = _Requests()
    for jsonl in dir_path.rglob("*.jsonl"):
        # Subagent transcripts (<session>/subagents/agent-*.jsonl) count toward their parent session.
        session_id = jsonl.parent.parent.name if jsonl.parent.name == "subagents" else jsonl.stem
        session = sessions.setdefault(session_id, {"start": None, "prompt": "", "usage": {}, "days": {}})
        for record in _records(jsonl):
            _add_record(session, record, requests, window_start, window_end)
