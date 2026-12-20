#!/usr/bin/env python3
"""The JSON work of install.sh. Standard library only; install/*.sh are its only callers.

usage: config.py saved <claude-config.json>                      print key=value per saved choice
       config.py save <claude-config.json> <key> <value>...      write the choices (an empty itermDefault is left out)
       config.py has <json file> <key>                           exit 0 when the file has that top-level key
       config.py settings <file> <installed> <repo> <native repo> <os>
                                                                 rewrite <file>, a copy of the repo's settings, for this clone
       config.py check <installed> <repo> <native repo> <os>     print one line per thing `install.sh --check` asks
       config.py mcp <~/.claude.json> <server.py>                print ours, other or none
       config.py copies <~/.claude> unedited|record [<path>...]  the copies made on a Windows without links
"""

import functools
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HOOK_TIMEOUT_S = 60
NOT_COPIED = {"__pycache__", ".DS_Store"}
EVERY_COPY_IS_EDITED = "every copied file counts as edited and stays"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def read_or_empty(path, loss):
    """The file's JSON, or {} when there is no file; a broken file is named on stderr with what is lost by it."""
    try:
        return read_json(path)
    except FileNotFoundError:
        return {}
    except ValueError as error:
        print(f"install.sh: {path} is not valid JSON ({error}); {loss}", file=sys.stderr)
        return {}


def write_json(path, data, **how):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, **how) + "\n", encoding="utf-8")


# --- the saved choices ---


def print_saved(path):
    for key, value in read_or_empty(path, "the choices in it are not reused").items():
        if isinstance(value, bool):
            value = str(value).lower()
        print(f"{key}={'' if value is None else value}")


def save(path, *pairs):
    choices = dict(zip(pairs[::2], pairs[1::2]))
    for key in ("terminal", "defaultProfile"):
        choices[key] = choices[key] == "true"
    if not choices["itermDefault"]:
        del choices["itermDefault"]
    write_json(path, choices, indent=2)


def has_key(path, key):
    try:
        return 0 if key in read_json(path) else 1
    except ValueError:
        return 1  # the merge and --check name a broken settings.json


# --- settings.json ---


def is_stale(path):
    """Whether this is an absolute path to nothing: the installer wrote it for a clone that has moved or is gone."""
    path = os.path.expanduser(path)
    return os.path.isabs(path) and not os.path.exists(path)


def plugin_dirs(settings, separator):
    value = settings.get("env", {}).get("CLAUDE_CODE_PLUGIN_DIRS") or ""
    return [folder for folder in value.split(separator) if folder.strip()]


def with_mods(dirs, mods):
    """The plugin folders without doubles and without a mod's folder in this clone's old place, then the mods."""
    names = {mod.rsplit("/", 1)[1] for mod in mods}
    kept = []
    for folder in [*dirs, *mods]:
        parts = folder.replace("\\", "/").rstrip("/").rsplit("/", 2)
        is_mod = len(parts) == 3 and parts[1] == "mods" and parts[2] in names
        if folder in kept or (is_mod and folder not in mods and is_stale(folder)):
            continue
        kept.append(folder)
    return kept


def allow_rules(rules, repo):
    """The allow rules with the repo's `~/files/claude-config` as this clone's path, without doubles or old clones.

    Claude Code matches a Bash rule on the literal command text, so a `~` rule never matches the absolute path an
    agent types. The committed settings.json keeps the `~` form: no personal path belongs in the repo.
    """
    kept = []
    for rule in rules:
        for start in ("Bash(", "Bash(bash "):
            if rule.startswith(f"{start}~/files/claude-config/"):
                rule = rule.replace("~/files/claude-config", repo, 1)
        run_agent = re.match(r"Bash\((?:bash )?(.+)/skills/run-agent/scripts/(?:run-agent\.sh )?\*\)$", rule)
        if run_agent and run_agent.group(1) not in {repo, "~/.claude"} and is_stale(run_agent.group(1)):
            continue
        if rule not in kept:
            kept.append(rule)
    return kept


def for_this_clone(settings, installed, repo, native_repo, system):
    """The settings with this clone's path in the run-agent rules and its mods among the plugin folders."""
    separator = ";" if system == "windows" else ":"
    manifests = Path(repo).glob("mods/*/.claude-plugin/plugin.json")
    mods = [f"{native_repo.rstrip('/')}/mods/{name}" for name in sorted(path.parts[-3] for path in manifests)]
    shell = {"env": {"CLAUDE_CODE_PLUGIN_DIRS": os.environ.get("CLAUDE_CODE_PLUGIN_DIRS")}}
    dirs = [folder for source in (settings, installed, shell) for folder in plugin_dirs(source, separator)]
    dirs = with_mods(dirs, mods)
    if dirs:
        settings.setdefault("env", {})["CLAUDE_CODE_PLUGIN_DIRS"] = separator.join(dirs)
    permissions = settings.setdefault("permissions", {})
    permissions["allow"] = allow_rules(permissions.get("allow", []), repo)
    return settings


def rewrite_settings(path, installed_path, repo, native_repo, system):
    installed = read_or_empty(installed_path, "the plugin folders in it are not kept")
    write_json(path, for_this_clone(read_json(path), installed, repo, native_repo, system), indent=2)


def has_run_agent_hook(settings):
    for entry in settings.get("hooks", {}).get("UserPromptExpansion", []):
        if entry.get("matcher") != "run-agent":
            continue
        for hook in entry.get("hooks", []):
            command = hook.get("command", "")
            if "run-agent.sh" in command and "--hook" in command and int(hook.get("timeout", 0)) >= HOOK_TIMEOUT_S:
                return True
    return False


def check_settings(path, repo, native_repo, system):
    """Print `broken <reason>`, or a line for each thing that is there: json, mod, hook, rule <rule>, generated."""
    try:
        settings = read_json(path)
    except OSError as error:
        print(f"broken {error.strerror}")
        return
    except ValueError as error:
        print(f"broken {error}")
        return
    print("json")
    mod = f"{native_repo}/mods/defer-artifact"
    separator = ";" if system == "windows" else ":"
    if mod in plugin_dirs(settings, separator) and os.path.isfile(f"{mod}/.claude-plugin/plugin.json"):
        print("mod")
    if has_run_agent_hook(settings):
        print("hook")
    for rule in settings.get("permissions", {}).get("allow", []):
        print(f"rule {rule}")
    if settings == for_this_clone(read_json(f"{repo}/settings.json"), settings, repo, native_repo, system):
        print("generated")


# --- run-agent's MCP server ---


def mcp_state(path, server):
    """Whether the user-scope run-agent server starts this clone's server.py."""
    registered = (
        read_or_empty(path, "run-agent's server is taken as not registered").get("mcpServers", {}).get("run-agent")
    )
    if registered is None:
        return "none"
    command = registered.get("command") or ""
    return "ours" if command and os.path.realpath(os.path.expanduser(command)) == os.path.realpath(server) else "other"


# --- the copies made on Windows ---
# claude-config.copies holds a hash for every file the installer copied. A copy whose files all still match was not
# edited, so a later run may replace it with the repo's newer one.


def files_under(path):
    if os.path.isfile(path):
        yield path
    for folder, folders, names in os.walk(path):
        folders[:] = [name for name in folders if name not in NOT_COPIED]
        for name in names:
            if name not in NOT_COPIED:
                yield os.path.join(folder, name)


@functools.cache
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def record_copies(claude_dir, *tops):
    store = os.path.join(claude_dir, "claude-config.copies")
    hashes = read_or_empty(store, EVERY_COPY_IS_EDITED)
    for top in map(os.path.abspath, tops):
        hashes = {path: value for path, value in hashes.items() if path != top and not path.startswith(top + os.sep)}
        hashes.update((path, digest(path)) for path in files_under(top))
    write_json(store, hashes, indent=0, sort_keys=True)


def print_unedited(claude_dir):
    """Every copied file, and every folder above one, whose files all are as they were copied."""
    root = os.path.abspath(claude_dir)
    hashes = read_or_empty(os.path.join(claude_dir, "claude-config.copies"), EVERY_COPY_IS_EDITED)
    tops = set()
    for path in hashes:
        while path.startswith(root + os.sep):
            tops.add(path)
            path = os.path.dirname(path)
    for top in sorted(tops):
        found = list(files_under(top))
        if found and all(hashes.get(path) == digest(path) for path in found):
            print(os.path.relpath(top, root).replace(os.sep, "/"))


def copies(claude_dir, mode, *paths):
    if mode == "record":
        record_copies(claude_dir, *paths)
    else:
        print_unedited(claude_dir)


COMMANDS = {
    "saved": print_saved,
    "save": save,
    "has": has_key,
    "settings": rewrite_settings,
    "check": check_settings,
    "mcp": lambda path, server: print(mcp_state(path, server)),
    "copies": copies,
}


def main(argv):
    # LF on Windows too: the shell reads these lines
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if not argv or argv[0] not in COMMANDS:
        sys.exit(__doc__)
    return COMMANDS[argv[0]](*argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
