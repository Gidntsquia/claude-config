"""The agent panes of each project, and the projects that have more than one open."""

import os

from folders import project_name, repo_root
from panes import is_agent_pane, list_panes
from tmux import tm
from wording import and_list, with_article


def project_panes(panes: list[dict], folder: str) -> list[dict]:
    return panes_by_project(panes).get(repo_root(folder), [])


def panes_by_project(panes: list[dict]) -> dict[str, list[dict]]:
    """{project folder: its agent panes}, in pane order"""
    groups: dict[str, list[dict]] = {}
    for pane in panes:
        if is_agent_pane(pane):
            groups.setdefault(repo_root(pane["cwd"]), []).append(pane)
    return groups


def by_activity(panes: list[dict]) -> list[dict]:
    """the longest quiet first"""
    return sorted(panes, key=lambda p: (_last_activity(p), p["session"], p["window"], p["index"]))


def _last_activity(pane: dict) -> float:
    """the mtime of the pane's tty, which every write to the screen updates; 0 when unknown"""
    try:
        return os.stat(tm("display", "-p", "-t", pane["id"], "#{pane_tty}")).st_mtime
    except (RuntimeError, OSError):
        return 0.0


def duplicates(panes: list[dict]) -> list[str]:
    """one sentence per project with several agents open"""
    return [_duplicate_line(by_activity(group)) for group in panes_by_project(panes).values() if len(group) > 1]


def duplicates_now() -> list[str]:
    try:
        return duplicates(list_panes())
    except RuntimeError:
        return []  # a pane closed while they were read


def _duplicate_line(group: list[dict]) -> str:
    """`shop has two agents open: a running worker and an idle planner; the older is the running worker.`"""
    count = {2: "two", 3: "three", 4: "four"}.get(len(group), str(len(group)))
    agents = [f"{p['state']} {p['agent'] or 'agent'}" for p in group]
    name = project_name(group[0]["cwd"])
    listed = and_list([with_article(agent) for agent in agents])
    return f"{name} has {count} agents open: {listed}; the older is the {agents[0]}."
