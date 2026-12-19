"""The work behind assistant_layout."""

import re
import time
from typing import Literal

from closing import LOSSES, graceful_close, loss_line
from folders import project_name
from models import LayoutResult, Move, Pane
from panes import (
    THEMES,
    find_pane,
    is_busy,
    is_pet_window,
    is_shell,
    list_panes,
    mention,
    one_pane,
    window_of,
    window_panes,
)
from projects import duplicates_or_none
from quarters import (
    NEW_SESSIONS,
    close_empty_pet_windows,
    ensure_quarters,
    fix_pets,
    join_into,
    list_free_quarters,
    plan_retile,
    tidy_window,
)
from settings import log
from times import now_et
from tmux import canonical_session, in_tmux, last_pane_id, my_session, pane_by_id, pane_rows, self_pane, test_fail, tm
from windows_terminal import window_line
from wording import and_list


def _layout_say(
    said: list[str], moves: list, done: bool, dry: bool, needs_force: bool, reason: str, action: str
) -> str:
    """the reply's clauses for a layout call; pane names and ids are stripped from a failure's reason"""
    parts = list(said)
    moves = [m for m in moves if m.pane_id]
    if moves and done and action != "close":
        parts.append(f"{len(moves)} pane{'s' if len(moves) != 1 else ''} moved")
    if not done and not dry and not needs_force:
        why = re.sub(r"\s*\([\w-]+:\d+\.\d+, %\d+\)", "", reason)
        parts.append("nothing needed moving" if why.startswith("nothing to do") else f"not done: {why}")
    if done and not parts:
        parts.append("the windows are in order")
    return "; ".join(parts + LOSSES)


def change_layout(
    action: Literal["close", "move", "swap", "tidy", "retile", "fill-gaps"],
    target: str,
    to: str,
    slot: str,
    other: str,
    force: bool,
    include_self: bool,
    session: str,
    dry_run: bool,
    confirmed: bool,
    self: bool,
) -> LayoutResult:
    if not in_tmux():
        raise ValueError("not inside tmux: no panes to arrange")
    include_self = include_self or self
    LOSSES.clear()
    said: list[str] = []
    del confirmed  # checked by scripts/hooks/guard.py before the call reaches here
    NEW_SESSIONS.clear()
    ds = list_panes()
    explicit = canonical_session((session or "").strip())
    session = explicit or my_session()
    me = self_pane()
    touched: list[int] = []
    moves: list[Move] = []
    closed: list[str] = []
    skipped_self = ""
    ambiguous: list[str] = []
    touched_sessions: set[str] = set()

    pets: list[str] = []

    def res(done: bool, reason: str = "", needs_force: bool = False, dry: bool = False) -> LayoutResult:
        panes = []
        fresh = []
        if done or dry:
            try:
                fresh = list_panes()
            except RuntimeError:
                fresh = []
            sess = touched_sessions or {session}
            for d in fresh:
                if d["session"] in sess and (not touched or d["window"] in touched):
                    d = dict(d, tail=[ln.strip()[:240] for ln in d["tail"][-3:]])
                    panes.append(Pane(**{k: v for k, v in d.items() if k in Pane.model_fields}))
        dups = duplicates_or_none(fresh or None)
        dup_said = (
            [x.rstrip(".") + ", and both stay open until a close order names one" for x in dups]
            if action in ("retile", "fill-gaps", "tidy") and not needs_force
            else []
        )
        return LayoutResult(
            action=action,
            done=done,
            dry_run=dry,
            reason=reason,
            moves=moves,
            closed=closed,
            windows=sorted(set(touched)),
            needs_force=needs_force,
            panes=panes,
            time_et=now_et(),
            skipped_self=skipped_self,
            ambiguous=ambiguous,
            sessions=sorted(touched_sessions),
            new_sessions=[window_line(w) for w in NEW_SESSIONS],
            say=_layout_say(said + dup_said, moves, done, dry, needs_force, reason, action),
            duplicates=dups,
            pets=pets,
        )

    def who(pane_id: str) -> str:
        d = next((x for x in ds if x["id"] == pane_id), None)
        if d is None:
            return pane_id
        return (
            f"{project_name(d['cwd'])}'s {d.get('agent') or 'agent'} ({d['name']})"
            if d.get("process") == "claude"
            else f"the {d.get('process') or 'pane'} in {d['name']}"
        )

    def close_one(d: dict, reset: bool) -> None:
        route = graceful_close(d, reset=reset)
        if d.get("process") == "claude":
            said.append(f"{project_name(d['cwd'])}'s {d.get('agent') or 'agent'} is closed")
            if loss_line(d):
                LOSSES.append(loss_line(d))
        closed.append(f"{mention(d)} {'reset' if reset else 'closed'} ({route})")
        touched_sessions.add(d["session"])
        log.info("layout %s %s (%s)", "reset" if reset else "close", d["id"], route)

    if action == "close":
        is_win = re.match(
            r"^(?:[\w-]+:)?\d+$|^window\s+\d+|^(?:the\s+)?(squid|cat|dog|capybara)\s+window", target.strip(), re.I
        )
        if is_win:
            sw = window_of(ds, target, session)
            if sw is None:
                return res(
                    False,
                    f"no window {target!r}"
                    + (f" in session {session}" if explicit else "")
                    + "; windows come from assistant_panes (session:window)",
                )
            s, win = sw
            prs = [d for d in ds if d["session"] == s and d["window"] == win]
            busy = [d for d in prs if is_busy(d) or d["state"] == "trust"]
            if busy and not force:
                return res(
                    False,
                    "window %s:%d has %s; an order that names the window is the yes: force=True, confirmed=True, and say what was cut off"
                    % (
                        s,
                        win,
                        ", ".join(f"{mention(d)} {d['state']}" + (f" — {d['why']}" if d["why"] else "") for d in busy),
                    ),
                    needs_force=True,
                )
            mine = next((d for d in prs if d["id"] == me), None)
            if mine and not include_self:
                skipped_self = f"left my own pane alone: {mention(mine)}"
            for d in [d for d in prs if d["state"] != "pet" and d is not mine and not is_shell(d)]:
                close_one(d, reset=False)
            rest = [r for r in pane_rows(s) if r["window"] == win]
            if mine and not include_self:
                touched = [win]
                touched_sessions.add(s)
                if rest and len(rest) > 1:
                    ensure_quarters(s, win)
                return res(True)
            if rest:
                left = {r["id"] for r in rest}
                for d in prs:  # pets and idle shells go with the window: name each
                    if d["id"] in left and d is not mine:
                        closed.append(f"{mention(d)} closed (window)")
                tm("kill-window", "-t", f"={s}:{win}")
            n_windows = len({d["window"] for d in ds if d["session"] == s})
            closed.append(f"window {s}:{win} closed" + (f" (session {s} gone)" if n_windows == 1 else ""))
            said.append("the window is closed")
            if mine and include_self:
                closed.append(f"{mention(mine)} closed (window, last)")
            touched = []
            touched_sessions.add(s)
            log.info("layout close window %s:%d", s, win)
            still = [r for r in pane_rows(s) if r["window"] == win]
            return res(not still, "" if not still else f"window {s}:{win} is still there")
        d = find_pane(ds, target, session)
        if isinstance(d, list):
            ambiguous = [
                f"{mention(x)} — {x['agent'] or x['process']}: {project_name(x['cwd'])}, {x['state']}" for x in d
            ]
            return res(
                False,
                f"{target!r} matches {len(d)} panes: settle it from the order and the panes, else one AskUserQuestion",
            )
        if d is None:
            return res(
                False, f"no pane {target!r}: use %id, session:window.pane or 'name in <window>' from assistant_panes"
            )
        if d["state"] == "pet":
            return res(False, f"{mention(d)} is the window's pet: never closed alone (close the window instead)")
        if (is_busy(d) or d["state"] == "trust") and not force:
            return res(
                False,
                f"{mention(d)} is {d['state']}"
                + (f" — {d['why']}" if d["why"] else "")
                + f"; last line: {d['tail'][-1][:160] if d['tail'] else ''}. An order that names it is the yes: force=True, confirmed=True, and say what was cut off",
                needs_force=True,
            )
        if d["id"] == me and not include_self:
            return res(
                False,
                f"{mention(d)} is my own pane: this closes me too. Ask yes/no once (only if the order named "
                f"me outright), then include_self=True; in a sweep it is skipped",
            )
        s, win = d["session"], d["window"]
        if d["id"] == me:
            closed.append(f"{mention(d)} closed (exit, last)")
            touched_sessions.add(s)
            tm("send-keys", "-t", d["id"], "Escape")
            tm("send-keys", "-t", d["id"], "C-u")
            tm("send-keys", "-t", d["id"], "-l", "/exit")
            tm("send-keys", "-t", d["id"], "Enter")
            touched = [win]
            return res(True)
        prs = window_panes(ds, s, win)
        reset = is_pet_window(ds, s, win) and len(prs) <= 4
        if d["state"] == "idle-bash" and reset:
            return res(False, f"{mention(d)} is already an idle shell (an empty quarter); nothing to close")
        close_one(d, reset=reset)
        touched = [win]
        if [r for r in pane_rows(s) if r["window"] == win]:
            ensure_quarters(s, win)
        ok = True
        if reset:
            ok = False
            for _ in range(12):  # a real login shell takes a moment to print its prompt
                fresh = next((x for x in list_panes(s) if x["id"] == d["id"]), None)
                ok = bool(fresh and fresh["state"] == "idle-bash")
                if ok:
                    break
                time.sleep(0.25)
        return res(ok, "" if ok else f"{mention(d)} did not come back as an idle shell")

    if action == "swap":
        a, b = one_pane(ds, target, session), one_pane(ds, other, session)
        if a is None or b is None:
            return res(False, f"unknown or ambiguous pane: {target!r} / {other!r}")
        if a["state"] == "pet" or b["state"] == "pet":
            return res(False, "a pet pane is never swapped")
        if a["id"] == b["id"]:
            return res(False, "same pane twice")
        mine = self_pane()
        if mine in (a["id"], b["id"]) and not (include_self or self):
            x = a if a["id"] == mine else b
            return res(
                False,
                f"{mention(x)} is the assistant's own pane (this conversation runs there): swap with another "
                f"done or idle quarter of that window instead",
            )
        tm("swap-pane", "-d", "-s", a["id"], "-t", b["id"])
        touched = sorted({a["window"], b["window"]})
        touched_sessions |= {a["session"], b["session"]}
        for x in (a, b):
            tidy_window(x["session"], x["window"])
        fresh = {d["id"]: d for d in list_panes()}
        for x, y in ((a, b), (b, a)):
            nx = fresh.get(x["id"], x)
            moves.append(
                Move(
                    pane_id=x["id"],
                    from_name=x["name"],
                    from_pane=x["pane"],
                    to_name=nx["name"],
                    to_window=nx["window"],
                    line=f"{mention(x)} → {nx['name']} ({nx['pane']})",
                )
            )
        return res(True)

    if action == "move":
        d = one_pane(ds, target, session)
        if d is None:
            return res(False, f"no pane {target!r} (or the name matches several)")
        if d["state"] == "pet":
            return res(False, f"{mention(d)} is the window's pet: never moved")
        if (is_busy(d) or d["state"] == "trust") and not force:
            return res(
                False,
                f"{mention(d)} is {d['state']}; last line: {d['tail'][-1][:160] if d['tail'] else ''}. "
                f"An order that names it is the yes: force=True, confirmed=True, and say what was cut off",
                needs_force=True,
            )
        sw = window_of(ds, to, explicit or d["session"])
        if sw is None:
            return res(
                False,
                f"no window {to!r}"
                + (f" in session {explicit}" if explicit else "")
                + "; e.g. to='2', to='1:2', to='the dog window'",
            )
        s, win = sw
        src_s, src_win = d["session"], d["window"]
        same = (s, win) == (src_s, src_win)
        if same and not slot:
            return res(False, f"{mention(d)} is already in window {s}:{win}; use swap or slot=")
        dest = window_panes(ds, s, win)
        dest_wid = dest[0]["win_id"]
        pet_win = dest[0]["state"] == "pet"
        if slot:
            theme = (
                THEMES.get(dest[0].get("pet") or "squid", THEMES["squid"])
                if pet_win
                else [""] + [x["name"] for x in dest]
            )
            if pet_win and slot == theme[0]:
                return res(
                    False,
                    f"{slot} is the pet's quarter; nothing moved. Window {s}:{win} has the quarters {', '.join(theme[1:])}: pass one of those as slot",
                )
            if slot not in theme[1:]:
                return res(
                    False,
                    f"no quarter named {slot!r} in window {s}:{win}; nothing moved. Its quarters are "
                    f"{', '.join(theme[1:])}: pass one of those as slot, or leave slot empty for the next free one",
                )
        if not same and pet_win and len(dest) >= 4 and not any(is_shell(x) for x in dest[1:]):
            free = list_free_quarters(ds)
            return res(
                False,
                f"window {s}:{win} is full; nothing moved. Free quarters: {and_list(free) if free else 'none'}. "
                f"Move it to one of those, or exchange it with a pane of that window (action='swap')",
            )
        touched_sessions |= {s, src_s}
        nd = None
        try:
            if not same and pet_win:
                join_into(d["id"], s, win)
                ensure_quarters(s, win, keep=d["id"])
            elif not same:
                if test_fail("ASSISTANT_TEST_FAIL_MOVE", d["id"]):
                    raise RuntimeError("tmux join-pane failed: the pane did not move")
                tm("join-pane", "-d", "-s", d["id"], "-t", last_pane_id(s, win))
                tidy_window(s, win)
            fresh = {x["id"]: x for x in list_panes()}
            nd = fresh.get(d["id"])
            if slot and nd and nd["win_id"] == dest_wid and nd["name"] != slot:
                occ = next((x for x in fresh.values() if x["win_id"] == dest_wid and x["name"] == slot), None)
                if occ is not None and occ["state"] != "pet" and occ["id"] != me:
                    tm("swap-pane", "-d", "-s", d["id"], "-t", occ["id"])
                    tidy_window(nd["session"], nd["window"])
                    fresh = {x["id"]: x for x in list_panes()}
                    nd = fresh.get(d["id"])
        except RuntimeError as e:
            row = pane_by_id(d["id"])
            return res(
                False,
                f"the move of {who(d['id'])} failed ({e}); it is {'in ' + row['pane'] if row else 'gone'}. "
                f"Read assistant_panes before any other step",
            )
        if nd is None:
            return res(False, f"{who(d['id'])} is gone after the move; read assistant_panes before any other step")
        landed = nd["win_id"] == dest_wid and (not slot or nd["name"] == slot)
        moves.append(
            Move(
                pane_id=d["id"],
                from_name=d["name"],
                from_pane=d["pane"],
                to_name=nd["name"],
                to_window=nd["window"],
                state=d["state"],
                line=f"{mention(d)} → {nd['name']} ({nd['pane']})",
            )
        )
        touched = sorted({src_win, nd["window"]} if nd["session"] == src_s else {nd["window"]})
        if not landed:
            return res(
                False,
                f"{who(d['id'])} is in {nd['pane']} as {nd['name']}, not {('the ' + slot + ' quarter of ') if slot else ''}"
                f"window {s}:{win}; nothing else was changed. Read assistant_panes before any other step",
            )
        if not same:
            try:  # the source window: closed when only its pet and shells are left
                if [r for r in pane_rows(src_s) if r["window"] == src_win]:
                    closed += close_empty_pet_windows(src_s, [src_win])
                    if [r for r in pane_rows(src_s) if r["window"] == src_win]:
                        ensure_quarters(src_s, src_win)
            except RuntimeError as e:
                said.append(f"the window it left was not put back in order ({e})")
        return res(True)

    if action == "tidy":
        if target.strip():
            sw = window_of(ds, target, session)
            if sw is None:
                return res(False, f"no window {target!r}")
            plan = [sw]
        else:
            sessions = [explicit] if explicit else sorted({d["session"] for d in ds})
            plan = [(s, w) for s in sessions for w in sorted({d["window"] for d in ds if d["session"] == s})]
        for s, w in plan:
            if not [r for r in pane_rows(s) if r["window"] == w]:
                continue
            for line in ensure_quarters(s, w):
                pm = re.search(r"%\d+", line)
                moves.append(
                    Move(
                        pane_id=pm.group(0) if pm else "",
                        from_name="",
                        from_pane="",
                        to_name="",
                        to_window=w,
                        line=line,
                    )
                )
            touched_sessions.add(s)
            if len(plan) == 1:
                touched = [w]
        return res(True)

    # retile (fill-gaps is the same): moves first, then the windows left empty are closed. No agent pane is closed.
    sessions = [explicit] if explicit else sorted({d["session"] for d in ds})

    def plan_all(ds: list[dict]):
        all_moves: list[tuple[str, list[Move], list[int]]] = []
        busy_all: list[Move] = []
        for s in sessions:
            mv, to_close, busy = plan_retile(ds, s)
            all_moves.append((s, mv, to_close))
            busy_all += busy
        short = [
            (s, w)
            for s in sessions
            for w in sorted({d["window"] for d in ds if d["session"] == s})
            if is_pet_window(ds, s, w)
            and len(window_panes(ds, s, w)) != 4
            and w not in next(tc for ss, _, tc in all_moves if ss == s)
        ]
        return all_moves, busy_all, short

    for s in sessions:
        if me and any(
            d["id"] == me
            and d["session"] == s
            and d["window"] > min(x["window"] for x in ds if x["session"] == s)
            and d["state"] != "pet"
            for d in ds
        ):
            skipped_self = "left my own pane alone"
    all_moves, busy_all, short_wins = plan_all(ds)
    moves = [m for _, mv, _ in all_moves for m in mv]
    touched_sessions |= set(sessions)
    if busy_all and not force and not dry_run:
        moves = busy_all
        return res(
            False,
            "retile would move running/waiting panes: "
            + "; ".join(f"{m.from_name} ({m.from_pane}) {m.state} — {m.last_line}" for m in busy_all)
            + ". A move keeps the process running. Retile was the order: call again with force=True, confirmed=True",
            needs_force=True,
        )
    if dry_run:
        touched = sorted({m.to_window for m in moves} | {int(m.from_pane.split(":")[1].split(".")[0]) for m in moves})
        closed = [f"window {s}:{w} would close" for s, _, tc in all_moves for w in tc]
        pets[:] = fix_pets(dry=True)
        return res(
            False,
            "dry run: the moves table shows what would happen"
            if (moves or closed or short_wins or pets)
            else "nothing to do",
            dry=True,
        )
    pets[:] = fix_pets()
    if not moves and not any(tc for _, _, tc in all_moves) and not short_wins:
        if pets:
            return res(True)
        return res(False, "nothing to do: every pet window already has pet + 3 quarters")
    moved: list[Move] = []
    failed: list[str] = []
    pending: list[Move] = []
    for s, mv, to_close in all_moves:
        if failed:  # after a failed step nothing further is moved or closed
            pending += mv
            continue
        for i, m in enumerate(mv):
            src_win = int(m.from_pane.split(":")[1].split(".")[0])
            try:
                join_into(m.pane_id, s, m.to_window)
                if [r for r in pane_rows(s) if r["window"] == src_win]:
                    tidy_window(s, src_win)
                row = pane_by_id(m.pane_id)
                if row is None:
                    raise RuntimeError("the pane is gone")
                if (row["session"], row["window"]) != (s, m.to_window):
                    raise RuntimeError(f"it is in {row['pane']}, not in window {s}:{m.to_window}")
            except RuntimeError as e:
                failed.append(f"{who(m.pane_id)} ({e})")
                pending += mv[i + 1 :]
                break
            moved.append(m)
            touched += [src_win, m.to_window]
        if failed:
            continue
        try:
            closed += close_empty_pet_windows(s, to_close)
            for w in sorted({d["window"] for d in list_panes(s)}):
                if is_pet_window(list_panes(s), s, w):
                    for line in ensure_quarters(s, w):
                        moves.append(Move(pane_id="", from_name="", from_pane="", to_name="", to_window=w, line=line))
        except RuntimeError as e:
            failed.append(f"the windows of session {s} were not put in order ({e})")
    try:
        fresh_by = {x["id"]: x for x in list_panes()}
    except RuntimeError:
        fresh_by = {}
    for m in moved:
        nd = fresh_by.get(m.pane_id)
        if nd:
            m.to_name, m.line = nd["name"], f"{m.from_name} ({m.from_pane}, {m.pane_id}) → {nd['name']} ({nd['pane']})"
    touched = sorted(set(touched)) if len(sessions) == 1 else []
    log.info("layout retile: %d moved, %d failed, closed %s", len(moved), len(failed), closed)
    if failed:
        return res(
            False,
            "; ".join(
                x
                for x in [
                    ("moved: " + and_list([who(m.pane_id) for m in moved])) if moved else "nothing moved",
                    "did not move: " + and_list(failed),
                    ("not attempted: " + and_list([who(m.pane_id) for m in pending])) if pending else "",
                    "no agent pane was closed and nothing further was done",
                ]
                if x
            ),
        )
    return res(True)
