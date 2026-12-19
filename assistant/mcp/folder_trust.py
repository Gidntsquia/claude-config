"""Claude Code's folder trust: marking a project folder as trusted before its first session."""

import json
import os
import re
import tempfile

from settings import CLAUDE_JSON

TRUSTED = "hasTrustDialogAccepted"
HOOKS_TRUSTED = "hasTrustDialogHooksAccepted"  # newer versions ask about the folder's hooks as well


def pretrust(path: str) -> dict:
    """mark the folder as trusted in .claude.json: {pretrusted, keys: those written, note: why nothing was}"""
    if os.environ.get("ASSISTANT_PRETRUST", "1") == "0":
        return _untouched("ASSISTANT_PRETRUST=0")
    try:
        with open(CLAUDE_JSON, encoding="utf-8") as f:
            raw = f.read()
    except OSError:
        raw = ""
    if not raw:
        return _untouched(f"{CLAUDE_JSON} missing or unreadable")
    data = json.loads(raw)
    if json.loads(json.dumps(data)) != data:
        return _untouched("round-trip check failed; file left alone")
    projects = data.setdefault("projects", {})
    asks_about_hooks = any(isinstance(entry, dict) and HOOKS_TRUSTED in entry for entry in projects.values())
    wanted = [TRUSTED, HOOKS_TRUSTED] if asks_about_hooks else [TRUSTED]
    entry = projects.setdefault(path, {})
    missing = [key for key in wanted if entry.get(key) is not True]
    if not missing:
        return {"pretrusted": True, "keys": [], "note": "already trusted"}
    entry.update(dict.fromkeys(missing, True))
    _replace_file(_in_the_style_of(raw, data))
    return {"pretrusted": True, "keys": missing, "note": ""}


def _untouched(note: str) -> dict:
    return {"pretrusted": False, "keys": [], "note": note}


def _in_the_style_of(raw: str, data: dict) -> str:
    """the JSON text indented, and ended, as the file was"""
    indent = 2 if re.match(r"\{\n {2}\S", raw) else None
    return json.dumps(data, indent=indent, ensure_ascii=False) + ("\n" if raw.endswith("\n") else "")


def _replace_file(text: str) -> None:
    """in one step: a running Claude Code reads this file at any moment"""
    handle, scratch = tempfile.mkstemp(prefix=".claude.json.", dir=os.path.dirname(CLAUDE_JSON) or ".")
    with os.fdopen(handle, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(scratch, os.stat(CLAUDE_JSON).st_mode & 0o777)
    os.replace(scratch, CLAUDE_JSON)
