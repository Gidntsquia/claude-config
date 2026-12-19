"""A project's place in planner, worker, evaluator: which agent it has open or needs next, and who it waits on."""

import re
from typing import NamedTuple

from folders import project_name, repo_root
from project_files import PlanFiles, paused_worker, read_plan_files, times_sent_back
from project_panes import by_activity, panes_by_project

AGENTS = ("planner", "worker", "evaluator")
STUCK_AFTER = 2  # times a worker was sent back


class Standing(NamedTuple):
    name: str
    agent: str  # of the newest agent pane
    files: PlanFiles
    sent_back: int

    @property
    def who(self) -> str:
        return f"{self.name}'s {self.agent or 'agent'}"


def project_steps(panes: list[dict]) -> list[dict]:
    """a step for every project that has an agent pane, in pane order"""
    return [project_step(project, group) for project, group in panes_by_project(panes).items()]


def project_step(project: str, panes: list[dict], files: PlanFiles | None = None) -> dict:
    """one project's step, from its plan files and its agent panes"""
    project = repo_root(project)
    files = files or read_plan_files(project)
    *older, pane = by_activity(panes) or [None]
    standing = Standing(project_name(project), _agent_of(pane, files), files, times_sent_back(project))
    return {
        "name": standing.name,
        "path": project,
        "agent": standing.agent,
        "state": pane["state"] if pane else "",
        "pane_id": pane["id"] if pane else "",
        "older_panes": [p["id"] for p in older],
        "sent_back": standing.sent_back,
        "stuck": False,
        "verdict": files.verdict if files.planned and files.evaluation_is_newest else "",
        "next_agent": "",
        **_where_it_stands(project, pane, standing),
    }


def _agent_of(pane: dict | None, files: PlanFiles) -> str:
    """the pane's agent; on a pane that shows no name its closing lines say who wrote them"""
    if pane is None:
        return ""
    if pane["agent"] or pane["state"] != "done":
        return pane["agent"]
    if pane["ends_with"] == "eval-verdict" or pane["next_agent"] == "planner":
        return "evaluator"
    if pane["next_agent"] == "worker":
        return "evaluator" if files.planned and files.evaluation_is_newest else "planner"
    return "worker" if pane["next_agent"] == "evaluator" else ""


def _where_it_stands(project: str, pane: dict | None, standing: Standing) -> dict:
    """{stage, waits_on, line}, and next_agent, agent or stuck where they apply"""
    state = pane["state"] if pane else ""
    files = standing.files
    evaluated = bool(files.planned and files.evaluation_is_newest)
    if files.next_agent == "evaluator" and standing.agent in ("worker", "") and state in ("", "done", "idle", "error"):
        heading, job = paused_worker(project)
        if heading:
            return _paused(standing, heading, job)
    if pane is None:
        return _between_agents(standing, files.next_agent, evaluated, agent_open=False)
    who, stage = standing.who, standing.agent or "agent"
    if state == "running":
        return {"stage": f"{stage} running", "waits_on": "its agent", "line": f"{who} is running"}
    if state in ("waiting", "trust"):
        return {"stage": f"{stage} waiting", **_held_at(pane, standing)}
    if state == "error":
        return {"stage": f"{stage} stopped", "waits_on": "the operator", "line": f"{who} {_stopped_on(pane)}"}
    if state == "idle":
        return _idle(standing)
    follows_files = standing.agent == "evaluator" and evaluated and files.next_agent != "?"
    named = pane["next_agent"] if pane["next_agent"] in AGENTS and not follows_files else files.next_agent
    return _between_agents(standing, named, evaluated or standing.agent == "evaluator", agent_open=True)


def _paused(standing: Standing, heading: str, job: str) -> dict:
    how = "stopped at its usage limit" if heading.startswith("Stopped") else "waiting on its own relaunch"
    return {
        "agent": standing.agent or "worker",
        "stage": "worker paused",
        "waits_on": job,
        "line": f"{standing.name}'s worker is paused ({how}) and comes back with {job}; its evaluator is not next yet",
    }


def _between_agents(standing: Standing, next_agent: str, from_evaluator: bool, agent_open: bool) -> dict:
    """no turn is live: the project is finished, stuck, or the next agent can start"""
    name, verdict, sent_back = standing.name, standing.files.verdict, standing.sent_back
    if next_agent == "?":
        return {
            "stage": "evaluator waiting",
            "waits_on": "the user",
            "line": f"{name}'s evaluator left a verdict that names no next step: {verdict or 'none written'}",
        }
    if not next_agent:
        line = f"{name} is finished: the evaluator's verdict is {verdict or 'ship'}"
        return {"stage": "finished", "waits_on": "nothing", "line": line}
    if next_agent == "worker" and from_evaluator and sent_back >= STUCK_AFTER:
        line = f"{name} is stuck: its worker was sent back {sent_back} times and the evaluator sent it back again"
        return {
            "stage": "stuck",
            "stuck": True,
            "waits_on": "the user",
            "line": line + (f" ({verdict})" if verdict else ""),
        }
    before = f"{standing.who} finished" if agent_open else f"{name} has no agent open"
    return {
        "stage": f"{next_agent} next",
        "next_agent": next_agent,
        "waits_on": "the operator",
        "line": f"{before}; its {next_agent} is next",
    }


def _held_at(pane: dict, standing: Standing) -> dict:
    """a dialog is up: the user's question, or a prompt the operator answers"""
    kind = "trust" if pane["state"] == "trust" else pane["question_kind"]
    if pane["judgement"] or kind not in ("permission", "trust"):
        what = "your verdict" if standing.agent == "evaluator" else "your answer"
        return {"waits_on": "the user", "line": f"{standing.who} is waiting on {what}"}
    prompt = "a folder-trust prompt" if kind == "trust" else "a permission prompt"
    return {"waits_on": "the operator", "line": f"{standing.who} is held at {prompt}"}


def _stopped_on(pane: dict) -> str:
    if pane["reset_text"]:
        when = re.sub(r"^resets?( at)? ", "", pane["reset_text"].strip(" ."))
        return f"hit the usage limit, which resets at {when}"
    error = re.sub(r"\s*Stopped\.?$", "", (pane["error"] or "an API error").strip(" ●•*"))
    return f"stopped on {error.strip(' .')[:80]}"


def _idle(standing: Standing) -> dict:
    next_agent = standing.files.next_agent
    if standing.agent == "planner" and next_agent == "planner":
        line = f"{standing.who} is open and waiting for you to describe the project"
        return {"stage": "planner waiting", "waits_on": "the user", "line": line}
    known = next_agent if next_agent in AGENTS else ""
    return {
        "stage": f"{standing.agent or 'agent'} idle",
        "next_agent": known,
        "waits_on": "the operator",
        "line": f"{standing.who} is idle" + (f"; by its plan files the {known} is next" if known else ""),
    }
