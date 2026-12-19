"""The work behind assistant_launch."""

import os
import re
import shlex
import subprocess
import time
from typing import Literal

from closing import LAST_TAKEN, LAST_TOOK, LOSSES, cut_off_line, end_pane, takeover
from dialogs import answer_dialogs, pretrust
from folders import make_project, project_name, tilde
from launches import agent_model, last_model, latest_transcript, log_launch, transcript_slug
from models import LaunchResult
from panes import held_before, held_text, list_panes, mention
from projects import project_panes, resolve_project
from quarters import (
    NEW_SESSIONS,
    SHOWN_SESSIONS,
    check_free,
    ensure_quarters,
    finished_pane,
    fix_pets,
    free_pet,
    list_free_quarters,
    new_session_with_pet,
    pet_command,
    pick_slot,
    wrap_command,
)
from settings import GAME_GUARD, PET_HOME, PROJECTS, TOOLS, flag_value, log
from times import now_et
from tmux import attached_sessions, in_tmux, my_session, pane_rows, tm
from windows_terminal import open_terminal_below, window_line
from wording import and_list, with_article


def launch(
    agent: str,
    prompt: str,
    project: str,
    flags: str,
    window: Literal["auto", "new", "new-wt"],
    session: str,
    resume: bool,
    force: bool,
    confirmed: bool,
) -> LaunchResult:
    if not agent or not re.match(r"^[\w.-]+$", agent):
        raise ValueError(
            "agent must be a name like planner, worker or evaluator; example: "
            'assistant_launch(agent="planner", project="a new badminton simulator")'
        )
    flag_list = shlex.split(flags) if flags else []
    res = resolve_project(project)
    if res["candidates"]:
        return LaunchResult(
            launched=False,
            done=False,
            candidates=res["candidates"],
            siblings=res["siblings"],
            note=res["note"],
            time_et=now_et(),
        )
    path = res["path"] or os.getcwd()
    # run-agent's defaults: '.' for worker/evaluator/helper, no prompt argument for the planner (and any other agent)
    full_prompt = prompt if prompt else ("." if agent in ("worker", "evaluator", "helper") else "")
    resumed: dict = {}
    reused = ""
    if resume:
        tr = latest_transcript(path)
        if not tr:
            return LaunchResult(
                launched=False,
                project=path,
                siblings=res["siblings"],
                time_et=now_et(),
                note=f"no interactive Claude transcript for {tilde(path)} under {tilde(PROJECTS)}/{transcript_slug(path)}: "
                f"nothing to resume; start it fresh (assistant_launch without resume) and say so",
            )
        agent = tr["agent"] or agent
        model = tr["model"]
        full_prompt = ""
        cmd = ["claude", "--resume", tr["id"]]
        if agent:
            cmd += ["--agent", agent]
        if model and not flag_value(flag_list, "--model"):
            cmd += ["--model", model]
        cmd += flag_list
        resumed = {k: tr[k] for k in ("id", "agent", "model", "last_time_et", "last_line", "transcript")}
    else:
        if not flag_value(flag_list, "--model") and not flag_value(flag_list, "--effort"):
            lm, le, src = last_model(agent, path)
            add = (["--model", lm] if lm else []) + (["--effort", le] if le else [])
            if add:
                flag_list += add
                reused = f"{' '.join(add)} (from {src}: this project's last {agent})"
        model = agent_model(agent, path, flag_list)
        cmd = ["claude", "--agent", agent]
        if full_prompt:
            cmd.append(full_prompt)
        cmd += flag_list
        if not flag_value(flag_list, "--name", "-n"):
            cmd += ["--name", f"{agent}: {os.path.basename(path)} ({model or 'default'})"]
    shown = " ".join(shlex.quote(x) for x in cmd)
    if not in_tmux():
        # the command handed back starts with `cd <path>`, so the folder has to be there
        return LaunchResult(
            launched=False,
            project=path,
            project_created=make_project(path),
            siblings=res["siblings"],
            prompt=full_prompt,
            command=f"cd {shlex.quote(path)} && {shown}",
            time_et=now_et(),
            note="not inside tmux: nothing launched",
        )
    prefer = session if isinstance(session, str) else ""
    session = my_session()
    NEW_SESSIONS.clear()
    pets_fixed = fix_pets()  # one of each pet before anything is placed
    # R1/R2: one agent per project — the project's other panes end first, the newest one's quarter is the slot
    LAST_TAKEN.clear()
    LAST_TOOK.clear()
    LOSSES.clear()
    take = bool(force is True and confirmed is True)
    proj = project_name(path)
    ds0 = list_panes()
    own = project_panes(ds0, path)
    if own and not take:
        free = list_free_quarters(ds0, path)
        has = and_list([f"{with_article(d['state'] + ' ' + (d.get('agent') or 'agent'))} in {d['name']}" for d in own])
        return LaunchResult(
            launched=False,
            done=False,
            project=path,
            siblings=res["siblings"],
            prompt=full_prompt,
            command=shown,
            time_et=now_et(),
            free_quarters=free,
            say=f"not launched: {proj} already has {has}, and a launch goes only into an empty shell; "
            f"free quarters: {and_list(free) if free else 'none'}",
            note="Instead: when that pane is done or idle and the order is to start this project's next agent, call "
            "again with force=True, confirmed=True (the pane is replaced, its transcript stays resumable). "
            "A running or waiting pane is replaced only when the user's order names it. One project holds "
            "one agent, so the free quarters are for other projects.",
        )
    slot, replaced, fail = takeover(path) if own else ("", [], "")
    if fail:
        return LaunchResult(
            launched=False,
            done=False,
            project=path,
            siblings=res["siblings"],
            prompt=full_prompt,
            command=shown,
            replaced=replaced,
            time_et=now_et(),
            note=f"not launched: {fail} did not close (still not an idle shell); tell the user which pane and its state",
        )
    before = {r["id"]: (r["cwd"], r["pane"]) for r in pane_rows()}
    refused: list[str] = []
    skip: list[str] = []
    held: dict = {}
    took = ""
    if slot:
        kind, target = "bash", slot
        if LAST_TAKEN:
            held = held_before(LAST_TAKEN)
    elif window == "auto":
        kind, target, refused = pick_slot(session, path, prefer)
    else:
        kind, target = "new", ""
    # a shell is read again right before typing: anything that started there since the pick means another pane
    while kind == "bash":
        d, why = check_free(target, path)
        if not why:
            held = held or held_before(d)
            break
        refused.append(f"{mention(d) if d else target}: {why}; nothing typed there")
        skip.append(target)
        held = {}
        kind, target, more = pick_slot(session, path, prefer, tuple(skip))
        refused += [m for m in more if m not in refused]
    if kind == "new" and not free_pet() and not take:
        fin = finished_pane(path)
        return LaunchResult(
            launched=False,
            done=False,
            project=path,
            siblings=res["siblings"],
            prompt=full_prompt,
            command=shown,
            refused=refused,
            time_et=now_et(),
            free_quarters=[],
            say="not launched: every quarter is in use and all four pets have a window; free quarters: none",
            note="Instead: close a finished pane on the user's order (assistant_layout close) and launch again"
            + (
                f", or, when the user's order says to make room, call again with force=True, confirmed=True: "
                f"{mention(fin)}, {project_name(fin['cwd'])}'s {fin['state']} {fin.get('agent') or 'agent'}, would be closed and reused"
                if fin
                else "; no pane is finished, so nothing can be taken"
            ),
        )
    if kind == "new" and not free_pet():
        # all four pets have a window and none has a free quarter: take a finished pane, never a live one
        ds = list_panes()
        fin = finished_pane(path)
        ok = False
        if fin:
            took = cut_off_line(fin)
            LAST_TOOK.update(fin)
            route, ok = end_pane(fin, ds)
            took += f"; {route}"
        if not fin or not ok:
            why = (
                f"{mention(fin)} did not close"
                if fin
                else "all four pet windows are full and no pane is done or idle with an empty box (running, waiting and "
                "trust panes are not taken)"
            )
            return LaunchResult(
                launched=False,
                done=False,
                project=path,
                siblings=res["siblings"],
                prompt=full_prompt,
                command=shown,
                replaced=replaced,
                refused=refused,
                time_et=now_et(),
                note=f"not launched: {why}; say so and name what each window holds",
            )
        kind, target = "bash", fin["id"]
        held = held_before(fin)
    created = make_project(path)
    trust = pretrust(path)
    window_created = False
    pet_pane = ""
    wt_note = ""
    session_created = ""
    win_info: dict = {}
    if window == "new-wt":
        guard = subprocess.run([GAME_GUARD], capture_output=True, text=True)
        if guard.returncode == 0:
            wt_note = "Windows Terminal tab skipped: " + (guard.stdout.strip() or "a game is running") + "; "
        else:
            title = f"{agent}-{os.path.basename(path)}-{int(time.time()) % 10000}"
            r = subprocess.run([os.path.join(TOOLS, "term-open.sh"), title, PET_HOME], capture_output=True, text=True)
            if r.returncode == 0:
                session = title
                wt_note = f"Windows Terminal tab {title} opened; "
                first = tm("display", "-p", "-t", f"={session}:", "#{pane_id}")
                tm("send-keys", "-t", first, "-l", pet_command(free_pet()))
                tm("send-keys", "-t", first, "Enter")
                pet_pane = first
                kind, target = "split", f"={session}"
                window_created = True
            else:
                wt_note = (
                    "term-open.sh failed (" + (r.stdout + r.stderr).strip()[:120] + "); used a tmux window instead; "
                )
    if kind == "bash":
        pane_id = target
        line = f"cd {shlex.quote(path)} && {shown}"
        tm("send-keys", "-t", pane_id, "-l", line)
        time.sleep(0.15)
        tm("send-keys", "-t", pane_id, "Enter")
    else:
        held = {"process": "", "cwd": "", "agent": "", "state": "", "last_line": "", "words": "a new pane"}
        if kind == "new":
            # R5: every pet window is full → a new tmux session with a pet window, shown below the user's terminal
            session, pet_pane = new_session_with_pet(f"{agent}: {os.path.basename(path)}")
            session_created = session
            win_info = open_terminal_below(session)
            target = f"={session}:"
            window_created = True
        # split the window's last pane so existing panes keep their index; pane 2 goes right of the pet, 3–4 tiled
        last = tm("list-panes", "-t", target, "-F", "#{pane_index} #{pane_id}").split("\n")
        last_id = sorted(last, key=lambda x: int(x.split()[0]))[-1].split()[1]
        n = len(last)
        pane_id = tm(
            "split-window",
            "-d",
            "-h" if n == 1 else "-v",
            "-t",
            last_id,
            "-c",
            path,
            "-P",
            "-F",
            "#{pane_id}",
            *wrap_command(shown, cmd),
        )
        if n >= 2:
            tm("select-layout", "-t", target, "tiled")
        win_idx = int(tm("display", "-p", "-t", pane_id, "#{window_index}"))
        ensure_quarters(session, win_idx)  # R1: a pet window always holds pet + 3 quarters (idle shells fill in)
    ans = answer_dialogs(pane_id)
    after = {r["id"]: (r["cwd"], r["pane"]) for r in pane_rows()}
    moved = [k for k, v in before.items() if k in after and after[k][1] != v[1]]
    addr = tm("display", "-p", "-t", pane_id, "#{session_name}:#{window_index}.#{pane_index}")
    log_launch(pane_id, agent, path, shown, held_text(held))
    landed = addr.split(":")[0]
    off = ""
    if session_created and win_info.get("opened"):
        SHOWN_SESSIONS.add(session_created)  # its terminal window was opened by this server: on screen
    if (
        not session_created
        and landed != my_session()
        and landed not in SHOWN_SESSIONS
        and not attached_sessions().get(landed)
    ):
        off = f"off screen: session {landed} has no terminal attached"
    parts = [wt_note.strip("; ")] if wt_note.strip("; ") else []
    parts.append(
        window_line(win_info) if session_created else ("created window" if window_created else f"used {kind} slot")
    )
    if replaced:
        parts.append(f"replaced {len(replaced)} pane(s) of this project (one agent per project)")
    if trust.get("keys"):
        parts.append(f"pre-trust wrote {trust['keys']}")
    if ans["trust_answered"]:
        parts.append(f"answered the trust dialog in {addr}")
    if moved:
        parts.append(f"WARNING pane addresses changed: {moved}")
    parts += pets_fixed
    note = "; ".join(parts)
    log.info("launch %s -> %s (%s)", agent, addr, note)
    say = f"{proj}'s {agent} is {'reopened' if resumed else 'running'}"
    if session_created:
        say += (
            " in a new window below yours"
            if win_info.get("placed")
            else f" in a new terminal window that was not placed below yours ({win_info.get('note') or 'not placed'})"
            if win_info.get("opened")
            else f" in a new session that is not on screen ({win_info.get('note') or 'no window opened'})"
        )
    elif off:
        say += " in a session no terminal shows"
    if took and LAST_TOOK.get("cwd"):
        say += (
            f"; {project_name(LAST_TOOK['cwd'])}'s finished {LAST_TOOK.get('agent') or 'agent'} was closed to make room "
            f"and can be resumed"
        )
    say = "; ".join([say] + LOSSES)
    return LaunchResult(
        launched=True,
        done=True,
        pane=addr,
        pane_id=pane_id,
        window_created=window_created,
        resumed=resumed,
        pet_pane=tm("display", "-p", "-t", pet_pane, "#{session_name}:#{window_index}.#{pane_index}")
        if pet_pane
        else "",
        project=path,
        project_created=created,
        siblings=res["siblings"],
        prompt=full_prompt,
        command=shown,
        trust={**trust, **ans},
        trust_answered=ans["trust_answered"],
        note=note.strip("; "),
        time_et=now_et(),
        replaced=replaced,
        session_created=session_created,
        window=win_info,
        session=landed,
        held=held,
        refused=refused,
        took=took,
        reused=reused,
        off_screen=off,
        say=say,
    )
