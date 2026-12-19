"""Where things are (folders, files, programs, each with its environment variable) and run-agent's modules."""

import json
import logging
import os
import shutil
import subprocess
import sys

log = logging.getLogger("assistant")


def native(path: str, windows: bool = os.name == "nt") -> str:
    """a path a Windows program can open: on Windows a `/c/...` or `/tmp/...` value (the form Git Bash writes) that is
    no folder as it stands goes through `cygpath -m` when cygpath is on PATH; anything else comes back unchanged"""
    if windows and path.startswith("/") and not os.path.isdir(path) and shutil.which("cygpath"):
        try:
            out = subprocess.run(
                ["cygpath", "-m", path], check=False, capture_output=True, text=True, timeout=10
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            out = ""
        return out or path
    return path


def slashed(path: str, windows: bool = os.name == "nt") -> str:
    """on Windows the path with forward slashes, the form `cygpath -m` gives and install.sh writes: Windows
    programs and Git Bash both open it, and it reads the same in both. Elsewhere unchanged."""
    return path.replace("\\", "/") if windows else path


def _home() -> str:
    """$HOME when it is a folder, else `~`: under Git Bash Windows Python's `~` is USERPROFILE, another folder"""
    home = native(os.environ.get("HOME") or "")
    return home if os.path.isdir(home) else os.path.expanduser("~")


HOME = _home()
RA_SCRIPTS = os.path.join(HOME, ".claude", "skills", "run-agent", "scripts")
# run-agent's modules are found through the home this server was given (a test's, or the real one), so they come after it
sys.path.insert(0, RA_SCRIPTS)
import caller as run_agent_caller  # noqa: E402,F401
import calls as run_agent_calls  # noqa: E402,F401
import clock as run_agent_clock  # noqa: E402,F401
import jobs as run_agent_jobs  # noqa: E402,F401
import proc as run_agent_proc  # noqa: E402,F401
import usage_window as run_agent_usage  # noqa: E402,F401

PET_HOME = os.environ.get("ASSISTANT_HOME") or HOME


def _files_root() -> str:
    """the projects root: $ASSISTANT_FILES, else `projects` in ~/.claude/claude-config.json (written by install.sh),
    else ~/files"""
    if os.environ.get("ASSISTANT_FILES"):
        return os.environ["ASSISTANT_FILES"]
    try:
        with open(os.path.join(HOME, ".claude", "claude-config.json"), encoding="utf-8") as f:
            configured = json.load(f).get("projects")
    except (OSError, ValueError, AttributeError):
        configured = None  # no config file, or one that holds no object
    if isinstance(configured, str) and configured.strip():
        folder = configured.strip()
        folder = native(HOME + folder[1:] if folder.startswith("~") else folder)
        if os.path.isdir(folder):
            return slashed(folder)
        log.warning("`projects` in claude-config.json names no folder (%s); using ~/files", configured)
    return slashed(os.path.join(HOME, "files"))


FILES = _files_root()
CLAUDE_JSON = os.environ.get("ASSISTANT_CLAUDE_JSON") or os.path.join(
    os.environ.get("CLAUDE_CONFIG_DIR") or HOME, ".claude.json"
)
LOG_TSV = os.environ.get("ASSISTANT_LOG") or os.path.join(HOME, ".cache", "assistant-agent", "launches.tsv")
TOOLS = os.path.join(HOME, ".claude", "local-tools")
# the WSL window tools; tests name stand-ins for them
WIN_SH = os.environ.get("ASSISTANT_WIN_SH") or os.path.join(TOOLS, "win.sh")
GAME_GUARD = os.environ.get("ASSISTANT_GAME_GUARD") or os.path.join(TOOLS, "game-guard.sh")
WT_EXE = os.environ.get("ASSISTANT_WT") or ""  # '' = wt.exe on PATH (WSL)
WT_PROFILE = os.environ.get("ASSISTANT_WT_PROFILE") or os.environ.get("TERM_OPEN_PROFILE") or "Ubuntu"
WT_WAIT = float(os.environ.get("ASSISTANT_WT_WAIT") or 15)  # seconds to wait for the new terminal to attach / show up
PROJECTS = os.environ.get("ASSISTANT_PROJECTS") or os.path.join(HOME, ".claude", "projects")  # Claude Code transcripts
PETS = {  # one of each across every tmux session, with the names of its window's four quarters
    "squid": ("squid", "kelp", "coral", "oyster"),
    "cat": ("cat", "yarn", "lazer", "catnip"),
    "dog": ("dog", "bone", "fetch", "kennel"),
    "capybara": ("capybara", "melon", "mud", "yuzu"),
}
STATES = ("running", "done", "idle", "waiting", "trust", "error", "idle-bash", "pet", "other")


def flag_value(argv: list[str], *names: str) -> str:
    for i, a in enumerate(argv):
        if a in names and i + 1 < len(argv):
            return argv[i + 1]
        for n in names:
            if a.startswith(n + "="):
                return a.split("=", 1)[1]
    return ""
