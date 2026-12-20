#!/usr/bin/env python3
"""Save what claude printed in a rehearsal, without its login token.

usage: transcript.py <out dir> <home>     (CLAUDE_CODE_OAUTH_TOKEN in the environment)

<out dir>/transcript.raw (claude's stream) becomes transcript.jsonl, the same lines with the token as *** and the
home's path as ~, and transcript.txt, a readable version. claude-stderr.txt is cleaned in place.
"""

import json
import os
import sys
from pathlib import Path

COMMAND_LENGTH = 600
RESULT_LENGTH = 1500


def cut(text, length):
    text = text.strip()
    if len(text) <= length:
        return text
    return f"{text[:length]}\n   ... ({len(text) - length} more characters)"


def blocks(message):
    content = message.get("message", {}).get("content", [])
    return content if isinstance(content, list) else []


def said(block):
    """What claude wrote or ran, or None for a block of another kind."""
    if block.get("type") == "text" and block.get("text", "").strip():
        return "CLAUDE: " + block["text"].strip()
    if block.get("type") == "tool_use":
        given = block.get("input", {})
        what = given.get("command") or given.get("url") or given.get("file_path") or json.dumps(given)
        return f"  RUNS {block.get('name')}: {cut(str(what), COMMAND_LENGTH)}"
    return None


def got(block):
    """What a tool answered, or None for a block of another kind."""
    if block.get("type") != "tool_result":
        return None
    content = block.get("content")
    if isinstance(content, list):
        content = "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return "  GOT: " + cut(str(content or ""), RESULT_LENGTH).replace("\n", "\n       ")


def readable(stream):
    for line in stream.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            yield "NOT JSON: " + cut(line, COMMAND_LENGTH)
            continue
        kind = message.get("type")
        if kind == "result":
            cost = message.get("total_cost_usd") or 0
            yield f"END: {message.get('subtype')}, {message.get('num_turns')} turns, ${cost:.2f}"
        elif kind in {"assistant", "user"}:
            describe = said if kind == "assistant" else got
            yield from filter(None, map(describe, blocks(message)))


def main(out, home):
    token = os.environ["CLAUDE_CODE_OAUTH_TOKEN"]

    def cleaned(path):
        return path.read_text(encoding="utf-8", errors="replace").replace(token, "***").replace(home, "~")

    raw, errors = Path(out, "transcript.raw"), Path(out, "claude-stderr.txt")
    stream = cleaned(raw)
    Path(out, "transcript.jsonl").write_text(stream, encoding="utf-8")
    Path(out, "transcript.txt").write_text("\n".join(readable(stream)) + "\n", encoding="utf-8")
    raw.unlink()
    errors.write_text(cleaned(errors), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
