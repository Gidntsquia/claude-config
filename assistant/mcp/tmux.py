"""Every tmux command, the processes under a pane and typing into one."""

import os
import re
import subprocess
import tempfile
import time

from screen import PROMPT, classify, is_judgement, strip_ansi
from settings import run_agent_launch


def claude_env() -> dict:
    """our environment, with the parent claude's TMUX/TMUX_PANE when ours lack them (agent-scoped MCP inherits them)"""
    env = dict(os.environ)
    if not env.get("TMUX"):
        try:
            ce = run_agent_launch.claude_environ()
            for k in ("TMUX", "TMUX_PANE"):
                if ce.get(k):
                    env[k] = ce[k]
        except Exception:  # noqa: BLE001
            pass
    return env


def tmux_command() -> list[str]:
    sock = (claude_env().get("TMUX") or "").split(",")[0]
    return ["tmux", "-S", sock] if sock else ["tmux"]


def tm(*args: str) -> str:
    r = subprocess.run([*tmux_command(), *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"tmux {' '.join(args[:2])} failed: {r.stderr.strip() or 'no tmux server'}")
    return r.stdout.rstrip("\n")


def in_tmux() -> bool:
    if not claude_env().get("TMUX"):
        return False
    return subprocess.run([*tmux_command(), "display", "-p", "ok"], capture_output=True).returncode == 0


SESSION_ALIAS: dict[str, str] = {}  # grouped session name -> the session its panes are listed under (see pane_rows)


def canonical_session(session: str) -> str:
    """the session a name stands for: a grouped session (`new-session -t 1` makes "1-2") shows the same windows as
    its first session, and every pane is listed under that first one"""
    return SESSION_ALIAS.get(session, session)


def my_session() -> str:
    p = claude_env().get("TMUX_PANE", "")
    try:
        s = tm("display", "-p", *(["-t", p] if p else []), "#{session_name}")
    except RuntimeError:
        s = tm("list-sessions", "-F", "#{session_name}").split("\n")[0]
    if not SESSION_ALIAS:
        try:
            pane_rows()
        except RuntimeError:
            pass
    return canonical_session(s)


def _proc_tree(root: str) -> list[tuple[str, str, list[str]]]:
    """[(pid, comm, argv)] for root and every descendant (Linux /proc; macOS ps)"""
    kids: dict[str, list[str]] = {}
    if not os.path.isdir("/proc/self"):
        return _proc_tree_ps(root)
    for n in os.listdir("/proc"):
        if n.isdigit():
            try:
                st = open(f"/proc/{n}/stat", encoding="utf-8").read().rsplit(")", 1)[1].split()
                kids.setdefault(st[1], []).append(n)
            except OSError:
                pass
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        try:
            comm = open(f"/proc/{p}/comm", encoding="utf-8").read().strip()
            argv = [a.decode(errors="replace") for a in open(f"/proc/{p}/cmdline", "rb").read().split(b"\0") if a]
        except OSError:
            comm, argv = "", []
        out.append((p, comm, argv))
        todo.extend(kids.get(p, []))
    return out


def _proc_tree_ps(root: str) -> list[tuple[str, str, list[str]]]:
    """_proc_tree without /proc: ps lists the processes, run-agent's proc.py reads each argv"""
    import proc as ra_proc

    r = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,comm="], capture_output=True, text=True)
    kids: dict[str, list[str]] = {}
    comms: dict[str, str] = {}
    for ln in r.stdout.splitlines():
        f = ln.split(None, 2)
        if len(f) == 3:
            kids.setdefault(f[1], []).append(f[0])
            comms[f[0]] = os.path.basename(f[2].strip())
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        out.append((p, comms.get(p, ""), ra_proc.argv(p) if p in comms else []))
        todo.extend(kids.get(p, []))
    return out


def pane_rows(session: str = "") -> list[dict]:
    fmt = (
        "#{session_name}\t#{window_index}\t#{pane_index}\t#{pane_id}\t#{pane_current_path}\t#{pane_pid}\t"
        "#{pane_title}\t#{window_panes}\t#{pane_dead}\t#{pane_current_command}\t#{pane_top}\t#{pane_left}\t"
        "#{@name}\t#{window_width}\t#{window_height}\t#{pane_width}\t#{pane_height}\t#{window_id}\t#{window_active}\t"
        "#{session_attached}"
    )
    # always `list-panes -a`, filtered here: `-t =1` on a session named "1" resolved to another session (the dog-window bug)
    # a grouped session (`new-session -t 1` makes "1-2") lists the same panes again under its own name: each pane id
    # is kept once, under its first session, so retile and launch never read the copy as a second agent
    rows, seen = [], {}
    SESSION_ALIAS.clear()
    try:
        out = tm("list-panes", "-a", "-F", fmt)
    except RuntimeError:
        if not tm("list-sessions", "-F", "#{session_name}").strip():
            return []
        raise
    for ln in out.split("\n"):
        if not ln.strip():
            continue
        s, w, p, pid, cwd, ppid, title, n, dead, cmd, top, left, name, ww, wh, pw, ph, wid, wact, satt = ln.split("\t")
        if pid in seen:
            first = seen[pid]
            if s != first["session"]:
                SESSION_ALIAS[s] = first["session"]
                first["attached"] = first["attached"] or satt not in ("", "0")  # shown through either name
            continue
        row = {}
        seen[pid] = row
        row.update(
            {
                "pane": f"{s}:{w}.{p}",
                "id": pid,
                "session": s,
                "window": int(w),
                "index": int(p),
                "cwd": cwd,
                "pane_pid": ppid,
                "title": title,
                "window_panes": int(n),
                "dead": dead == "1",
                "command": cmd,
                "top": int(top),
                "left": int(left),
                "name": name,
                "win_w": int(ww),
                "win_h": int(wh),
                "width": int(pw),
                "height": int(ph),
                "win_id": int(wid.lstrip("@") or 0),
                "win_active": wact == "1",
                "attached": satt not in ("", "0"),
            }
        )
        rows.append(row)
    for r in rows:  # every pane of a window shares the window's attached flag
        r["attached"] = r["attached"] or any(x["attached"] for x in rows if x["win_id"] == r["win_id"])
    session = canonical_session(session) if session else ""
    return [r for r in rows if not session or r["session"] == session]


def inspect_pane(row: dict, lines: int = 120) -> dict:
    text = tm("capture-pane", "-e", "-p", "-J", "-t", row["id"], "-S", f"-{lines}")
    procs = _proc_tree(row["pane_pid"]) if row["pane_pid"] else []
    info = classify(text, procs)
    if row["dead"]:
        info["state"], info["process"] = "other", "dead"
    if info["state"] == "idle-bash" or info["state"] == "other":
        info["process"] = info["process"] or row["command"]
    # agent/model from the pane title "worker: proj (sonnet)" when the screen and argv did not say
    m = re.match(r"^\s*\S*\s*(\w[\w-]*):\s.*\((\w[\w.-]*)\)\s*$", row["title"])
    if info["process"] == "claude" and m:
        info["agent"] = info["agent"] or m.group(1)
        info["model"] = info["model"] or m.group(2)
    if info.get("state") == "waiting":
        info["judgement"] = is_judgement(
            info.get("question_kind", ""), info.get("question", ""), info.get("options", []), info.get("agent", "")
        )
    d = {
        k: row[k]
        for k in (
            "pane",
            "id",
            "cwd",
            "session",
            "window",
            "index",
            "top",
            "left",
            "name",
            "win_w",
            "win_h",
            "win_id",
            "win_active",
            "attached",
            "pane_pid",
        )
    }
    d.update(
        {
            k: info.get(k, "")
            for k in (
                "process",
                "agent",
                "model",
                "state",
                "tail",
                "last_message",
                "next_agent",
                "next_line",
                "prompt_text",
                "suggestion",
                "ends_with",
                "error",
                "reset_text",
                "pet",
                "has_prompt",
                "why",
                "question",
                "options",
                "highlighted",
                "free_option",
                "question_kind",
                "unnumbered",
                "judgement",
            )
        }
    )
    d["window_panes"] = row["window_panes"]
    d["_pids"] = {str(row["pane_pid"])} | {str(p) for p, _, _ in procs}
    d.update(state_source="screen", waiting_for="")
    return d


def pane_by_id(pane_id: str) -> dict | None:
    for r in pane_rows():
        if r["id"] == pane_id or r["pane"] == pane_id:
            return r
    return None


def type_into(pane_id: str, text: str, enter: bool = True, clear: bool = False) -> dict:
    """[Ctrl-U to clear typed text,] send-keys -l (or load-buffer/paste-buffer for multiline), ~150 ms pause, Enter as
    its own send-keys, then re-capture and say whether the pane took it (screen changed and the text is not still
    sitting in the ❯ box)."""
    before = strip_ansi(tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60"))
    if clear:
        tm("send-keys", "-t", pane_id, "C-u")
        time.sleep(0.15)
    if "\n" in text:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, prefix="assistant-", suffix=".txt") as f:
            f.write(text)
        try:
            tm("load-buffer", "-b", "assistant", f.name)
            tm("paste-buffer", "-d", "-b", "assistant", "-p", "-t", pane_id)
        finally:
            os.unlink(f.name)
    else:
        tm("send-keys", "-t", pane_id, "-l", text)
    time.sleep(0.15)
    if enter:
        tm("send-keys", "-t", pane_id, "Enter")
        time.sleep(0.4)
    after = strip_ansi(tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60"))
    changed = after != before
    first = text.split("\n")[0].strip()
    still_in_box = (
        any(PROMPT.match(ln) and PROMPT.match(ln).group(1).strip() == first and first for ln in after.split("\n")[-8:])
        if enter
        else False
    )
    return {"accepted": bool(changed and not still_in_box) if enter else changed, "screen_changed": changed}


def test_fail(name: str, pid: str) -> bool:
    """harness only: pane ids listed in the tmux global `name` stand for a step that does not land on that pane
    (there is no honest way to make tmux fail on demand), so the failure paths can be exercised"""
    if not os.environ.get("ASSISTANT_TEST_SOCKET"):
        return False
    try:
        v = tm("show-environment", "-g", name)
    except RuntimeError:
        return False
    return pid in v.split("=", 1)[-1].split(",")


def attached_sessions() -> dict[str, bool]:
    out = {}
    pane_rows()  # refreshes SESSION_ALIAS
    for ln in tm("list-sessions", "-F", "#{session_name}\t#{session_attached}").split("\n"):
        if ln.strip():
            n, a = ln.split("\t")
            c = canonical_session(n)  # a grouped session counts as its first session, attached through either
            out[c] = out.get(c, False) or a not in ("", "0")
    return out


def self_pane() -> str:
    """the pane the assistant itself runs in (ASSISTANT_SELF_PANE overrides TMUX_PANE); '' when unknown"""
    return os.environ.get("ASSISTANT_SELF_PANE") or claude_env().get("TMUX_PANE", "")


def pane_alive(pane_id: str) -> bool:
    return any(r["id"] == pane_id for r in pane_rows())


def only_shell_runs(pane_pid: str) -> bool:
    """True when nothing but a shell runs under the pane (the program exited, the prompt is back)"""
    shells = {"bash", "zsh", "sh", "fish", "dash"}
    return all(c in shells for _, c, _ in _proc_tree(pane_pid)) if pane_pid else True


def last_pane_id(session: str, window: int) -> str:
    rows = [r for r in pane_rows(session) if r["window"] == window]
    return max(rows, key=lambda r: r["index"])["id"]
