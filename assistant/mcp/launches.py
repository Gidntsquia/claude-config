"""launches.tsv (what was started where) and Claude Code's transcripts."""

import datetime
import json
import os
import re

from folders import mtime, same_dir
from settings import HOME, LOG_TSV, PROJECTS, flag_value, log
from times import now_et, short_time


def log_launch(pane: str, agent: str, d: str, cmd: str, held: str = "") -> None:
    """append to launches.tsv (time ET, pane, agent, dir, command[, held: what the pane was just before a launch])"""
    try:
        os.makedirs(os.path.dirname(LOG_TSV), exist_ok=True)
        with open(LOG_TSV, "a", encoding="utf-8") as f:
            cols = [now_et(), pane, agent, d, cmd.replace("\t", " ").replace("\n", "⏎")]
            if held:
                cols.append(held.replace("\t", " ").replace("\n", "⏎"))
            f.write("\t".join(cols) + "\n")
    except OSError as e:
        log.warning("launches.tsv: %s", e)


def agent_model(agent: str, cwd: str, flags: list[str]) -> str:
    m = flag_value(flags, "--model", "-m")
    if m:
        return m
    for d in (os.path.join(cwd, ".claude", "agents"), os.path.join(HOME, ".claude", "agents")):
        f = os.path.join(d, agent + ".md")
        try:
            for ln in open(f, encoding="utf-8"):
                if ln.startswith("model:"):
                    return ln.split(":", 1)[1].strip().strip("'\"")
        except OSError:
            continue
    return ""


MODEL_WORD = r"(?:opus|sonnet|haiku|fable|claude-[\w.-]+)"
EFFORT_WORD = r"(?:low|medium|high|xhigh|max)"


def last_model(agent: str, path: str, transcript: bool = True) -> tuple[str, str, str]:
    """(model, effort, source) of the project's last launch of `agent`: the newest launches.tsv row for that folder
    that starts the agent (a `claude --agent <agent>` command or a `/run-agent <agent>` line), else the model of the
    newest transcript when it is that agent's. ('', '', '') when the last launch named none."""
    try:
        lines = open(LOG_TSV, encoding="utf-8").read().split("\n")
    except OSError:
        lines = []
    for ln in reversed(lines):
        c = ln.split("\t")
        if len(c) < 5 or not same_dir(c[3], path):
            continue
        text = c[4]
        m = re.search(r"claude --agent (\S+)(.*)", text)
        if m and m.group(1).strip("'\"") == agent:
            mm = re.search(r"--model[ =]['\"]?([\w.\[\]-]+)", m.group(2))
            me = re.search(r"--effort[ =]['\"]?(\w+)", m.group(2))
            return (mm.group(1) if mm else ""), (me.group(1) if me else ""), "launches.tsv"
        m = re.match(r"\s*/run-agent\s+([\w.-]+)(.*)", text)
        if m and m.group(1) == agent:
            rest = re.sub(r"\"[^\"]*\"|'[^']*'", " ", m.group(2))
            mm = re.search(rf"\b({MODEL_WORD})\b", rest)
            me = re.search(rf"\b({EFFORT_WORD})\b", rest)
            return (mm.group(1) if mm else ""), (me.group(1) if me else ""), "launches.tsv"
    if transcript:
        tr = latest_transcript(path)
        if tr and tr.get("agent") == agent and tr.get("model"):
            return tr["model"], "", "its newest transcript"
    return "", "", ""


def launch_held() -> dict[str, str]:
    """pane id → `<time> <agent> for <project> went into <held>` from the newest launches.tsv row that recorded it"""
    out: dict[str, str] = {}
    try:
        lines = open(LOG_TSV, encoding="utf-8").read().split("\n")[-400:]
    except OSError:
        return out
    for ln in lines:
        c = ln.split("\t")
        if len(c) >= 6 and c[5].strip():
            out[c[1]] = f"{c[0]}: {c[2]} for {os.path.basename(c[3])} went into {c[5]}"[:300]
    return out


def transcript_slug(path: str) -> str:
    """Claude Code's project folder name under ~/.claude/projects: every non-alphanumeric character becomes '-'"""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(path))


def latest_transcript(path: str) -> dict | None:
    """the newest interactive Claude Code transcript for a project folder: {id, agent, model, last_time_et, last_line,
    transcript}; headless runs (`claude -p`: user entries with entrypoint sdk-cli / promptSource sdk) are skipped"""
    folder = os.path.join(PROJECTS, transcript_slug(path))
    try:
        files = sorted(
            (os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".jsonl")), key=mtime, reverse=True
        )
    except OSError:
        return None
    for f in files:
        agent = model = last_ts = last_line = ""
        headless = False
        users = 0
        try:
            with open(f, encoding="utf-8", errors="replace") as fh:
                for ln in fh:
                    try:
                        d = json.loads(ln)
                    except ValueError:
                        continue
                    t = d.get("type")
                    if t == "agent-setting":
                        agent = d.get("agentSetting") or agent
                    elif t == "user":
                        users += 1
                        if d.get("entrypoint") == "sdk-cli" or d.get("promptSource") == "sdk":
                            headless = True
                            break
                        last_ts = d.get("timestamp") or last_ts
                    elif t == "assistant":
                        msg = d.get("message") or {}
                        model = msg.get("model") or model
                        last_ts = d.get("timestamp") or last_ts
                        for c in msg.get("content") or []:
                            if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip():
                                last_line = c["text"].strip().split("\n")[-1][:200]
        except OSError:
            continue
        if headless or not users:
            continue
        et = ""
        if last_ts:
            try:
                et = short_time(datetime.datetime.fromisoformat(last_ts.replace("Z", "+00:00")).timestamp())
            except ValueError:
                et = last_ts
        return {
            "id": os.path.basename(f)[:-6],
            "agent": agent,
            "model": model,
            "last_time_et": et,
            "last_line": last_line,
            "transcript": f,
        }
    return None
