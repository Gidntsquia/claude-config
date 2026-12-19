"""The list of panes with their state, name and agent, and finding one of them by what the user calls it."""

import json
import os
import re
import shutil
import subprocess
import time

from folders import project_name, tilde
from screen import is_judgement
from settings import HOME, log
from tmux import canonical_session, claude_env, inspect_pane, pane_rows, self_pane, tm


def claude_sessions() -> list[dict] | None:
    """`claude agents --json`: the live sessions as Claude Code lists them (pid, cwd, status busy | waiting | idle,
    waitingFor). None when the command is missing, fails or prints something else: the screen is read instead."""
    if time.monotonic() - SESSIONS_CACHE["t"] < 2:  # one tool call reads the panes many times
        return SESSIONS_CACHE["v"]
    SESSIONS_CACHE.update(t=time.monotonic(), v=_claude_sessions())
    return SESSIONS_CACHE["v"]


SESSIONS_CACHE: dict = {"t": -10.0, "v": None}


def _claude_sessions() -> list[dict] | None:
    exe = (
        os.environ.get("ASSISTANT_CLAUDE_BIN")
        or shutil.which("claude", path=claude_env().get("PATH"))
        or os.path.join(HOME, ".local", "bin", "claude")
    )
    try:
        r = subprocess.run(
            [exe, "agents", "--json"],
            capture_output=True,
            text=True,
            timeout=8,
            env=claude_env(),
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode:
        return None
    try:
        v = json.loads(r.stdout)
    except ValueError:
        return None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else None


def _apply_claude(d: dict, sessions: list[dict] | None) -> None:
    """state from Claude Code when it lists a session whose pid runs under this pane and whose cwd is the pane's:
    busy = running, waiting = waiting (trust when the screen shows the folder-trust dialog), idle = what the screen
    says of an ended turn (done, error, idle, or running with background work named in `why`). Otherwise the state
    read from the screen stays and state_source is "screen"."""
    if not sessions or d["state"] == "pet":
        return
    cwd = os.path.realpath(d["cwd"])
    hit = next(
        (
            x
            for x in sessions
            if str(x.get("pid", "")) in d["_pids"] and os.path.realpath(str(x.get("cwd") or "")) == cwd
        ),
        None,
    )
    if hit is None:
        return
    st, screen = str(hit.get("status") or ""), d["state"]
    if st == "busy":
        new = "running"
        if screen != "running":
            d["why"] = ""
    elif st == "waiting":
        new = "trust" if screen == "trust" else "waiting"
    elif st == "idle":
        new = screen if screen in ("done", "idle", "error") or (screen == "running" and d.get("why")) else "idle"
    else:
        return
    d.update(state=new, state_source="claude", waiting_for=str(hit.get("waitingFor") or ""), process="claude")
    if new == "waiting" and not d.get("question_kind"):
        d["question_kind"] = "permission" if "permission" in d["waiting_for"].lower() else "menu"
    m = re.match(r"^(\w[\w-]*):\s.*?(?:\((\w[\w.-]*)\))?\s*$", str(hit.get("name") or ""))
    if m:
        d["agent"] = d.get("agent") or m.group(1)
        d["model"] = d.get("model") or (m.group(2) or "")
    if new == "waiting":
        d["judgement"] = is_judgement(
            d.get("question_kind", ""), d.get("question", ""), d.get("options", []), d.get("agent", "")
        )


def _means(d: dict) -> tuple[str, list[str]]:
    """(what the pane's state means in Claude Code terms, the steps the operator may take on it)"""
    st, kind = d["state"], d.get("question_kind", "")
    if d["id"] == self_pane():
        return "This is the operator's own session.", ["nothing: it is left out of every close, move and retile"]
    if st == "pet":
        return "The window's terminal pet, not a Claude Code session.", [
            "close its whole window on an order that names the window"
        ]
    if st == "idle-bash":
        return "An empty shell with nothing running: a free quarter.", ["assistant_launch goes here"]
    if st == "running" and d.get("why"):
        return (
            f"The turn ended but background work ({d['why']}) will wake the session; a close loses that work, since "
            "background tasks do not come back on resume."
        ), [
            "read",
            "assistant_send (it takes text like an idle session)",
            "close or move on an order that names it (force=True, confirmed=True)",
        ]
    if st == "running":
        return (
            "Claude Code is in the middle of a turn. Text sent now is queued until the turn ends and a close cuts the turn off.",
            ["read", "close or move on an order that names it (force=True, confirmed=True)"],
        )
    if st == "trust":
        return "The folder-trust dialog shown before a session starts; nothing runs until it is answered.", [
            "assistant_send(answer='yes')"
        ]
    if st == "waiting" and kind == "permission" and not d.get("judgement"):
        return "A tool permission prompt: the session is stopped until it is answered.", [
            "assistant_send(answer='yes')",
            "close on an order that names it (force=True, confirmed=True)",
        ]
    if st == "waiting":
        whose = (
            "an evaluator's question about the user's desk or its verdict"
            if d.get("agent") == "evaluator"
            else "a planner's question about the design"
            if d.get("agent") == "planner"
            else "a question"
        )
        return f"The session is stopped on {whose}: the answer is the user's, and a close loses the question.", [
            "quote the question and its options to the user",
            "close on an order that names this pane (force=True, confirmed=True)",
        ]
    if st == "error" and d.get("reset_text"):
        return "The session stopped at the usage limit; nothing runs in it until the reset.", [
            "assistant_schedule(at=<the reset time>, pane_id=<this pane>)",
            "close",
            "move",
        ]
    if st == "error":
        return "The turn stopped on an API error (429, overload); the session and its history are intact.", [
            "assistant_send of the retry line, three times a pane at most",
            "close",
            "move",
        ]
    if st == "done":
        nxt = d.get("next_agent") or ""
        return (
            "The agent ended its turn with its closing lines"
            + (f" naming the {nxt} as next" if nxt else "")
            + "; the session stays open until something replaces it."
        ), [
            "assistant_send of its `/run-agent` line",
            "assistant_launch of this project's next agent with force=True, confirmed=True (replaces this session)",
            "close",
            "move",
        ]
    if st == "idle":
        return (
            "Claude Code sits at an empty prompt with no closing lines: a session just opened, or a turn that ended without a handoff.",
            [
                "assistant_send",
                "assistant_launch for this project with force=True, confirmed=True (replaces this session)",
                "close",
                "move",
            ],
        )
    return "Not a shell at rest and not a readable Claude Code screen.", ["read again with response_format='detailed'"]


THEMES = {
    "squid": ["squid", "kelp", "coral", "oyster"],
    "cat": ["cat", "yarn", "lazer", "catnip"],
    "dog": ["dog", "bone", "fetch", "kennel"],
    "capybara": ["capybara", "melon", "mud", "yuzu"],
}


def assign_names(ds: list[dict], write: bool = True) -> None:
    """name every pane from its position: the window's top-left pet picks the theme (squid/cat/dog), the four quarters
    top-left, top-right, bottom-left, bottom-right take the theme's four words; a 5th+ pane, or every pane of a window
    without a pet top-left, is spare-1, spare-2… in index order. Written to the tmux pane option @name (never the title)."""
    by_win: dict[tuple[str, int], list[dict]] = {}
    for d in ds:
        by_win.setdefault((d["session"], d["window"]), []).append(d)
    for prs in by_win.values():
        pos = sorted(prs, key=lambda x: (x["top"], x["left"]))
        tl = pos[0]
        if tl.get("state") == "pet":
            theme = THEMES.get(tl.get("pet") or "squid", THEMES["squid"])
            for i, d in enumerate(pos[:4]):
                d["name"] = theme[i]
            rest = sorted(pos[4:], key=lambda x: x["index"])
        else:
            rest = sorted(prs, key=lambda x: x["index"])
        for i, d in enumerate(rest, 1):
            d["name"] = f"spare-{i}"
    if write:
        for d in ds:
            cur = d.get("_tmux_name")
            if cur != d["name"]:
                try:
                    tm("set-option", "-p", "-t", d["id"], "@name", d["name"])
                except RuntimeError as e:
                    log.warning("@name %s: %s", d["id"], e)


def list_panes(session: str = "") -> list[dict]:
    ds = []
    sessions = claude_sessions()
    for r in pane_rows(session):
        d = inspect_pane(r)
        _apply_claude(d, sessions)
        d["_tmux_name"] = r["name"]
        ds.append(d)
    assign_names(ds)
    for d in ds:
        d["means"], d["allowed"] = _means(d)
    return ds


def held_before(d: dict) -> dict:
    """what a pane holds, for the launch result and launches.tsv: process, cwd, agent, state, last screen line, and
    `words`, the reply's four-words-at-most form"""
    tail = d.get("tail") or []
    st = d.get("state", "")
    if st == "idle-bash":
        words = "an empty shell"
    elif d.get("process") == "claude":
        words = f"{project_name(d.get('cwd', ''))}'s {st} {d.get('agent') or 'claude'}"
    else:
        words = f"a running {d.get('process') or 'program'}"
    return {
        "process": d.get("process", ""),
        "cwd": tilde(d.get("cwd", "")),
        "agent": d.get("agent", ""),
        "state": st,
        "last_line": tail[-1].strip()[:120] if tail else "",
        "words": words,
    }


def held_text(h: dict) -> str:
    return (
        f"{h.get('words', '')}: process={h.get('process') or '-'} cwd={h.get('cwd') or '-'} agent={h.get('agent') or '-'} "
        f"state={h.get('state') or '-'} last={h.get('last_line', '')}"
    )


def find_pane(ds: list[dict], target: str, session: str = "") -> dict | None | list[dict]:
    """the pane for a %id, session:window.pane, or `name [in|@|/ [window] N] [in|@|/ session S]`; a bare name is looked
    up in `session` first (the assistant's own), then everywhere. Returns a list when the name is ambiguous."""
    t = (target or "").strip()
    m = re.match(r"^([\w-]+):(\d+\.\d+)$", t)
    if m:  # an address through a grouped session's name
        t = f"{canonical_session(m.group(1))}:{m.group(2)}"
    session = canonical_session(session) if session else session
    for d in ds:
        if t in (d["id"], d["pane"]):
            return d
    m = re.match(
        r"^([\w-]+)(?:\s*(?:@|in|/)\s*(?:window\s*)?(\d+))?(?:\s*(?:@|in|/)\s*(?:session\s*)?([\w-]+))?$", t, re.I
    )
    if not m:
        return None
    name, win, sess = m.group(1), m.group(2), m.group(3)
    sess = canonical_session(sess) if sess else sess
    hits = [
        d
        for d in ds
        if d["name"] == name and (win is None or d["window"] == int(win)) and (sess is None or d["session"] == sess)
    ]
    if len(hits) > 1 and sess is None and session:
        mine = [d for d in hits if d["session"] == session]
        hits = mine or hits
    if len(hits) == 1:
        return hits[0]
    return hits if hits else None


def one_pane(ds: list[dict], target: str, session: str) -> dict | None:
    d = find_pane(ds, target, session)
    return d if isinstance(d, dict) else None


def window_of(ds: list[dict], target: str, session: str) -> tuple[str, int] | None:
    """(session, window) for 'N', 'window N', 'S:N', 'window N in session S', 'the dog window [in session S]' or a
    pane target; `session` is the session for bare numbers / pet names (the one the user named, else the assistant's)"""
    t = (target or "").strip()
    session = canonical_session(session) if session else session
    m = re.match(r"^(?:the\s+)?(squid|cat|dog|capybara)\s+window(?:\s*(?:in|@|/)\s*(?:session\s*)?([\w-]+))?$", t, re.I)
    if m:
        s = canonical_session(m.group(2) or session)
        wins = sorted(
            {
                d["window"]
                for d in ds
                if d["session"] == s and d["state"] == "pet" and d.get("pet") == m.group(1).lower()
            }
        )
        return (s, wins[0]) if wins else None
    m = re.match(r"^(?:window\s+)?(\d+)(?:\s*(?:in|@|/)\s*(?:session\s*)?([\w-]+))?$", t, re.I)
    if m:
        s, w = m.group(2) or session, int(m.group(1))
    else:
        m = re.match(r"^([\w-]+):(\d+)$", t)
        if m:
            s, w = m.group(1), int(m.group(2))
        else:
            d = one_pane(ds, t, session)
            return (d["session"], d["window"]) if d else None
    s = canonical_session(s)
    return (s, w) if any(d["session"] == s and d["window"] == w for d in ds) else None


def mention(d: dict) -> str:
    return f"{d['name']} ({d['pane']}, {d['id']})"


def is_busy(d: dict) -> bool:
    return d["state"] in ("running", "waiting")


def is_agent_pane(d: dict) -> bool:
    """a Claude pane that belongs to a project: not a pet, not a bare shell, not the assistant's own pane"""
    return d.get("process") == "claude" and d["state"] not in ("pet", "idle-bash", "other") and d["id"] != self_pane()


def window_panes(ds: list[dict], session: str, window: int) -> list[dict]:
    return sorted(
        (d for d in ds if d["session"] == session and d["window"] == window), key=lambda x: (x["top"], x["left"])
    )


def is_pet_window(ds: list[dict], session: str, window: int) -> bool:
    prs = window_panes(ds, session, window)
    return bool(prs) and prs[0]["state"] == "pet"


def is_shell(d: dict) -> bool:
    return d["state"] == "idle-bash" and d["id"] != self_pane()
