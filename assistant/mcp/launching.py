"""The work behind assistant_launch."""

import os
import re
import shlex
import subprocess
import time
from dataclasses import dataclass, field
from typing import Literal

from dialogs import answer_dialogs
from folder_trust import pretrust
from folders import make_project, project_name, tilde
from launch_command import Command, fresh_command, is_agent_name, keep_shell_after, resume_command
from launch_seat import NotLaunched, Seat, find_seat
from launches import log_launch
from models import LaunchResult
from panes import held_text
from pet_windows import ensure_quarters, new_session_with_pet
from pets import fix_pets, free_pet, pet_command
from project_lookup import ProjectMatch, resolve_project
from settings import GAME_GUARD, PET_HOME, PROJECTS, TOOLS, log
from times import now_et
from tmux import address, in_tmux, my_session, pane_rows, tm, type_line, window_index
from transcripts import transcript_slug
from windows_terminal import is_on_screen, open_terminal_below, window_line

NEW_PANE = {"process": "", "cwd": "", "agent": "", "state": "", "last_line": "", "words": "a new pane"}


@dataclass
class Started:
    """the pane the agent was started in"""

    pane_id: str
    held: dict
    how: str  # the note's words for it
    pet_pane: str = ""  # of a window made for it
    new_session: str = ""
    terminal: dict = field(default_factory=dict)  # the terminal window opened on the new session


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
    if not is_agent_name(agent):
        raise ValueError(
            "agent must be a name like planner, worker or evaluator; example: "
            'assistant_launch(agent="planner", project="a new badminton simulator")'
        )
    match = resolve_project(project)
    if match.note:
        return _not_launched(match, done=False, candidates=list(match.candidates), note=match.note)
    folder = match.path or os.getcwd()
    flag_list = shlex.split(flags or "")
    command = (resume_command if resume else fresh_command)(agent, prompt, folder, flag_list)
    if command is None:
        return _not_launched(
            match,
            project=folder,
            note=f"no interactive Claude transcript for {tilde(folder)} under "
            f"{tilde(PROJECTS)}/{transcript_slug(folder)}: nothing to resume; start it fresh (assistant_launch without "
            "resume) and say so",
        )
    asked = {"project": folder, "prompt": command.prompt, "command": command.shown}
    if not in_tmux():
        # the command handed back opens with `cd <folder>`, so the folder has to be there
        created = make_project(folder)
        asked["command"] = f"cd {shlex.quote(folder)} && {command.shown}"
        return _not_launched(match, **asked, project_created=created, note="not inside tmux: nothing launched")
    pets_fixed = fix_pets()
    try:
        seat = find_seat(folder, my_session(), session, window, may_take=force is True and confirmed is True)
    except NotLaunched as refusal:
        return _not_launched(match, done=False, **asked, **refusal.fields)
    return _launch_into(seat, command, folder, match, window, pets_fixed)


def _not_launched(match: ProjectMatch, **fields: object) -> LaunchResult:
    return LaunchResult(launched=False, siblings=list(match.siblings), time_et=now_et(), **fields)


def _launch_into(
    seat: Seat, command: Command, folder: str, match: ProjectMatch, window: str, pets_fixed: list[str]
) -> LaunchResult:
    before = _addresses()
    created = make_project(folder)
    trusted = pretrust(folder)
    started = _start(seat, command, folder, window)
    answered = answer_dialogs(started.pane_id)
    pane = address(started.pane_id)
    log_launch(started.pane_id, command.agent, folder, command.shown, held_text(started.held))
    landed = pane.split(":")[0]
    hidden = not started.new_session and landed != my_session() and not is_on_screen(landed)
    note = _note(seat, started, {**trusted, **answered}, pane, _moved_since(before), pets_fixed)
    log.info("launch %s -> %s (%s)", command.agent, pane, note)
    return LaunchResult(
        launched=True,
        done=True,
        pane=pane,
        pane_id=started.pane_id,
        window_created=bool(started.pet_pane),
        resumed=command.resumed,
        pet_pane=address(started.pet_pane) if started.pet_pane else "",
        project=folder,
        project_created=created,
        siblings=list(match.siblings),
        prompt=command.prompt,
        command=command.shown,
        trust={**trusted, **answered},
        trust_answered=answered["trust_answered"],
        note=note,
        time_et=now_et(),
        replaced=seat.replaced,
        session_created=started.new_session,
        window=started.terminal,
        session=landed,
        held=started.held,
        refused=seat.refused,
        took=seat.took,
        reused=command.reused,
        off_screen=f"off screen: session {landed} has no terminal attached" if hidden else "",
        say=_say(seat, command, folder, started, hidden),
    )


def _note(seat: Seat, started: Started, trust: dict, pane: str, moved: list[str], pets_fixed: list[str]) -> str:
    notes = [
        started.how,
        f"replaced {len(seat.replaced)} pane(s) of this project (one agent per project)" if seat.replaced else "",
        f"pre-trust wrote {trust['keys']}" if trust["keys"] else "",
        f"answered the trust dialog in {pane}" if trust["trust_answered"] else "",
        f"WARNING pane addresses changed: {moved}" if moved else "",
        *pets_fixed,
    ]
    return "; ".join(filter(None, notes))


def _say(seat: Seat, command: Command, folder: str, started: Started, hidden: bool) -> str:
    running = f"{project_name(folder)}'s {command.agent} is {'reopened' if command.resumed else 'running'}"
    terminal = started.terminal
    if started.new_session and terminal["placed"]:
        running += " in a new window below yours"
    elif started.new_session and terminal["opened"]:
        why = terminal["note"] or "not placed"
        running += f" in a new terminal window that was not placed below yours ({why})"
    elif started.new_session:
        running += f" in a new session that is not on screen ({terminal['note'] or 'no window opened'})"
    elif hidden:
        running += " in a session no terminal shows"
    took = [f"{seat.took_from} was closed to make room and can be resumed"] if seat.took else []
    return "; ".join([running, *took, *seat.losses])


def _start(seat: Seat, command: Command, folder: str, window: str) -> Started:
    tab_note = ""
    if window == "new-wt" and free_pet():
        title = f"{command.agent}-{os.path.basename(folder)}-{int(time.time()) % 10000}"
        tab, tab_note = _open_tab(re.sub(r"[.:]", "_", title))  # as tmux itself spells a session's name
        if tab:
            pet_pane = tm("display", "-p", "-t", f"={tab}:", "#{pane_id}")
            type_line(pet_pane, pet_command(free_pet()))
            pane_id = _split_window(f"={tab}", command, folder)
            return Started(pane_id, NEW_PANE, f"{tab_note}; created window", pet_pane)
    if seat.kind == "bash":
        type_line(seat.target, f"cd {shlex.quote(folder)} && {command.shown}")
        started = Started(seat.target, seat.held, "used bash slot")
    elif seat.kind == "split":
        started = Started(_split_window(seat.target, command, folder), NEW_PANE, "used split slot")
    else:
        session, pet_pane = new_session_with_pet(f"{command.agent}: {os.path.basename(folder)}")
        terminal = open_terminal_below(session)
        pane_id = _split_window(f"={session}:", command, folder)
        started = Started(pane_id, NEW_PANE, window_line(terminal), pet_pane, session, terminal)
    if tab_note:
        started.how = f"{tab_note}; {started.how}"
    return started


def _open_tab(title: str) -> tuple[str, str]:
    """a Windows Terminal tab on a tmux session of that name: (the session or '', the note's words)"""
    guard = subprocess.run([GAME_GUARD], check=False, capture_output=True, text=True)
    if guard.returncode == 0:
        return "", "Windows Terminal tab skipped: " + (guard.stdout.strip() or "a game is running")
    opener = [os.path.join(TOOLS, "term-open.sh"), title, PET_HOME]
    tab = subprocess.run(opener, check=False, capture_output=True, text=True)
    if tab.returncode:
        return "", f"term-open.sh failed ({(tab.stdout + tab.stderr).strip()[:120]}); used a tmux window instead"
    return title, f"Windows Terminal tab {title} opened"


def _split_window(target: str, command: Command, folder: str) -> str:
    """the agent in a new pane of the window, split off its last pane so that the others keep their numbers; then
    the window gets its four quarters"""
    listed = tm("list-panes", "-t", target, "-F", "#{pane_index} #{pane_id}").split("\n")
    _, last = max((int(index), pane_id) for index, pane_id in map(str.split, listed))
    direction = "-h" if len(listed) == 1 else "-v"
    where = ["-t", last, "-c", folder, "-P", "-F", "#{pane_id}"]
    pane_id = tm("split-window", "-d", direction, *where, *keep_shell_after(command))
    if len(listed) > 1:
        tm("select-layout", "-t", target, "tiled")
    ensure_quarters(address(pane_id).split(":")[0], window_index(pane_id))
    return pane_id


def _addresses() -> dict[str, str]:
    return {row["id"]: row["pane"] for row in pane_rows()}


def _moved_since(before: dict[str, str]) -> list[str]:
    now = _addresses()
    return [pane_id for pane_id, pane in before.items() if now.get(pane_id, pane) != pane]
