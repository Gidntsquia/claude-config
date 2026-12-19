"""The rows behind assistant_panes and assistant_projects."""

import os
from typing import Literal

from folders import project_folders
from launches import launch_held
from models import Pane, PanesResult, Project, ProjectsResult, ProjectStep
from panes import is_agent_pane, list_panes
from project_files import read_plan_files
from project_panes import duplicates, duplicates_now
from project_steps import project_step, project_steps
from settings import FILES
from times import now_et, short_time
from tmux import in_tmux, my_session
from wording import and_list

ResponseFormat = Literal["concise", "detailed"]
COUNTS = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}


def read_panes(session: str, response_format: ResponseFormat) -> PanesResult:
    if not in_tmux():
        note = "not inside tmux: no panes to drive"
        return PanesResult(session="", in_tmux=False, time_et=now_et(), panes=[], note=note)
    detailed = response_format == "detailed"
    panes = list_panes(session)
    steps = project_steps(panes)
    held = launch_held()
    for pane in panes:
        pane["held_at_launch"] = "" if pane["state"] in ("pet", "idle-bash") else held.get(pane["id"], "")
    return PanesResult(
        session=my_session(),
        in_tmux=True,
        time_et=now_et(),
        panes=[pane_result(pane, 12 if detailed else 3) for pane in panes],
        note="" if detailed else "tail shows the last 3 lines; response_format='detailed' gives 12",
        status_line=_status_line(steps),
        duplicates=duplicates(panes),
        projects=[ProjectStep(**step) for step in steps],
    )


def pane_result(pane: dict, lines: int) -> Pane:
    """the pane as a tool returns it, with the last `lines` lines of its screen"""
    tail = [line.strip()[:240] for line in pane["tail"][-lines:]]
    return Pane(**{key: value for key, value in pane.items() if key in Pane.model_fields} | {"tail": tail})


def _status_line(steps: list[dict]) -> str:
    """the status brief: what needs the user, then what runs, what stopped, what finished; empty parts left out"""
    on_user = [step["line"] for step in steps if step["waits_on"] == "the user"]
    others = [step for step in steps if step["waits_on"] != "the user"]
    stopped = [step["line"] for step in others if step["state"] in ("error", "waiting", "trust")]
    finished = [_whose(step) for step in others if step["state"] == "done"]
    parts = []
    if on_user:
        count = COUNTS.get(len(on_user), str(len(on_user)))
        opening = "One thing needs you" if len(on_user) == 1 else f"{count} things need you"
        parts.append(f"{opening}: {'; '.join(on_user)}.")
    running = [step for step in steps if step["state"] == "running"]
    if running:
        parts.append(f"Running: {_running(running)}.")
    if stopped:
        parts.append(f"Stopped: {'; '.join(stopped)}.")
    if finished:
        parts.append(f"Finished: {and_list(finished)}.")
    if steps and not parts:
        parts.append(f"Open and idle: {and_list([_whose(step) for step in steps])}.")
    return "\n".join(parts) or "No agent is open."


def _running(steps: list[dict]) -> str:
    """`shop's worker and blog's planner`, or `shop and blog, both on their workers`"""
    agent = steps[0]["agent"]
    if len(steps) > 1 and agent and all(step["agent"] == agent for step in steps):
        names = and_list([step["name"] for step in steps])
        return f"{names}, {'both' if len(steps) == 2 else 'all'} on their {agent}s"
    return and_list([_whose(step) for step in steps])


def _whose(step: dict) -> str:
    return f"{step['name']}'s {step['agent']}" if step["agent"] else step["name"]


def read_projects(response_format: ResponseFormat) -> ProjectsResult:
    detailed = response_format == "detailed"
    panes = list_panes() if in_tmux() else []
    projects = []
    for repo in project_folders():
        root = os.path.join(os.path.realpath(repo), "")
        inside = [p for p in panes if os.path.join(os.path.realpath(p["cwd"]), "").startswith(root)]
        project = _project(repo, inside)
        if detailed or inside or project.stage != "no-plan":
            projects.append(project)
    hidden = "repos without plans/ and without a pane are hidden; response_format='detailed' shows all"
    return ProjectsResult(
        root=FILES,
        time_et=now_et(),
        projects=projects,
        note="" if detailed else hidden,
        duplicates=duplicates_now() if panes else [],
    )


def _project(repo: str, panes: list[dict]) -> Project:
    files = read_plan_files(repo)
    step = project_step(repo, list(filter(is_agent_pane, panes)), files)
    return Project(
        name=os.path.basename(repo),
        path=repo,
        step=step["stage"],
        next_agent=step["next_agent"],
        waits_on=step["waits_on"],
        sent_back=step["sent_back"],
        stuck=step["stuck"],
        line=step["line"],
        plan_title=files.title,
        criteria_met=files.criteria_met,
        criteria_unmet=files.criteria_unmet,
        notes_newer_than_plan=files.worked > files.planned > 0,
        eval_verdict=files.verdict,
        eval_newer_than_notes=files.evaluated > files.worked,
        panes=[p["id"] for p in panes],
        pane_states=[p["state"] for p in panes],
        stage=files.stage,
        updated=short_time(max(files.planned, files.worked, files.evaluated)),
    )
