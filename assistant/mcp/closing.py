"""Ending a pane in an orderly way, and taking over the panes a project already has."""

import os
import time

from folders import project_name
from panes import is_pet_window, list_panes, mention, window_panes
from projects import by_activity, project_panes
from quarters import idle_shell_command
from settings import PET_HOME, log
from tmux import only_shell_runs, pane_alive, pane_by_id, test_fail, tm

CLOSE_GRACE = float(os.environ.get("ASSISTANT_CLOSE_GRACE") or 5)


def _reset_pane(pane_id: str) -> None:
    """turn the pane into an idle shell at ~ keeping its %id: respawn-pane kills whatever ran there and starts the
    shell (an explicit command — without one tmux would re-run the pane's original command, the agent launch)"""
    tm("respawn-pane", "-k", "-c", PET_HOME, "-t", pane_id, idle_shell_command())
    tm("set-option", "-p", "-t", pane_id, "-u", "remain-on-exit")
    tm("clear-history", "-t", pane_id)
    time.sleep(0.3)


def graceful_close(d: dict, reset: bool = False) -> str:
    """end a pane the orderly way, whoever started it: a Claude pane gets Escape, Ctrl-U, `/exit`, Enter (Claude finishes
    writing its transcript, the shell prompt returns), then `exit`, Enter; a plain shell gets `exit` at once; a shell
    with a foreground program gets Ctrl-C first. Polls every 0.5 s; the pane still there after CLOSE_GRACE
    seconds is killed with kill-pane. With reset=True the quarter is kept: once Claude has left (or at the deadline)
    the pane is respawned as an idle shell at ~ and keeps its %id. Returns the route: 'exit' or 'killed after N s'."""
    pid, ppid = d["id"], ""
    row = pane_by_id(pid)
    if row:
        ppid = row["pane_pid"]
    t0 = time.monotonic()
    deadline = t0 + CLOSE_GRACE
    if reset:
        # a pane whose only process is Claude (no shell behind it) would vanish on /exit: keep it until the respawn
        tm("set-option", "-p", "-t", pid, "remain-on-exit", "on")

    def dead() -> bool:
        r = pane_by_id(pid)
        return bool(r and r["dead"])

    if d.get("process") == "claude":
        tm("send-keys", "-t", pid, "Escape")
        time.sleep(0.15)
        tm("send-keys", "-t", pid, "C-u")
        time.sleep(0.1)
        tm("send-keys", "-t", pid, "-l", "/exit")
        time.sleep(0.15)
        tm("send-keys", "-t", pid, "Enter")
        exited = False
        while time.monotonic() < deadline:
            time.sleep(0.5)
            if not pane_alive(pid):
                return "exit"
            if dead() or only_shell_runs(ppid):
                exited = True
                break
        if not exited:
            if reset:
                _reset_pane(pid)
            else:
                tm("kill-pane", "-t", pid)
            return f"killed after {int(CLOSE_GRACE)} s"
    elif d["state"] not in ("idle-bash",) and not only_shell_runs(ppid):
        tm("send-keys", "-t", pid, "C-c")  # a foreground program (vim, ssh, a build)
        time.sleep(0.4)
    if reset:
        if pane_alive(pid):
            _reset_pane(pid)
        return "exit"
    if pane_alive(pid):
        tm("send-keys", "-t", pid, "C-u")
        time.sleep(0.1)
        tm("send-keys", "-t", pid, "-l", "exit")
        time.sleep(0.1)
        tm("send-keys", "-t", pid, "Enter")
    while time.monotonic() < deadline:
        time.sleep(0.5)
        if not pane_alive(pid):
            return "exit"
    if pane_alive(pid):
        tm("kill-pane", "-t", pid)
        return f"killed after {int(CLOSE_GRACE)} s"
    return "exit"


def loss_line(d: dict) -> str:
    """the clause for live work that was ended, project and agent first; '' when the pane was finished or idle"""
    who = f"{project_name(d.get('cwd', ''))}'s {d.get('agent') or 'agent'}"
    last = d["tail"][-1].strip()[:90] if d.get("tail") else ""
    if d.get("state") == "running":
        return f"{who} was cut off mid-run" + (f' at "{last}"' if last else "") + "; its transcript can be resumed"
    if d.get("state") in ("waiting", "trust"):
        q = (d.get("question") or "").strip()[:90]
        return (
            f"{who} was closed while it waited on "
            + (f'"{q}"' if q else "a prompt")
            + "; its transcript can be resumed"
        )
    return ""


LOSSES: list[str] = []  # loss clauses of the tool call in hand (takeover and close add to it)


def cut_off_line(d: dict) -> str:
    last = d["tail"][-1][:160] if d.get("tail") else ""
    s = f"{mention(d)} {d.get('agent') or 'claude'} {d['state']}" + (f" ({d['why']})" if d.get("why") else "")
    if d["state"] in ("waiting", "trust") and d.get("question"):
        s += f"; was on the menu {d['question']!r}" + (f" {d['options']}" if d.get("options") else "")
    return s + f"; last line: {last}; transcript resumable (reopen {project_name(d['cwd'])})"


def end_pane(d: dict, ds: list[dict]) -> tuple[str, bool]:
    """close one project pane for a takeover: in a pet window of 4 or fewer it is reset to an idle shell (the quarter
    keeps its place), elsewhere it is removed. Returns (route, ok): ok when the pane is a shell or gone afterwards."""
    if test_fail("ASSISTANT_TEST_UNCLOSABLE", d["id"]):
        return "still " + d["state"] + " (did not close)", False
    prs = window_panes(ds, d["session"], d["window"])
    reset = is_pet_window(ds, d["session"], d["window"]) and len(prs) <= 4
    route = graceful_close(d, reset=reset)
    ok = False
    for _ in range(12):
        if not pane_alive(d["id"]):
            ok = not reset
            break
        fresh = next((x for x in list_panes(d["session"]) if x["id"] == d["id"]), None)
        if fresh and fresh["state"] == "idle-bash":
            ok = True
            break
        time.sleep(0.25)
    return ("reset" if reset else "closed") + f" ({route})", ok


LAST_TOOK: dict = {}  # the finished pane of another project a launch closed and reused
LAST_TAKEN: dict = {}  # the pane takeover() reset as the slot, as it was before (the launch's `held`)


def takeover(path: str, keep: str = "") -> tuple[str, list[str], str]:
    """R1/R2: a project has one agent pane. Every agent pane whose cwd is `path` (other than `keep`) is ended; the
    most recently active one is reset in place and its id returned as the slot for the new agent (keep='' only).
    Returns (slot pane id or '', replaced lines, failure: the pane that would not close, '' when all went)."""
    ds = list_panes()
    others = [d for d in project_panes(ds, path) if d["id"] != keep]
    if not others:
        return "", [], ""
    others = by_activity(others)
    slot_d = None if keep else others[-1]
    if slot_d:
        LAST_TAKEN.update(slot_d)
    replaced, slot, fail = [], "", ""
    for d in others:
        if d is slot_d and test_fail("ASSISTANT_TEST_UNCLOSABLE", d["id"]):
            route, ok = end_pane(d, ds)
        elif d is slot_d:
            route = graceful_close(d, reset=True)
            ok = False
            for _ in range(12):
                fresh = next((x for x in list_panes(d["session"]) if x["id"] == d["id"]), None)
                if fresh and fresh["state"] == "idle-bash":
                    ok = True
                    break
                time.sleep(0.25)
            route = f"reset ({route})"
            if ok:
                slot = d["id"]
        else:
            route, ok = end_pane(d, ds)
        replaced.append(cut_off_line(d) + f"; {route}")
        if loss_line(d):
            LOSSES.append(loss_line(d))
        if not ok:
            fail = mention(d)
    log.info("takeover %s: %d replaced, slot %s, fail %r", path, len(replaced), slot, fail)
    return slot, replaced, fail
