"""Pet windows: a pet and three quarters. Finding a free quarter, filling gaps and keeping the layout."""

import os
import time

from folders import repo_root, tilde
from models import Move
from panes import THEMES, is_agent_pane, is_pet_window, is_shell, list_panes, mention, window_panes
from projects import by_activity
from settings import FILES, HOME, PET_HOME, PETS, log
from tmux import attached_sessions, inspect_pane, last_pane_id, pane_by_id, pane_rows, self_pane, test_fail, tm
from windows_terminal import next_session_name, open_terminal_below


def _pet_panes() -> list[tuple[dict, str]]:
    """(pane row, pet kind) for every pane showing a pet, on every tmux session"""
    out = []
    for r in pane_rows():
        d = inspect_pane(r, 20)
        if d["state"] == "pet":
            out.append((r, d.get("pet") or "squid"))
    return out


def free_pet() -> str:
    """the first of squid, cat, dog, capybara that no session runs; '' when all four are in use"""
    used = {p for _, p in _pet_panes()}
    return next((p for p in PETS if p not in used), "")


def pet_command(pet: str) -> str:
    return "cd ~ && terminal-pet" if pet in ("squid", "") else f"cd ~ && terminal-pet --pet {pet}"


def fix_pets(dry: bool = False) -> list[str]:
    """one of each pet across all sessions: where two windows run the same pet, the later-created window's pet pane is
    restarted as an unused pet (its agent panes are not touched). Returns one clause per window."""
    out: list[str] = []
    try:
        pets = _pet_panes()
    except RuntimeError:
        return out
    used = {p for _, p in pets}
    seen: set[str] = set()
    for r, pet in sorted(pets, key=lambda x: (x[0]["win_id"], x[0]["index"])):
        if pet not in seen:
            seen.add(pet)
            continue
        where = f"{r['session']}:{r['window']}"
        new = next((p for p in PETS if p not in used), "")
        if not new:
            out.append(f"window {where} keeps a second {pet} (all four pets are in use)")
            continue
        used.add(new)
        if dry:
            out.append(f"window {where}'s second {pet} would restart as a {new}")
            continue
        tm("respawn-pane", "-k", "-c", PET_HOME, "-t", r["id"], idle_shell_command())
        time.sleep(0.3)
        tm("send-keys", "-t", r["id"], "-l", pet_command(new))
        tm("send-keys", "-t", r["id"], "Enter")
        out.append(f"window {where}'s second {pet} restarted as a {new}")
        log.info("fix_pets: %s %s -> %s", where, pet, new)
    if any("restarted" in x for x in out):
        time.sleep(0.8)
    return out


def _free_for(d: dict, path: str) -> str:
    """'' when the inspected pane is free for a launch into `path`, else why not. Free: its state is idle-bash (nothing but the shell runs there: no claude, no other child) and the cwd is ~,
    ~/files or the launch's own project. The prompt character on screen plays no part: a shell whose prompt ends in a
    glyph this file has not heard of is as free as one ending in `$`. A shell sitting in another project's folder is
    that project's."""
    if d["id"] == self_pane():
        return "it is my own pane"
    if d["state"] != "idle-bash":
        what = d.get("agent") or d.get("process") or "something"
        return f"it holds a {d['state']} {what}"
    cwd, proj = os.path.realpath(d["cwd"]), os.path.realpath(path)
    if cwd in {os.path.realpath(x) for x in (HOME, PET_HOME, FILES)} or cwd == proj or cwd.startswith(proj + os.sep):
        return ""
    files = os.path.realpath(FILES)
    if cwd.startswith(files + os.sep):
        return f"its shell sits in {tilde(d['cwd'])}, which is {cwd[len(files) + 1 :].split(os.sep)[0]}'s"
    return f"its shell sits in {tilde(d['cwd'])}, not ~, ~/files or the project"


def check_free(pane_id: str, path: str) -> tuple[dict | None, str]:
    """re-read a pane right before typing into it: (inspected pane, why it is not free or '')"""
    row = pane_by_id(pane_id)
    if row is None:
        return None, "the pane is gone"
    d = inspect_pane(row, 40)
    return d, _free_for(d, path)


def list_free_quarters(ds: list[dict], path: str = "") -> list[str]:
    """the places a launch or a move can go without touching anything in use: every idle shell of a pet window (free
    for `path` when given), every pet window with fewer than four panes, and a new window when a pet is unused"""
    out = []
    for s, w in sorted({(d["session"], d["window"]) for d in ds}):
        prs = window_panes(ds, s, w)
        if not prs or prs[0]["state"] != "pet" or len(prs) > 4:
            continue
        for d in prs[1:]:
            if is_shell(d) and (not path or not _free_for(d, path)):
                out.append(mention(d))
        if len(prs) < 4:
            out.append(f"a new quarter in window {s}:{w}")
    pet = free_pet()
    if pet:
        out.append(f"a new window with the {pet} pet")
    return out


SHOWN_SESSIONS: set[str] = (
    set()
)  # sessions whose terminal window this server opened (the client attaches a moment later)


def pick_slot(session: str, path: str, prefer: str = "", skip: tuple = ()) -> tuple[str, str, list[str]]:
    """placement for a launch into `path`: the first pet window with a free quarter. Order: `prefer` (the session an
    earlier launch of the same order opened), the assistant's own window, the rest of its session, other attached
    sessions, then detached ones (numeric names ascending). Returns ('bash', pane_id, skipped) for a free shell (see
    _free_for; never the pet's quarter or the assistant's own pane), ('split', window_target, skipped) for a window
    with fewer than 4 panes, ('new', '', skipped) when every pet window is full. `skipped` names each idle shell
    passed over and why."""
    att = attached_sessions()
    others = sorted(
        (x for x in att if x != session), key=lambda x: (not att[x], not x.isdigit(), int(x) if x.isdigit() else 0, x)
    )
    order = [session] + others
    if prefer and prefer in att:
        order = [prefer] + [x for x in order if x != prefer]
    rows = pane_rows()
    me = self_pane()
    mine = next((r for r in rows if r["id"] == me), None)
    skipped: list[str] = []
    for s in order:
        by_win: dict[int, list[dict]] = {}
        for r in rows:
            if r["session"] == s:
                by_win.setdefault(r["window"], []).append(r)
        own = mine["window"] if mine and mine["session"] == s else None
        for w in sorted(by_win, key=lambda w: (w != own, w)):
            prs = sorted(by_win[w], key=lambda x: (int(x["top"]), int(x["left"])))
            if len(prs) > 4 or inspect_pane(prs[0], 20)["state"] != "pet":
                continue
            if len(prs) < 4:
                return "split", f"={s}:{w}", skipped
            for r in prs[1:]:
                if r["id"] == me or r["id"] in skip:
                    continue
                d = inspect_pane(r, 40)
                if d["state"] != "idle-bash":
                    continue
                why = _free_for(d, path)
                if not why:
                    return "bash", r["id"], skipped
                skipped.append(f"{mention(d)}: {why}")
    return "new", "", skipped


def finished_pane(path: str) -> dict | None:
    """with all four pet windows full: the pane a launch may take. The oldest (by last activity) agent pane in a pet
    window whose state is done, else the oldest idle Claude pane with an empty box. Running, waiting, trust and error
    panes are not candidates."""
    ds = list_panes()
    cands = [
        d
        for d in ds
        if is_agent_pane(d) and is_pet_window(ds, d["session"], d["window"]) and repo_root(d["cwd"]) != repo_root(path)
    ]
    done = by_activity([d for d in cands if d["state"] == "done"])
    idle = by_activity([d for d in cands if d["state"] == "idle" and not d.get("prompt_text")])
    return (done or idle or [None])[0]


def wrap_command(shown: str, cmd: list[str]) -> list[str]:
    """run cmd in a pane, then keep an interactive shell there so the pane survives claude's exit"""
    return [
        "bash",
        "-c",
        'printf "running: %s\\n" "$1"; RUN_AGENT_FROM= "${@:3}"; exec "$2"',
        "assistant",
        shown,
        os.environ.get("SHELL") or "bash",
        *cmd,
    ]


def _layout_checksum(s: str) -> str:
    c = 0
    for ch in s:
        c = ((c >> 1) + ((c & 1) << 15)) & 0xFFFF
        c = (c + ord(ch)) & 0xFFFF
    return "%04x" % c


def _layout_string(w: int, h: int, rows: list[list[str]]) -> str:
    """tmux window_layout for rows of pane ids: each row equal height, a 2-cell row split in equal halves"""
    k = len(rows)
    rh = (h - (k - 1)) // k
    parts = []
    y = 0
    for i, row in enumerate(rows):
        hh = rh if i < k - 1 else h - y
        ids = [p.lstrip("%") for p in row]
        if len(ids) == 1:
            parts.append(f"{w}x{hh},0,{y},{ids[0]}")
        else:
            cw = (w - (len(ids) - 1)) // len(ids)
            cells, x = [], 0
            for j, pid in enumerate(ids):
                ww = cw if j < len(ids) - 1 else w - x
                cells.append(f"{ww}x{hh},{x},{y},{pid}")
                x += ww + 1
            parts.append(f"{w}x{hh},0,{y}{{{','.join(cells)}}}")
        y += hh + 1
    body = parts[0] if k == 1 else f"{w}x{h},0,0[{','.join(parts)}]"
    return f"{_layout_checksum(body)},{body}"


def tidy_window(session: str, window: int) -> list[str]:
    """re-apply the quarters layout: pet top-left, then the other panes in their current positional order into top-right,
    bottom-left, bottom-right; a 5th+ pane gets its own full-width row below. A window without a pet is tiled."""
    ds = [d for d in list_panes(session) if d["window"] == window]
    if not ds:
        return []
    target = f"={session}:{window}"
    if len(ds) == 1:
        return [ds[0]["id"]]
    pos = sorted(ds, key=lambda x: (x["top"], x["left"]))
    pet = next((d for d in pos if d["state"] == "pet"), None)
    if pet is None:
        tm("select-layout", "-t", target, "tiled")
        return [d["id"] for d in pos]
    order = [pet["id"]] + [d["id"] for d in pos if d is not pet]
    rows = [order[:2]] if len(order) <= 2 else [order[:2], order[2:4]] + [[p] for p in order[4:]]
    w, h = ds[0]["win_w"], ds[0]["win_h"]
    tm("select-layout", "-t", target, _layout_string(w, h, rows))
    return order


def idle_shell_command() -> str:
    """the shell an empty quarter runs: tmux's default-command when set, else its default-shell / $SHELL"""
    for opt in ("default-command", "default-shell"):
        try:
            v = tm("show-options", "-gv", opt).strip()
        except RuntimeError:
            v = ""
        if v:
            return v
    return os.environ.get("SHELL") or "bash"


def new_session_with_pet(agent: str = "") -> tuple[str, str]:
    """R5: a new tmux session (next free numeric name) holding one pet window; returns (session, pet pane id)"""
    pet = free_pet() or "squid"
    s = next_session_name()
    tm("new-session", "-d", "-s", s, "-n", agent or "pet", "-c", PET_HOME, "-x", "200", "-y", "50")
    pet_pane = next(r["id"] for r in pane_rows(s))  # list-panes -a filtered: `-t =1:` can misresolve a numeric name
    tm("send-keys", "-t", pet_pane, "-l", pet_command(pet))
    tm("send-keys", "-t", pet_pane, "Enter")
    time.sleep(0.3)
    return s, pet_pane


NEW_SESSIONS: list[dict] = []  # open_terminal_below results of this call (read into the layout / launch result)


def _new_pet_window(name: str = "pet") -> tuple[str, int]:
    """R5: a place beyond every pet window of a session is a NEW tmux session (next free numeric name) with a pet
    window, shown in its own terminal window below the user's (never a detached window in the current session, which
    the user cannot see). Returns (new session name, window index). Call ensure_quarters after the first pane is in."""
    s, _ = new_session_with_pet(name)
    NEW_SESSIONS.append(open_terminal_below(s))
    return s, int(tm("display", "-p", "-t", f"={s}:", "#{window_index}"))


def join_into(pane_id: str, session: str, window: int) -> None:
    """join a pane into a pet window's free quarter: an idle shell's place (the shell is killed) or a new split"""
    if test_fail("ASSISTANT_TEST_FAIL_MOVE", pane_id):
        raise RuntimeError("tmux join-pane failed: the pane did not move")
    ds = list_panes(session)
    prs = window_panes(ds, session, window)
    shells = [d for d in prs if is_shell(d) and d is not prs[0]]
    if shells and len(prs) >= 4:
        sh = shells[-1]
        tm("join-pane", "-d", "-s", pane_id, "-t", sh["id"])
        tm("kill-pane", "-t", sh["id"])
    else:
        tm("join-pane", "-d", "-s", pane_id, "-t", last_pane_id(session, window))
    tidy_window(session, window)


def place_pane(pane_id: str, session: str, exclude: tuple[str, int] | None = None, after: int = 0) -> tuple[str, int]:
    """R1 placement: the first pet window of `session` (index > after) with a free quarter — an idle shell or fewer
    than 4 panes — else a new tmux session with a pet window (R5); the pane is joined there. Returns (session, window)."""
    ds = list_panes(session)
    for w in sorted({d["window"] for d in ds}):
        if w <= after or (exclude and (session, w) == exclude):
            continue
        prs = window_panes(ds, session, w)
        if not prs or prs[0]["state"] != "pet":
            continue
        if len(prs) < 4 or any(is_shell(d) for d in prs[1:]):
            join_into(pane_id, session, w)
            return session, w
    ns, w = _new_pet_window()
    tm("join-pane", "-d", "-h", "-s", pane_id, "-t", f"={ns}:{w}")
    ensure_quarters(ns, w)
    return ns, w


def ensure_quarters(session: str, window: int, keep: str = "") -> list[str]:
    """R1: a pet window ends with exactly 4 panes — missing quarters get an idle shell at ~, a 5th+ pane (never the
    pet, never `keep`/my own pane when another will do) is placed in the next window with a free quarter or a new pet
    window. Returns the lines of what moved. A window without a pet is only tidied."""
    out: list[str] = []
    ds = list_panes(session)
    prs = window_panes(ds, session, window)
    if not prs:
        return out
    if prs[0]["state"] != "pet":
        tidy_window(session, window)
        return out
    me = self_pane()
    while len(prs) > 4:
        extras = prs[4:]
        shells = [d for d in prs[1:] if is_shell(d) and d["id"] != keep]
        if shells:  # a spare shell is just a gap: drop it, the agents stay
            tm("kill-pane", "-t", shells[-1]["id"])
            out.append(f"{mention(shells[-1])} shell dropped (window had {len(prs)} panes)")
        else:
            cand = [d for d in extras if d["id"] not in (me, keep)] or [
                d for d in prs[1:] if d["id"] not in (me, keep) and d["state"] != "pet"
            ]
            mv = cand[-1]
            place_pane(mv["id"], session, exclude=(session, window), after=window)
            fresh = {d["id"]: d for d in list_panes()}
            nd = fresh.get(mv["id"], mv)
            out.append(f"{mention(mv)} → {nd['name']} ({nd['pane']})")
        ds = list_panes(session)
        prs = window_panes(ds, session, window)
    while len(prs) < 4:
        tm("split-window", "-d", "-t", last_pane_id(session, window), "-c", PET_HOME, idle_shell_command())
        ds = list_panes(session)
        prs = window_panes(ds, session, window)
    tidy_window(session, window)
    return out


def plan_retile(ds: list[dict], session: str) -> tuple[list[Move], list[int], list[Move]]:
    """simulate one session's retile: every pet window (ascending) pulls the newest agent pane (highest later window,
    highest index; never a pet, a shell or the assistant's own pane) into each free quarter (a shell counts as free);
    later windows left with pet + shells only close. Returns (moves, windows to close, moves of running/waiting panes)."""
    me = self_pane()
    sim = {d["id"]: dict(d) for d in ds if d["session"] == session}
    moves, closed = [], []
    wins = sorted({d["window"] for d in sim.values()})
    for w in wins:
        prs = [d for d in sim.values() if d["window"] == w]
        if not prs:
            continue
        tl = min(prs, key=lambda x: (x["top"], x["left"]))
        if tl["state"] != "pet":
            continue
        theme = THEMES.get(tl.get("pet") or "squid", THEMES["squid"])
        while True:
            prs = [d for d in sim.values() if d["window"] == w]
            agents = [d for d in prs if d["state"] != "pet" and not is_shell(d)]
            if len(agents) >= 3:
                break
            srcs = [
                d for d in sim.values() if d["window"] > w and d["state"] != "pet" and not is_shell(d) and d["id"] != me
            ]
            if not srcs:
                break
            src = max(srcs, key=lambda x: (x["window"], x["index"]))
            n = len(agents) + 1
            moves.append(
                Move(
                    pane_id=src["id"],
                    from_name=src["name"],
                    from_pane=src["pane"],
                    to_name=theme[n],
                    to_window=w,
                    state=src["state"],
                    last_line=(src["tail"][-1][:160] if src.get("tail") else ""),
                    line=f"{src['name']} ({src['pane']}, {src['id']}) → {theme[n]} ({session}:{w}.{n + 1})",
                )
            )
            sw = src["window"]
            src.update(window=w, index=n + 1, top=10**6, left=10**6, name=theme[n], pane=f"{session}:{w}.{n + 1}")
            left = [d for d in sim.values() if d["window"] == sw]
            if (
                left
                and min(left, key=lambda x: (x["top"], x["left"]))["state"] == "pet"
                and all(d["state"] == "pet" or is_shell(d) for d in left)
            ):
                closed.append(sw)
                for d in left:
                    del sim[d["id"]]
    # windows that are already pet + shells only close too
    for w in wins:
        left = [d for d in sim.values() if d["window"] == w]
        if (
            w not in closed
            and left
            and min(left, key=lambda x: (x["top"], x["left"]))["state"] == "pet"
            and all(d["state"] == "pet" or is_shell(d) for d in left)
            and w != min(wins)
        ):
            closed.append(w)
    busy = [m for m in moves if m.state in ("running", "waiting", "trust")]
    return moves, sorted(set(closed)), busy


def close_empty_pet_windows(session: str, wins: list[int]) -> list[str]:
    """kill windows holding only their pet (and idle shells); the first window of a session is kept. Highest index
    first: with `renumber-windows on` killing a lower window shifts the higher ones down and a later kill by the old
    index would hit the wrong window"""
    out = []
    for w in sorted(set(wins), reverse=True):
        ds = list_panes(session)
        all_w = sorted({d["window"] for d in ds})
        prs = window_panes(ds, session, w)
        if (
            prs
            and prs[0]["state"] == "pet"
            and all(d["state"] == "pet" or is_shell(d) for d in prs)
            and (len(all_w) > 1)
        ):
            tm("kill-window", "-t", f"={session}:{w}")
            out.append(f"window {session}:{w} closed")
    return out
