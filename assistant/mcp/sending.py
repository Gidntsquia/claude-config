"""The work behind assistant_send."""

import re

from closing import LOSSES, takeover
from dialogs import answer_dialog
from folders import project_name
from launches import last_model, log_launch
from models import SendItem, SendResult
from settings import log
from times import now_et
from tmux import in_tmux, inspect_pane, pane_by_id, type_into


def send(pane_ids: list[str] | str, text: str, enter: bool, allow_running: bool, self: bool, answer: str) -> SendResult:
    if isinstance(pane_ids, str):
        pane_ids = [x for x in re.split(r"[\s,]+", pane_ids) if x]
    if not pane_ids or not isinstance(pane_ids, list) or not all(isinstance(p, str) and p for p in pane_ids):
        raise ValueError(
            "pane_ids must be a non-empty list of pane ids from assistant_panes, e.g. "
            'assistant_send(pane_ids=["%5"], text="/run-agent worker")'
        )
    if not in_tmux():
        raise ValueError("not inside tmux: there is no pane to type into")
    if not text and not answer:
        raise ValueError('text is empty; example: assistant_send(pane_ids=["%5"], text="/run-agent worker")')
    sent, refused, replaced = [], [], []
    LOSSES.clear()
    starts_agent = bool(re.match(r"^\s*/run-agent\b", text))

    def who(row: dict, d: dict | None = None) -> str:
        return f"{project_name(row['cwd'])}'s {(d or row).get('agent') or 'agent'}"

    for pid in pane_ids:
        row = pane_by_id(pid)
        if row is None:
            refused.append(
                SendItem(
                    pane_id=pid, sent=False, reason="no such pane; ids come from assistant_panes (e.g. %5 or 1:1.3)"
                )
            )
            continue
        if starts_agent:
            # R1/R2: a /run-agent line starts an agent in this pane's project — its other panes end first
            _slot, rep, fail = takeover(row["cwd"], keep=row["id"])
            replaced += rep
            if fail:
                refused.append(
                    SendItem(
                        pane_id=row["id"],
                        pane=row["pane"],
                        sent=False,
                        reason=f"not typed: {fail} runs the same project and did not close",
                        say=f"{who(row)} got nothing: the project's other pane did not close",
                    )
                )
                continue
        d = inspect_pane(row)
        note = ""
        if d["state"] in ("waiting", "trust") and (d.get("options") or d.get("question")):
            if not answer:
                refused.append(
                    SendItem(
                        pane_id=row["id"],
                        pane=row["pane"],
                        state_before=d["state"],
                        sent=False,
                        question=d["question"],
                        options=d["options"],
                        reason=f"pane is {d['state']} on a dialog ({d['question_kind']}): {d['question']!r} — options "
                        f"{d['options']}. Pass answer=N / 'yes' / 'free' (+text) to answer it, or quote it to the user",
                        say=f"{who(row, d)} is on a question and took no text",
                    )
                )
                continue
            r = answer_dialog(row["id"], d, answer, text)
            if r["ok"]:
                sent.append(
                    SendItem(
                        pane_id=row["id"],
                        pane=row["pane"],
                        state_before=d["state"],
                        sent=True,
                        accepted=r["accepted"],
                        answered=r["answered"],
                        question=d["question"],
                        options=d["options"],
                        note=r.get("note", ""),
                        say=f"{who(row, d)} had its {'folder-trust' if d['state'] == 'trust' else d.get('question_kind') or 'menu'} prompt answered",
                    )
                )
                log_launch(row["id"], d.get("agent") or "answer", row["cwd"], f"answer {answer}: {text}")
            else:
                refused.append(
                    SendItem(
                        pane_id=row["id"],
                        pane=row["pane"],
                        state_before=d["state"],
                        sent=False,
                        question=d["question"],
                        options=d["options"],
                        reason=r["reason"],
                        say=f"{who(row, d)} did not take the answer: {r['reason'][:80]}",
                    )
                )
            continue
        if d["state"] == "running" and d.get("why"):
            typable, note = True, f"typed into a pane with {d['why']}"
        elif d["state"] == "running" and allow_running:
            typable, note = True, "queued behind the running turn"
        else:
            typable = d["state"] in ("done", "idle") or (d["state"] == "error" and d.get("has_prompt"))
        if not typable:
            why = (
                "; its turn is live (spinner): pass allow_running=True only if the user named this pane"
                if d["state"] == "running"
                else "; only done, idle, running-with-background-work or error panes with a ❯ box take text"
            )
            refused.append(
                SendItem(
                    pane_id=row["id"],
                    pane=row["pane"],
                    state_before=d["state"],
                    sent=False,
                    reason=f"pane is {d['state']}{why}",
                    say=f"{who(row, d)} is {d['state']} and took no text",
                )
            )
            continue
        cleared = d["prompt_text"]  # typed by the user, unsent: Ctrl-U first (a dim suggestion needs no clearing)
        if cleared:
            note = (note + "; " if note else "") + f"cleared: {cleared}"
        line = text
        m = re.match(r"^\s*/run-agent\s+([\w.-]+)\s*((?:\"[^\"]*\"|'[^']*')?)\s*$", text)
        if m:  # R16: no model or effort in the line, so the project's last launch of this agent supplies them
            lm, le, _src = last_model(m.group(1), row["cwd"], transcript=False)
            if lm or le:
                line = " ".join(x for x in (text.strip(), lm, le) if x)
                note = (
                    note + "; " if note else ""
                ) + f"reused {' '.join(x for x in (lm, le) if x)}, this project's last {m.group(1)} (launches.tsv)"
        r = type_into(row["id"], line, enter, clear=bool(cleared))
        proj = project_name(row["cwd"])
        if m:
            clause = f"{proj}'s {m.group(1)} is starting"
        elif text.startswith("Retry:"):
            clause = f"{who(row, d)} was told to retry"
        else:
            clause = f"{who(row, d)} got the line"
        if not r["accepted"] and enter:
            clause = f"{who(row, d)} did not take the line; it is still in its box"
        if cleared:
            clause += f', and your unsent text "{cleared[:80]}" was cleared from its box'
        sent.append(
            SendItem(
                pane_id=row["id"],
                pane=row["pane"],
                state_before=d["state"],
                sent=True,
                accepted=r["accepted"],
                cleared=cleared,
                note=note,
                typed=line if line != text else "",
                say=clause,
            )
        )
        log_launch(row["id"], d.get("agent") or "send", row["cwd"], line)
    log.info("send %r -> sent %d refused %d", text[:60], len(sent), len(refused))
    say = "; ".join([x.say for x in sent + refused if x.say] + LOSSES)
    return SendResult(text=text, sent=sent, refused=refused, replaced=replaced, time_et=now_et(), say=say)
