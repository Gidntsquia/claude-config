#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///
"""trust.py <dir>: mark <dir> trusted in Claude Code's config before run-agent starts a session there, so the
"Quick safety check" trust dialog never waits for a key in a pane nobody is watching. Stdlib only.

The key is projects["<folder>"].hasTrustDialogAccepted in $CLAUDE_CONFIG_DIR/.claude.json, else ~/.claude.json;
<folder> is <dir>'s git root, or <dir> itself outside a repo or when that root is ~/files or above (startdir.py:
never a trust key); links resolved, as Claude Code sees its cwd.
- Already true: the file is not touched.
- Otherwise the whole file is rewritten with that one key added (every other key kept, same indent): written to a
  temp file beside it, then renamed over it. A config that is a link is written at the link's target, so the link
  stays. The key is read back; if it is gone (another writer renamed over it) it is written once more; if still
  gone: `trust not saved: <folder>` on stderr.
- Missing file, invalid JSON, or a missing <dir>: nothing is written, `trust not saved: <folder>` on stderr.
Prints nothing on stdout (callers capture stdout: open_target's pane id). Exit 0 trusted, 1 not saved; callers
start the session either way. Writers from run-agent take turns on <RUN_AGENT_HOME>/trust.lock.
Test mode (RUN_AGENT_TEST=1): refuses the config of the real home (exit 2, nothing written).
"""
import json
import os
import pwd
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import startdir  # noqa: E402  (the start-folder rule: ~/files and above are never a trust key)


def config_path():
    """the config file, links resolved: the rename replaces the file a link points at, never the link itself"""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~")
    return os.path.realpath(os.path.join(home, ".claude.json"))


def project_key(d):
    """<d>'s git root, else <d> (also when the root is ~/files or above: startdir.banned); links resolved"""
    try:
        r = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        top = r.stdout.strip() if r.returncode == 0 else ""
    except OSError:
        top = ""
    if top and startdir.banned(top):
        top = ""
    return os.path.realpath(top or d)


def load(path):
    """(raw text, parsed dict), or (None, None) when the file is missing, unreadable or not a JSON object"""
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


def write(path, key):
    """one read-modify-rename; False when the file cannot be read as before or the write fails"""
    raw, data = load(path)
    if data is None:
        return False
    if trusted(data, key):  # another writer saved it meanwhile
        return True
    entry = data.setdefault("projects", {}).setdefault(key, {})
    if not isinstance(entry, dict):
        return False
    entry["hasTrustDialogAccepted"] = True
    indent = 2 if re.match(r"\{\n {2}\S", raw) else None
    try:
        out = json.dumps(data, indent=indent, ensure_ascii=False)
        out.encode("utf-8")
    except UnicodeEncodeError:  # a lone surrogate escaped in the file: keep it escaped
        out = json.dumps(data, indent=indent)
    if raw.endswith("\n"):
        out += "\n"
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix=".claude.json.", suffix=".tmp", dir=os.path.dirname(path) or ".")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(out)
            f.flush()
            os.fsync(f.fileno())
        try:
            os.chmod(tmp, os.stat(path).st_mode & 0o777)
        except OSError:
            pass
        os.replace(tmp, path)
        tmp = None
    except OSError:
        return False
    finally:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return True


def lock():
    """an exclusive lock shared by run-agent's trust writers; None when it cannot be had"""
    try:
        import fcntl
        d = os.environ.get("RUN_AGENT_HOME") or os.path.expanduser("~/.claude/run-agent")
        os.makedirs(d, exist_ok=True)
        f = open(os.path.join(d, "trust.lock"), "a", encoding="utf-8")
        fcntl.flock(f, fcntl.LOCK_EX)
        return f
    except (OSError, ImportError):
        return None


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
    held = lock()
    try:
        for _ in range(2):  # the write, then once more if the read-back misses the key
            if not write(path, key):
                break
            if trusted(load(path)[1], key):
                return 0
    finally:
        if held:
            held.close()
    print(f"trust not saved: {key}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
