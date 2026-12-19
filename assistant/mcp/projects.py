"""A project's place in planner, worker, evaluator, from its plan files and its panes."""

import os
import re

from folders import mtime, project_folders, project_name, repo_root, same_dir
from panes import is_agent_pane, list_panes
from settings import FILES, LOG_TSV, run_agent_jobs, run_agent_parse
from tmux import tm
from wording import and_list, with_article


def read_title(path: str) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for ln in f:
                if ln.startswith("#"):
                    return ln.lstrip("#").strip()[:160]
    except OSError:
        pass
    return ""


def criteria_counts(path: str) -> tuple[int, int]:
    """(met, unmet) from WORKER_NOTES.md checkbox lines / 'met' words"""
    met = unmet = 0
    try:
        for ln in open(path, encoding="utf-8", errors="replace"):
            t = ln.strip()
            if (
                re.match(r"^[-*] \[[xX]\]", t)
                or re.match(r"^[-*] .*\b(met|verified|done)\b", t, re.I)
                and not re.search(r"\bnot (met|done|verified)\b", t, re.I)
            ):
                met += 1
            elif re.match(r"^[-*] \[ \]", t) or re.search(r"\bnot (met|done|verified)\b", t, re.I):
                unmet += 1
    except OSError:
        pass
    return met, unmet


def read_verdict(path: str) -> str:
    try:
        for ln in open(path, encoding="utf-8", errors="replace"):
            m = re.search(r"\bverdict\b\s*[:\-—]?\s*(.+)", ln, re.I)
            if m:
                return m.group(1).strip()[:120]
    except OSError:
        pass
    return ""


AGENTS3 = ("planner", "worker", "evaluator")
PAUSED_HEADS = ("Stopped at usage limit", "Waiting")


def _paused(path: str) -> tuple[str, str]:
    """(the paused heading, what the worker waits on) when the last `## ` heading of plans/WORKER_NOTES.md is
    `## Stopped at usage limit` or `## Waiting …`: the worker left on purpose and booked its own relaunch, so the
    project is not ready for its evaluator. ('', '') otherwise."""
    try:
        text = open(os.path.join(path, "plans", "WORKER_NOTES.md"), encoding="utf-8", errors="replace").read()
    except OSError:
        return "", ""
    heads = [(m.start(), m.group(1).strip()) for m in re.finditer(r"^## (.+)$", text, re.M)]
    if not heads or not heads[-1][1].startswith(PAUSED_HEADS):
        return "", ""
    pos, head = heads[-1]
    job = ""
    try:
        for jid in run_agent_jobs.pending():
            j = run_agent_jobs.load(jid)
            if j.get("cwd") and repo_root(j["cwd"]) == repo_root(path):
                job = f"scheduled job #{jid}, which starts its {j.get('agent') or 'worker'} at {run_agent_parse.fmt_et(j['run_at'])}"
                break
    except Exception:  # noqa: BLE001
        job = ""
    if not job:
        m = re.findall(r"scheduled #(\d+)", text[pos:])
        job = (
            f"scheduled job #{m[-1]} (named in its notes; not among the pending jobs now)"
            if m
            else "a relaunch its notes name no job for (assistant_jobs lists what is pending)"
        )
    return head, job


def _verdict_next(v: str) -> str:
    """the agent an EVAL.md verdict calls for: worker, planner, '' (passed) or '?' (not readable)"""
    t = v.lower()
    if re.search(r"re-?run (the )?worker|doesn.?t work|does not work|\bfail|\bfix\b", t):
        return "worker"
    if re.search(r"re-?plan|not what i meant", t):
        return "planner"
    if re.search(r"\bpass|\bworks\b|\baccept|\bship", t):
        return ""
    return "?"


def _sent_back(path: str) -> int:
    """worker starts that followed an evaluator start, counted since the project's last planner start (launches.tsv)"""
    try:
        lines = open(LOG_TSV, encoding="utf-8").read().split("\n")
    except OSError:
        return 0
    n, after_eval = 0, False
    for ln in lines:
        c = ln.split("\t")
        if len(c) < 5 or not same_dir(c[3], path):
            continue
        m = re.search(r"claude --agent (\S+)", c[4]) or re.match(r"\s*/run-agent\s+([\w.-]+)", c[4])
        a = m.group(1).strip("'\"") if m else ""
        if a == "planner":
            n, after_eval = 0, False
        elif a == "evaluator":
            after_eval = True
        elif a == "worker" and after_eval:
            n, after_eval = n + 1, False
    return n


def _file_next(path: str) -> tuple[str, str, bool]:
    """(next agent by the plan files, EVAL verdict when EVAL.md is newest, EVAL.md is newest)"""
    plans = os.path.join(path, "plans")
    tp, tn, te = (mtime(os.path.join(plans, f)) for f in ("PLAN.md", "WORKER_NOTES.md", "EVAL.md"))
    if not tp:
        return "planner", "", False
    if te and te >= tn and te >= tp:
        v = read_verdict(os.path.join(plans, "EVAL.md"))
        return _verdict_next(v), v, True
    if tn > tp:
        return "evaluator", "", False
    return "worker", "", False


def project_step(path: str, panes: list[dict]) -> dict:
    """one project's place in the pipeline, from its plan files and its agent pane (`panes`: its agent panes)"""
    path = repo_root(path)
    name = project_name(path) or path
    nxt, verdict, evaluated = _file_next(path)
    head, job = _paused(path) if nxt == "evaluator" else ("", "")
    back = _sent_back(path)
    panes = by_activity(panes) if panes else []
    d = panes[-1] if panes else None
    agent = (d or {}).get("agent") or ""
    st = (d or {}).get("state", "")
    if d and not agent and st == "done":  # no name on the pane: the closing line says who wrote it
        agent = (
            "evaluator"
            if d.get("ends_with") == "eval-verdict" or d.get("next_agent") == "planner"
            else "worker"
            if d.get("next_agent") == "evaluator"
            else ("evaluator" if evaluated else "planner")
            if d.get("next_agent") == "worker"
            else ""
        )
    who = f"{name}'s {agent or 'agent'}"
    out = {
        "name": name,
        "path": path,
        "agent": agent,
        "state": st,
        "pane_id": (d or {}).get("id", ""),
        "older_panes": [x["id"] for x in panes[:-1]],
        "sent_back": back,
        "stuck": False,
        "verdict": verdict,
        "next_agent": "",
        "waits_on": "",
        "stage": "",
        "line": "",
    }

    def settle(from_evaluator: bool) -> None:
        if nxt == "?":
            out.update(
                stage="evaluator waiting",
                waits_on="the user",
                line=f"{name}'s evaluator left a verdict that names no next step: {verdict or 'none written'}",
            )
        elif nxt == "":
            out.update(
                stage="finished",
                waits_on="nothing",
                line=f"{name} is finished: the evaluator's verdict is {verdict or 'ship'}",
            )
        elif nxt == "worker" and from_evaluator and back >= 2:
            out.update(
                stage="stuck",
                stuck=True,
                waits_on="the user",
                line=f"{name} is stuck: its worker was sent back {back} times and the evaluator sent it back again"
                + (f" ({verdict})" if verdict else ""),
            )
        else:
            out.update(
                stage=f"{nxt} next",
                next_agent=nxt,
                waits_on="the operator",
                line=(f"{who} finished; its {nxt} is next" if d else f"{name} has no agent open; its {nxt} is next"),
            )

    if head and agent in ("worker", "") and st in ("", "done", "idle", "error"):
        how = "stopped at its usage limit" if head.startswith("Stopped") else "waiting on its own relaunch"
        out.update(
            agent=agent or "worker",
            stage="worker paused",
            next_agent="",
            waits_on=job,
            line=f"{name}'s worker is paused ({how}) and comes back with {job}; its evaluator is not next yet",
        )
    elif d is None:
        settle(evaluated)
    elif st == "running":
        out.update(stage=f"{agent or 'agent'} running", waits_on="its agent", line=f"{who} is running")
    elif st in ("waiting", "trust"):
        kind = d.get("question_kind", "")
        if d.get("judgement") or (st == "waiting" and kind not in ("permission", "trust")):
            what = "your verdict" if agent == "evaluator" else "your answer"
            out.update(stage=f"{agent or 'agent'} waiting", waits_on="the user", line=f"{who} is waiting on {what}")
        else:
            what = (
                "a folder-trust prompt"
                if st == "trust" or kind == "trust"
                else "a permission prompt"
                if kind == "permission"
                else "a yes/no prompt"
            )
            out.update(stage=f"{agent or 'agent'} waiting", waits_on="the operator", line=f"{who} is held at {what}")
    elif st == "error":
        err = re.sub(r"\s*Stopped\.?$", "", (d.get("error") or "an API error").strip(" ●•*")).strip(" .")[:80]
        if d.get("reset_text"):
            rt = d["reset_text"].strip(" .")
            line = f"{who} hit the usage limit, which resets at {re.sub(r'^resets?( at)? ', '', rt)}"
        else:
            line = f"{who} stopped on {err}"
        out.update(stage=f"{agent or 'agent'} stopped", waits_on="the operator", line=line)
    else:  # done or idle: the turn is over, the next stage can start
        if st == "done" and d.get("next_agent") in AGENTS3 and not (agent == "evaluator" and evaluated and nxt != "?"):
            nxt = d["next_agent"]
        if st == "idle" and agent == "planner" and nxt == "planner":
            out.update(
                stage="planner waiting",
                waits_on="the user",
                line=f"{who} is open and waiting for you to describe the project",
            )
        elif st == "idle":
            out.update(
                stage=f"{agent or 'agent'} idle",
                next_agent=nxt if nxt in AGENTS3 else "",
                waits_on="the operator",
                line=f"{who} is idle" + (f"; by its plan files the {nxt} is next" if nxt in AGENTS3 else ""),
            )
        else:
            settle(evaluated or agent == "evaluator")
    return out


def project_steps(ds: list[dict]) -> list[dict]:
    """a step row for every project that has an agent pane, in pane order"""
    groups: dict[str, list[dict]] = {}
    for d in ds:
        if is_agent_pane(d):
            groups.setdefault(repo_root(d["cwd"]), []).append(d)
    return [project_step(k, g) for k, g in groups.items()]


STOP = {
    "a",
    "an",
    "the",
    "new",
    "for",
    "of",
    "project",
    "repo",
    "folder",
    "app",
    "in",
    "to",
    "on",
    "my",
    "called",
    "named",
}


def _slug_words(phrase: str) -> tuple[list[str], list[str]]:
    """(idea words, sibling repo paths named in the phrase). Parentheticals name siblings ('same style as archery and
    curling'); a word that prefixes exactly one repo name is a sibling mention."""
    repos = {os.path.basename(r): r for r in project_folders()}
    paren = " ".join(re.findall(r"\(([^)]*)\)", phrase))
    main = re.sub(r"\([^)]*\)", " ", phrase)
    sibs: list[str] = []
    for w in re.findall(r"[A-Za-z0-9]+", paren.lower()):
        hits = [r for n, r in repos.items() if n.lower().split("_")[0].split("-")[0] == w or n.lower() == w]
        if len(hits) == 1 and hits[0] not in sibs:
            sibs.append(hits[0])
    words = [w for w in re.findall(r"[A-Za-z0-9]+", main.lower()) if w not in STOP]
    return words, sibs


def _sep_for(sibs: list[str], words: list[str]) -> str:
    """underscore when the named siblings (or the repos sharing this idea's last word) use underscores, else hyphen"""
    names = [os.path.basename(x) for x in sibs]
    if not names and words:
        names = [os.path.basename(r) for r in project_folders() if os.path.basename(r).lower().endswith(words[-1])]
    if names and all("_" in n or ("-" not in n) for n in names) and any("_" in n for n in names):
        return "_"
    return "-"


def resolve_project(project: str) -> dict:
    """{'path', 'slug', 'siblings', 'exists', 'is_repo', 'candidates', 'note'} for an absolute path or an idea phrase"""
    project = (project or "").strip()
    if not project:
        return {"path": "", "slug": "", "siblings": [], "exists": False, "is_repo": False, "candidates": [], "note": ""}
    if project.startswith(("/", "~")):
        path = os.path.abspath(os.path.expanduser(project))
        return {
            "path": path,
            "slug": os.path.basename(path),
            "siblings": [],
            "exists": os.path.isdir(path),
            "is_repo": os.path.isdir(os.path.join(path, ".git")),
            "candidates": [],
            "note": "",
        }
    words, sibs = _slug_words(project)
    sibnames = {os.path.basename(x) for x in sibs}
    words = [w for w in words if not any(n.lower().startswith(w) for n in sibnames)] or words
    # an existing repo whose name is the phrase itself (either separator) wins
    joined = "".join(words)
    exact = [r for r in project_folders() if re.sub(r"[-_]", "", os.path.basename(r).lower()) == joined]
    if len(exact) == 1:
        return {
            "path": exact[0],
            "slug": os.path.basename(exact[0]),
            "siblings": sibs,
            "exists": True,
            "is_repo": True,
            "candidates": [],
            "note": "existing repo",
        }
    if len(exact) > 1:
        return {
            "path": "",
            "slug": "",
            "siblings": sibs,
            "exists": False,
            "is_repo": False,
            "candidates": exact,
            "note": "two repos spell this idea; ask which one",
        }
    sep = _sep_for(sibs, words)
    slug = sep.join(words) if words else ""
    path = os.path.join(FILES, slug) if slug else ""
    exists = bool(path) and os.path.isdir(path)
    is_repo = exists and os.path.isdir(os.path.join(path, ".git"))
    cands: list[str] = []
    note = ""
    if exists and not is_repo and os.listdir(path):
        cands = [
            path,
            os.path.join(FILES, slug + sep + "2"),
            os.path.join(FILES, ("-" if sep == "_" else "_").join(words)),
        ]
        note = f"{path} exists with unrelated content (not a git repo); ask which folder to use"
    return {
        "path": path,
        "slug": slug,
        "siblings": sibs,
        "exists": exists,
        "is_repo": is_repo,
        "candidates": cands,
        "note": note,
    }


def project_panes(ds: list[dict], path: str) -> list[dict]:
    return [d for d in ds if is_agent_pane(d) and repo_root(d["cwd"]) == repo_root(path)]


def _activity(d: dict) -> float:
    """last activity of a pane: the mtime of its tty (updated on every write to the screen); 0 when unknown"""
    try:
        tty = tm("display", "-p", "-t", d["id"], "#{pane_tty}")
        return os.stat(tty).st_mtime if tty else 0.0
    except (RuntimeError, OSError):
        return 0.0


def by_activity(ds: list[dict]) -> list[dict]:
    """oldest first"""
    return sorted(ds, key=lambda d: (_activity(d), d["session"], d["window"], d["index"]))


def _duplicate_groups(ds: list[dict]) -> list[list[dict]]:
    """agent panes sharing a project folder, each group oldest first (by last activity)"""
    groups: dict[str, list[dict]] = {}
    for d in ds:
        if is_agent_pane(d):
            groups.setdefault(repo_root(d["cwd"]), []).append(d)
    return [by_activity(g) for g in groups.values() if len(g) > 1]


def _dup_line(group: list[dict]) -> str:
    """`worker-building has two agents open: a running worker and an idle planner; the older is the worker.`"""
    n = {2: "two", 3: "three", 4: "four"}.get(len(group), str(len(group)))

    def what(d: dict) -> str:
        return f"{d['state']} {d.get('agent') or 'agent'}"

    return (
        f"{project_name(group[0]['cwd'])} has {n} agents open: "
        + and_list([with_article(what(d)) for d in group])
        + f"; the older is the {what(group[0])}."
    )


def duplicates(ds: list[dict]) -> list[str]:
    return [_dup_line(g) for g in _duplicate_groups(ds)]


def duplicates_or_none(ds: list[dict] | None = None) -> list[str]:
    try:
        return duplicates(ds if ds else list_panes())
    except RuntimeError:
        return []
