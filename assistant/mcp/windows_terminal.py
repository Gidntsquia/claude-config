"""A new tmux session shown in its own Windows Terminal window, placed directly below the user's."""

import os
import re
import shutil
import subprocess
import time
from collections.abc import Callable

from settings import GAME_GUARD, WIN_SH, WT_EXE, WT_PROFILE, WT_WAIT
from tmux import attached_sessions, tm, tmux_command

WINDOW_RECT = re.compile(r"(\d+) (-?\d+) (-?\d+) (\d+) (\d+)")  # handle, left, top, width, height

_opened_here: set[str] = set()  # sessions whose window this server opened; their terminal attaches a moment later


def next_session_name() -> str:
    """the lowest number no session has"""
    names = tm("list-sessions", "-F", "#{session_name}").split("\n")
    number = 1
    while str(number) in names:
        number += 1
    return str(number)


def is_on_screen(session: str) -> bool:
    return session in _opened_here or attached_sessions().get(session, False)


def open_terminal_below(session: str) -> dict:
    """Never raises: `opened` and `placed` say how far it got, `note` why no further, and `attach` is the command that
    reaches the session by hand."""
    window = {
        "session": session,
        "opened": False,
        "placed": False,
        "attach": f"tmux attach -t {session}",
        "note": "",
        "below": "",
    }
    problem = _refusal(session)
    if problem:
        return {**window, "note": problem}
    own_handle, own_rect = _my_terminal_window()
    problem = _start_terminal(session)
    if problem:
        return {**window, "note": f"{problem}; {window['attach']}"}
    window["opened"] = True
    _opened_here.add(session)
    if _wait(lambda: _has_client(session)):
        window["attached"] = True
    return {**window, **_place_below(session, own_handle, own_rect)}


def window_line(window: dict) -> str:
    """the reply's words for a new session"""
    name = f"new session {window['session']}"
    if window["placed"]:
        return f"{name}, opened below your window"
    if window["opened"]:
        return f"{name}, opened in a new terminal window ({window['note'] or 'not placed'})"
    return f"{name}, not shown on screen ({window['note']})"


def _refusal(session: str) -> str:
    """why no window can be opened now, or ''"""
    if not _is_wsl():
        return "not WSL: no terminal window opened"
    if not _wt_exe():
        return "wt.exe not found: no terminal window opened"
    code, guard = _run([GAME_GUARD, f"assistant: open session {session}"])
    if code == 0:
        return f"deferred: {guard.split(chr(10))[0] or 'a game is running'}; not shown on screen"
    return ""


def _is_wsl() -> bool:
    if WT_EXE:
        return True
    try:
        with open("/proc/version", encoding="utf-8") as f:
            return "microsoft" in f.read().lower()
    except OSError:
        return False  # macOS has no /proc


def _wt_exe() -> str:
    return WT_EXE or shutil.which("wt.exe") or ""


def _start_terminal(session: str) -> str:
    """open the window on `tmux attach`: '' or what went wrong"""
    distribution = os.environ.get("WSL_DISTRO_NAME") or "Ubuntu"
    attach = [*tmux_command(), "attach", "-t", f"={session}"]
    window = ["-w", "new", "-p", WT_PROFILE, "--title", session, "--suppressApplicationTitle"]
    try:
        wt = subprocess.Popen(
            [_wt_exe(), *window, "wsl.exe", "-d", distribution, "--", *attach],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        code = wt.wait(timeout=1)  # wt.exe hands over to the running terminal and ends at once
    except OSError as e:
        return f"wt.exe failed ({e})"
    except subprocess.TimeoutExpired:
        return ""
    return f"wt.exe exited {code} without opening a window" if code else ""


def _has_client(session: str) -> bool:
    try:
        # not `-t =1`: tmux resolves a session named by a bare number to another one
        return session in tm("list-clients", "-F", "#{session_name}").split("\n")
    except RuntimeError:
        return False


def _my_terminal_window() -> tuple[str, list[int]]:
    """(handle, [left, top, width, height]) of the user's terminal, else of the window in front; ('', []) for neither"""
    for question in ("me", "fginfo"):
        code, out = _run([WIN_SH, question])
        found = WINDOW_RECT.search(out.split("\n")[0])
        if code == 0 and found:
            handle, *rect = found.groups()
            return handle, [int(x) for x in rect]
    return "", []


def _place_below(session: str, own_handle: str, own_rect: list[int]) -> dict:
    """find the new window by its title and move it under the user's, as wide and as high: {placed, below} or {note}"""
    handles: list[str] = []

    def found() -> bool:
        code, out = _run([WIN_SH, "find", session])
        handle = re.match(r"(\d+)\b", out)
        if code == 0 and handle and handle.group(1) != own_handle:
            handles.append(handle.group(1))
        return bool(handles)

    if not _wait(found):
        return {"note": f"window opened but win.sh did not find it (title {session}); not placed"}
    _run([WIN_SH, "reg", handles[0], session])
    if not own_rect:
        return {"note": "win.sh found no terminal window of yours to place it under; opened where Windows put it"}
    left, top, width, height = own_rect
    place = [left, top + height, width, height]
    code, out = _run([WIN_SH, "place", handles[0], *map(str, place)])
    if code:
        return {"note": f"win.sh place failed: {out[:120]}"}
    numbers = " ".join(map(str, place))
    return {"placed": True, "below": f"{numbers} (under your window {left} {top} {width} {height})"}


def _wait(condition: Callable[[], bool]) -> bool:
    for _ in range(int(WT_WAIT * 2)):
        if condition():
            return True
        time.sleep(0.5)
    return False


def _run(command: list[str]) -> tuple[int, str]:
    """(exit code, what it printed)"""
    try:
        done = subprocess.run(command, check=False, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return done.returncode, (done.stdout + done.stderr).strip()
