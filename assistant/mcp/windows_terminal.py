"""A new tmux session shown in its own Windows Terminal window below the user's."""

import os
import re
import shutil
import subprocess
import time

from settings import GAME_GUARD, WIN_SH, WT_EXE, WT_PROFILE, WT_WAIT
from tmux import tm, tmux_command


def _is_wsl() -> bool:
    if WT_EXE:
        return True
    try:
        return "microsoft" in open("/proc/version", encoding="utf-8").read().lower()
    except OSError:
        return False


def next_session_name() -> str:
    names = set(tm("list-sessions", "-F", "#{session_name}").split("\n"))
    n = 1
    while str(n) in names:
        n += 1
    return str(n)


def run_tool(cmd: list[str], timeout: float = 20) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def _my_terminal_rect() -> tuple[str, list[int]]:
    """the user's terminal window: win.sh me → `me: HWND L T W H MAX`, else the foreground window (fginfo)"""
    for args in (["me"], ["fginfo"]):
        rc, out = run_tool([WIN_SH, *args], timeout=30)
        m = re.search(r"(\d+) (-?\d+) (-?\d+) (\d+) (\d+)", out.split("\n")[0] if out else "")
        if rc == 0 and m:
            return m.group(1), [int(x) for x in m.groups()[1:]]
    return "", []


def open_terminal_below(session: str) -> dict:
    """show tmux session `session` in a new Windows Terminal window (wt.exe -w new -p <profile> --title <session>
    ... tmux attach -t <session>, the restore-sessions form) placed directly below the user's terminal window, same
    width and height (win.sh place). Never raises: `opened`/`placed` false with `note` saying why, and `attach` the
    command that reaches the session by hand."""
    out = {
        "session": session,
        "opened": False,
        "placed": False,
        "attach": f"tmux attach -t {session}",
        "note": "",
        "below": "",
    }
    if not _is_wsl():
        out["note"] = "not WSL: no terminal window opened"
        return out
    wt = WT_EXE or shutil.which("wt.exe")
    if not wt:
        out["note"] = "wt.exe not found: no terminal window opened"
        return out
    rc, g = run_tool([GAME_GUARD, f"assistant: open session {session}"], timeout=30)
    if rc == 0:
        out["note"] = "deferred: " + (g.split("\n")[0] if g else "a game is running") + "; not shown on screen"
        return out
    hwnd_src, rect = _my_terminal_rect()
    sock = tmux_command()[1:]
    cmd = [
        wt,
        "-w",
        "new",
        "-p",
        WT_PROFILE,
        "--title",
        session,
        "--suppressApplicationTitle",
        "wsl.exe",
        "-d",
        os.environ.get("WSL_DISTRO_NAME") or "Ubuntu",
        "--",
        "tmux",
        *sock,
        "attach",
        "-t",
        f"={session}",
    ]
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as e:
        out["note"] = f"wt.exe failed ({e}); {out['attach']}"
        return out
    try:
        rc = proc.wait(
            timeout=1.0
        )  # real wt.exe returns 0 at once after spawning the window; a failure returns non-zero
    except subprocess.TimeoutExpired:
        rc = 0
    if rc:
        out["note"] = f"wt.exe exited {rc} without opening a window; {out['attach']}"
        return out
    out["opened"] = True
    for _ in range(int(WT_WAIT * 2)):
        try:
            if [
                ln for ln in tm("list-clients", "-F", "#{session_name}").split("\n") if ln == session
            ]:  # no `-t =1`: bare numbers misresolve
                out["attached"] = True
                break
        except RuntimeError:
            pass
        time.sleep(0.5)
    hwnd = ""
    for _ in range(int(WT_WAIT * 2)):
        rc, f = run_tool([WIN_SH, "find", session], timeout=30)
        m = re.match(r"(\d+) ", f + " ")
        if rc == 0 and m and m.group(1) != hwnd_src:
            hwnd = m.group(1)
            break
        time.sleep(0.5)
    if not hwnd:
        out["note"] = f"window opened but win.sh did not find it (title {session}); not placed"
        return out
    run_tool([WIN_SH, "reg", hwnd, session])
    if not rect:
        out["note"] = "win.sh found no terminal window of yours to place it under; opened where Windows put it"
        return out
    left, top, w, h = rect
    rc, p = run_tool([WIN_SH, "place", hwnd, str(left), str(top + h), str(w), str(h)], timeout=30)
    if rc == 0:
        out["placed"] = True
        out["below"] = f"{left} {top + h} {w} {h} (under your window {left} {top} {w} {h})"
    else:
        out["note"] = f"win.sh place failed: {p[:120]}"
    return out


def window_line(w: dict) -> str:
    """the reply's sentence for a new session: `new session 1, opened below your window` or how to reach it"""
    if w.get("placed"):
        return f"new session {w['session']}, opened below your window"
    if w.get("opened"):
        return f"new session {w['session']}, opened in a new terminal window ({w['note'] or 'not placed'})"
    return f"new session {w['session']}, not shown on screen ({w['note']})"
