#!/usr/bin/env python3
"""trust.py <dir>: mark <dir> trusted in Claude Code's config, so that a session started there does not wait at the
"Quick safety check" in a pane nobody is watching.

The mark is projects["<folder>"].hasTrustDialogAccepted in $CLAUDE_CONFIG_DIR/.claude.json, else ~/.claude.json. Claude
Code looks it up by the folder's git root with links resolved. Claude Code writes that file too, without a lock, so the
file is replaced by a rename with this one key added, read back, and written once more when the key is gone.

Exit 0 trusted, 1 not saved (`trust not saved: <folder>` on stderr), 2 refused. Callers start the session either way,
and read their own answer from stdout, where this prints nothing.
"""

import fcntl
import json
import os
import pwd
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import startdir


def config_path():
    """The config file, links resolved: the rename replaces the file a link points at, never the link itself."""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~")
    return os.path.realpath(os.path.join(home, ".claude.json"))


def project_key(d):
    """<d>'s git root, else <d>, also when that root is ~/files or above; links resolved."""
    top = startdir.git_root(d)
    return os.path.realpath(top if top and not startdir.banned(top) else d)


def load(path):
    """(text, parsed dict); (None, None) when the file is missing, unreadable or not a JSON object."""
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        data = json.loads(raw)
    except (OSError, ValueError):
        return None, None
    if not isinstance(data, dict) or not isinstance(data.get("projects", {}), dict):
        return None, None
    return raw, data


def trusted(data, key):
    entry = (data or {}).get("projects", {}).get(key)
    return isinstance(entry, dict) and entry.get("hasTrustDialogAccepted") is True


def dump(data, raw):
    """<data> as JSON, spaced like <raw>, the text it was read from."""
    indent = 2 if re.match(r"\{\n {2}\S", raw) else None
    out = json.dumps(data, indent=indent, ensure_ascii=False)
    try:
        out.encode("utf-8")
    except UnicodeEncodeError:  # a lone surrogate, escaped in the file: keep it escaped
        out = json.dumps(data, indent=indent)
    return out + "\n" if raw.endswith("\n") else out


def replace(path, text):
    """Write <text> beside <path>, then rename it over <path>, so no reader ever sees half a file."""
    fd, tmp = tempfile.mkstemp(prefix=".claude.json.", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777)
        os.replace(tmp, path)
    except OSError:
        os.unlink(tmp)
        raise


def write(path, key):
    """Add the mark, unless another writer has done so meanwhile; False when the file cannot be read or written."""
    raw, data = load(path)
    if data is None:
        return False
    if trusted(data, key):
        return True
    entry = data.setdefault("projects", {}).setdefault(key, {})
    if not isinstance(entry, dict):
        return False
    entry["hasTrustDialogAccepted"] = True
    try:
        replace(path, dump(data, raw))
    except OSError as e:
        print(f"trust.py: {e}", file=sys.stderr)
        return False
    return True


def lock():
    """An exclusive lock run-agent's own writers take turns on; None where it cannot be had."""
    home = os.environ.get("RUN_AGENT_HOME") or os.path.expanduser("~/.claude/run-agent")
    try:
        os.makedirs(home, exist_ok=True)
        f = open(os.path.join(home, "trust.lock"), "a", encoding="utf-8")  # noqa: SIM115 (open as long as it is held)
        fcntl.flock(f, fcntl.LOCK_EX)
    except OSError as e:
        print(f"trust.py: no lock: {e}", file=sys.stderr)
        return None
    return f


def save(path, key):
    """Add the mark and read it back, twice at most."""
    held = lock()
    try:
        return any(write(path, key) and trusted(load(path)[1], key) for _ in range(2))
    finally:
        if held:
            held.close()


def main(argv):
    if len(argv) != 1 or not argv[0]:
        print("usage: trust.py <dir>", file=sys.stderr)
        return 2
    d = os.path.abspath(os.path.expanduser(argv[0]))
    path = config_path()
    if os.environ.get("RUN_AGENT_TEST") == "1":
        real = os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".claude.json")
        if os.path.realpath(path) == os.path.realpath(real):
            print(f"test mode: refusing the real {path}", file=sys.stderr)
            return 2
    if not os.path.isdir(d):
        print(f"trust not saved: {d}", file=sys.stderr)
        return 1
    key = project_key(d)
    _, data = load(path)
    if data is None:
        print(f"trust not saved: {key}", file=sys.stderr)
        return 1
    if trusted(data, key):
        return 0
    if save(path, key):
        return 0
    print(f"trust not saved: {key}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
