"""Every tmux command: listing and reading panes, and typing into one."""

import os
import re
import subprocess
import tempfile
import time

from menus import PROMPT, is_judgement
from processes import ProcessTable
from screen import classify
from settings import run_agent_launch

PANE_FORMAT = {
    "session": "session_name",
    "window": "window_index",
    "index": "pane_index",
    "id": "pane_id",
    "cwd": "pane_current_path",
    "pane_pid": "pane_pid",
    "tty": "pane_tty",
    "title": "pane_title",
    "dead": "pane_dead",
    "command": "pane_current_command",
    "top": "pane_top",
    "left": "pane_left",
    "name": "@name",
    "win_w": "window_width",
    "win_h": "window_height",
    "width": "pane_width",
    "height": "pane_height",
    "win_id": "window_id",
    "attached": "session_attached",
}
NUMBERS = ("window", "index", "top", "left", "win_w", "win_h", "width", "height")
TITLE = re.compile(r"^\s*\S*\s*(\w[\w-]*):\s.*\((\w[\w.-]*)\)\s*$")  # "✳ worker: project (sonnet)"


def claude_env() -> dict:
    """our environment, with the parent claude's TMUX/TMUX_PANE when ours lack them (agent-scoped MCP inherits them)"""
    env = dict(os.environ)
    if not env.get("TMUX"):
        parent = run_agent_launch.claude_environ()
        env.update({k: parent[k] for k in ("TMUX", "TMUX_PANE") if parent.get(k)})
    return env


def tmux_command() -> list[str]:
    socket = (claude_env().get("TMUX") or "").split(",")[0]
    return ["tmux", "-S", socket] if socket else ["tmux"]


def tm(*args: str) -> str:
    r = subprocess.run([*tmux_command(), *args], check=False, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"tmux {' '.join(args[:2])} failed: {r.stderr.strip() or 'no tmux server'}")
    return r.stdout.rstrip("\n")


def in_tmux() -> bool:
    if not claude_env().get("TMUX"):
        return False
    answer = subprocess.run([*tmux_command(), "display", "-p", "ok"], check=False, capture_output=True)
    return answer.returncode == 0


def canonical_session(session: str) -> str:
    """the session a name stands for: a grouped session (`new-session -t 1` makes "1-2") shows the same windows as
    its first session, and every pane is listed under that first one"""
    if not session:
        return session
    first_of_group: dict[str, str] = {}
    for line in tm("list-sessions", "-F", "#{session_name}\t#{session_group}").split("\n"):
        name, _, group = line.partition("\t")
        if group:
            first_of_group.setdefault(group, name)
        if name == session:
            return first_of_group.get(group, session)
    return session


def my_session() -> str:
    pane = claude_env().get("TMUX_PANE", "")
    try:
        session = tm("display", "-p", *(["-t", pane] if pane else []), "#{session_name}")
    except RuntimeError:
        session = tm("list-sessions", "-F", "#{session_name}").split("\n")[0]
    return canonical_session(session)


def self_pane() -> str:
    """the pane the assistant itself runs in (ASSISTANT_SELF_PANE overrides TMUX_PANE); '' when unknown"""
    return os.environ.get("ASSISTANT_SELF_PANE") or claude_env().get("TMUX_PANE", "")


def attached_sessions() -> dict[str, bool]:
    """{session: a terminal shows it}; a grouped session counts as its first one, shown through either name"""
    attached: dict[str, bool] = {}
    for row in pane_rows():
        attached[row["session"]] = attached.get(row["session"], False) or row["attached"]
    return attached


def _pane_row(line: str) -> dict:
    row: dict = dict(zip(PANE_FORMAT, line.split("\t"), strict=True))
    row.update({k: int(row[k]) for k in NUMBERS})
    row["pane"] = f"{row['session']}:{row['window']}.{row['index']}"
    row["dead"] = row["dead"] == "1"
    row["win_id"] = int(row["win_id"].lstrip("@") or 0)
    row["attached"] = row["attached"] not in ("", "0")
    return row


def pane_rows(session: str = "") -> list[dict]:
    """every pane, or those of one session. A grouped session lists the same panes again under its own name: each
    pane id is kept once, under its first session, so retile and launch never read the copy as a second agent."""
    try:
        listing = tm("list-panes", "-a", "-F", "\t".join(f"#{{{name}}}" for name in PANE_FORMAT.values()))
    except RuntimeError:
        if not tm("list-sessions", "-F", "#{session_name}").strip():
            return []
        raise
    rows: dict[str, dict] = {}
    shown_windows = set()
    for row in map(_pane_row, filter(str.strip, listing.split("\n"))):
        rows.setdefault(row["id"], row)
        if row["attached"]:
            shown_windows.add(row["win_id"])
    for row in rows.values():
        row["attached"] = row["win_id"] in shown_windows
    # not `list-panes -t =1`: on a session named "1" tmux resolved that to another session
    wanted = canonical_session(session)
    return [row for row in rows.values() if not wanted or row["session"] == wanted]


def pane_by_id(pane_id: str) -> dict | None:
    return next((r for r in pane_rows() if pane_id in (r["id"], r["pane"])), None)


def pane_alive(pane_id: str) -> bool:
    return any(r["id"] == pane_id for r in pane_rows())


def address(pane_id: str) -> str:
    """session:window.pane"""
    return tm("display", "-p", "-t", pane_id, "#{session_name}:#{window_index}.#{pane_index}")


def window_index(pane_id: str) -> int:
    return int(tm("display", "-p", "-t", pane_id, "#{window_index}"))


def window_number(win_id: int) -> int | None:
    """its number now, None when the window is gone: with `renumber-windows on` a window that ends gives its number to
    the next one"""
    return next((row["window"] for row in pane_rows() if row["win_id"] == win_id), None)


def last_pane_id(session: str, window: int) -> str:
    rows = [r for r in pane_rows(session) if r["window"] == window]
    return max(rows, key=lambda r: r["index"])["id"]


def inspect_panes(session: str = "", lines: int = 120) -> list[dict]:
    """every open pane, or those of one session; a pane that closes while they are read is left out"""
    processes = ProcessTable()
    read = (_inspect_if_open(row, lines, processes) for row in pane_rows(session))
    return [pane for pane in read if pane]


def _inspect_if_open(row: dict, lines: int, processes: ProcessTable | None = None) -> dict | None:
    try:
        return inspect_pane(row, lines, processes)
    except RuntimeError:
        if pane_alive(row["id"]):
            raise
        return None


def inspect_pane(row: dict, lines: int = 120, processes: ProcessTable | None = None) -> dict:
    """the row with what its last `lines` lines of text and its processes say: state, agent, model, menu, …"""
    text = tm("capture-pane", "-e", "-p", "-J", "-t", row["id"], "-S", f"-{lines}")
    tree = (processes or ProcessTable()).tree(row["pane_pid"]) if row["pane_pid"] else []
    info = classify(text, tree)
    if row["dead"]:
        info["state"], info["process"] = "other", "dead"
    if info["state"] in ("idle-bash", "other"):
        info["process"] = info["process"] or row["command"]
    title = TITLE.match(row["title"])
    if info["process"] == "claude" and title:
        info["agent"] = info["agent"] or title.group(1)
        info["model"] = info["model"] or title.group(2)
    if info["state"] == "waiting":
        info["judgement"] = is_judgement(info["question_kind"], info["question"], info["options"], info["agent"])
    pids = {str(row["pane_pid"])} | {pid for pid, _, _ in tree}
    return {**row, **info, "_pids": pids, "state_source": "screen", "waiting_for": ""}


def visible_text(pane_id: str) -> str:
    return tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60")


def press(pane_id: str, *keys: str) -> None:
    """one tmux key name after another (Enter, Escape, C-u, Down), with time for the program to take each"""
    for key in keys:
        tm("send-keys", "-t", pane_id, key)
        time.sleep(0.15)


def type_line(pane_id: str, line: str) -> None:
    """type one line and press Enter as its own key: Claude Code reads both at once as a paste and submits nothing"""
    tm("send-keys", "-t", pane_id, "-l", line)
    time.sleep(0.15)
    tm("send-keys", "-t", pane_id, "Enter")


def default_shell() -> str:
    """the shell an empty quarter runs: tmux's default-command when set, else its default-shell, else $SHELL"""
    for option in ("default-command", "default-shell"):
        try:
            shell = tm("show-options", "-gv", option).strip()
        except RuntimeError:
            continue  # this tmux has no such option
        if shell:
            return shell
    return os.environ.get("SHELL") or "bash"


def _insert(pane_id: str, text: str) -> None:
    """the text into the pane's input, unsent; several lines go as one paste, or the first newline would send them"""
    if "\n" not in text:
        tm("send-keys", "-t", pane_id, "-l", text)
        return
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, prefix="assistant-", suffix=".txt") as f:
        f.write(text)
    try:
        tm("load-buffer", "-b", "assistant", f.name)
        tm("paste-buffer", "-d", "-b", "assistant", "-p", "-t", pane_id)
    finally:
        os.unlink(f.name)


def _still_in_box(screen: str, first_line: str) -> bool:
    """True when the text sits in the ❯ box after Enter: the pane did not take it"""
    prompts = [PROMPT.match(line) for line in screen.split("\n")[-8:]]
    return bool(first_line) and any(p and p.group(1).strip() == first_line for p in prompts)


def type_into(pane_id: str, text: str, enter: bool = True, clear: bool = False) -> bool:
    """type the text (after Ctrl-U when `clear`) and press Enter a moment later, as its own key, then say whether the
    pane took it: the screen changed and the text is not still in the box"""
    before = visible_text(pane_id)
    if clear:
        press(pane_id, "C-u")
    _insert(pane_id, text)
    time.sleep(0.15)
    if enter:
        tm("send-keys", "-t", pane_id, "Enter")
        time.sleep(0.4)
    after = visible_text(pane_id)
    return after != before and not (enter and _still_in_box(after, text.split("\n")[0].strip()))


def read_pane(pane_id: str, lines: int = 60) -> dict | None:
    """the pane as it is now; None when it is gone"""
    row = pane_by_id(pane_id)
    return _inspect_if_open(row, lines) if row else None


def join_pane(pane_id: str, beside: str) -> None:
    """move a pane into the window of another, split off that one"""
    if test_fail("ASSISTANT_TEST_FAIL_MOVE", pane_id):
        raise RuntimeError("tmux join-pane failed: the pane did not move")
    tm("join-pane", "-d", "-s", pane_id, "-t", beside)


def test_fail(name: str, pane_id: str) -> bool:
    """harness only: the panes listed in the tmux variable `name` stand for a step that does not land (there is no
    honest way to make tmux fail on demand), so the failure paths can be exercised"""
    if not os.environ.get("ASSISTANT_TEST_SOCKET"):
        return False
    try:
        value = tm("show-environment", "-g", name)
    except RuntimeError:
        return False
    return pane_id in value.split("=", 1)[-1].split(",")
