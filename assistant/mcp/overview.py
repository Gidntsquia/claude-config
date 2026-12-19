"""The rows behind assistant_panes and assistant_projects."""

import os
from typing import Literal

from folders import mtime, project_folders
from launches import launch_held
from models import Pane, PanesResult, Project, ProjectsResult, ProjectStep
from panes import is_agent_pane, list_panes
from projects import criteria_counts, duplicates_or_none, project_step, project_steps, read_title, read_verdict
from settings import FILES
from times import now_et, short_time
from tmux import in_tmux, my_session
from wording import and_list


def read_panes(session: str, response_format: Literal["concise", "detailed"]) -> PanesResult:
    if not in_tmux():
        return PanesResult(
            session="", in_tmux=False, time_et=now_et(), panes=[], note="not inside tmux: no panes to drive"
        )
    n = 12 if response_format == "detailed" else 3
    rows = []
    held = launch_held()
    ds = list_panes(session)
    steps = project_steps(ds)
    for d in ds:
        d["held_at_launch"] = held.get(d["id"], "") if d["state"] not in ("pet", "idle-bash") else ""
        d["tail"] = [ln.strip()[:240] for ln in d["tail"][-n:]]
        rows.append(Pane(**{k: v for k, v in d.items() if k in Pane.model_fields}))
    note = "" if response_format == "detailed" else "tail shows the last 3 lines; response_format='detailed' gives 12"
    return PanesResult(
        session=my_session(),
        in_tmux=True,
        time_et=now_et(),
        panes=rows,
        note=note,
        status_line=_status_line(steps),
        duplicates=duplicates_or_none(ds),
        projects=[ProjectStep(**st) for st in steps],
    )


def _status_line(steps: list[dict]) -> str:
    """the status brief: what needs the user, then what runs, what stopped, what finished; empty parts left out"""
    count = {2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six"}
    out = []
    needs = [st["line"] for st in steps if st["waits_on"] == "the user"]
    if len(needs) == 1:
        out.append(f"One thing needs you: {needs[0]}.")
    elif needs:
        out.append(f"{count.get(len(needs), str(len(needs)))} things need you: " + "; ".join(needs) + ".")
    run = [st for st in steps if st["state"] == "running"]
    if run:
        agents = {st["agent"] for st in run}
        if len(run) > 1 and len(agents) == 1 and run[0]["agent"]:
            out.append(
                f"Running: {and_list([st['name'] for st in run])}, {'both' if len(run) == 2 else 'all'} on their {run[0]['agent']}s."
            )
        else:
            out.append(
                "Running: "
                + and_list([f"{st['name']}'s {st['agent']}" if st["agent"] else st["name"] for st in run])
                + "."
            )
    stopped = [
        st["line"] for st in steps if st["waits_on"] != "the user" and st["state"] in ("error", "waiting", "trust")
    ]
    if stopped:
        out.append("Stopped: " + "; ".join(stopped) + ".")
    fin = [st for st in steps if st["waits_on"] != "the user" and st["state"] == "done"]
    if fin:
        out.append(
            "Finished: "
            + and_list([f"{st['name']}'s {st['agent']}" if st["agent"] else st["name"] for st in fin])
            + "."
        )
    return "\n".join(out) or "No agent is open."


def read_projects(response_format: Literal["concise", "detailed"]) -> ProjectsResult:
    pane_map: dict[str, list[tuple[str, str]]] = {}
    agent_map: dict[str, list[dict]] = {}
    if in_tmux():
        for d in list_panes():
            for repo in project_folders():
                if d["cwd"] == repo or d["cwd"].startswith(repo + "/"):
                    pane_map.setdefault(repo, []).append((d["id"], d["state"]))
                    if is_agent_pane(d):
                        agent_map.setdefault(repo, []).append(d)
    rows = []
    for repo in project_folders():
        plans = os.path.join(repo, "plans")
        pl, wn, ev = (os.path.join(plans, f) for f in ("PLAN.md", "WORKER_NOTES.md", "EVAL.md"))
        tp, tn, te = mtime(pl), mtime(wn), mtime(ev)
        met, unmet = criteria_counts(wn)
        if not tp and not tn and not te:
            stage = "no-plan"
        elif te >= tn and te >= tp:
            stage = "evaluated"
        elif tn > tp:
            stage = "worked"
        else:
            stage = "planned"
        st = project_step(repo, agent_map.get(repo, []))
        pr = Project(
            name=os.path.basename(repo),
            path=repo,
            step=st["stage"],
            next_agent=st["next_agent"],
            waits_on=st["waits_on"],
            sent_back=st["sent_back"],
            stuck=st["stuck"],
            line=st["line"],
            plan_title=read_title(pl),
            criteria_met=met,
            criteria_unmet=unmet,
            notes_newer_than_plan=tn > tp > 0,
            eval_verdict=read_verdict(ev),
            eval_newer_than_notes=te > tn,
            panes=[p for p, _ in pane_map.get(repo, [])],
            pane_states=[s for _, s in pane_map.get(repo, [])],
            stage=stage,
            updated=short_time(max(tp, tn, te)),
        )
        if response_format == "detailed" or stage != "no-plan" or pr.panes:
            rows.append(pr)
    note = (
        ""
        if response_format == "detailed"
        else "repos without plans/ and without a pane are hidden; response_format='detailed' shows all"
    )
    return ProjectsResult(
        root=FILES, time_et=now_et(), projects=rows, note=note, duplicates=duplicates_or_none() if in_tmux() else []
    )
