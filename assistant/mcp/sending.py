"""The work behind assistant_send."""

import re

from closing import takeover
from dialogs import answer_dialog
from folders import project_name
from launches import last_model, log_launch
from models import SendItem, SendResult
from panes import whose
from settings import log
from times import now_et
from tmux import in_tmux, inspect_pane, pane_by_id, type_into

STARTS_AGENT = re.compile(r"^\s*/run-agent\b")
BARE_RUN_AGENT = re.compile(r"^\s*/run-agent\s+([\w.-]+)\s*(?:\"[^\"]*\"|'[^']*')?\s*$")  # names no model or effort


def send(pane_ids: list[str] | str, text: str, enter: bool, allow_running: bool, answer: str) -> SendResult:
    if isinstance(pane_ids, str):
        pane_ids = re.findall(r"[^\s,]+", pane_ids)
    if not pane_ids or not isinstance(pane_ids, list) or not all(isinstance(p, str) and p for p in pane_ids):
        raise ValueError(
            "pane_ids must be a non-empty list of pane ids from assistant_panes, e.g. "
            'assistant_send(pane_ids=["%5"], text="/run-agent worker")'
        )
    if not in_tmux():
        raise ValueError("not inside tmux: there is no pane to type into")
    if not text and not answer:
        raise ValueError('text is empty; example: assistant_send(pane_ids=["%5"], text="/run-agent worker")')
    items: list[SendItem] = []
    replaced: list[str] = []
    losses: list[str] = []
    for pane_id in pane_ids:
        row = pane_by_id(pane_id)
        if row is None:
            reason = "no such pane; ids come from assistant_panes (e.g. %5 or 1:1.3)"
            items.append(SendItem(pane_id=pane_id, sent=False, reason=reason))
            continue
        if STARTS_AGENT.match(text) and _takes_text(inspect_pane(row), allow_running):
            taken = takeover(row["cwd"], keep=row["id"])  # one project has one agent: its other panes end first
            replaced += taken.replaced
            losses += taken.losses
            if taken.stuck:
                items.append(_other_pane_stuck(row, taken.stuck))
                continue
        items.append(_send_to(inspect_pane(row), text, enter, allow_running, answer))
    sent = [item for item in items if item.sent]
    refused = [item for item in items if not item.sent]
    log.info("send %r -> sent %d refused %d", text[:60], len(sent), len(refused))
    say = "; ".join([item.say for item in sent + refused if item.say] + losses)
    return SendResult(text=text, sent=sent, refused=refused, replaced=replaced, time_et=now_et(), say=say)


def _send_to(pane: dict, text: str, enter: bool, allow_running: bool, answer: str) -> SendItem:
    if pane["state"] in ("waiting", "trust") and (pane["options"] or pane["question"]):
        return _answer(pane, text, answer) if answer else _on_a_dialog(pane)
    if answer:
        return _no_dialog(pane, answer)
    if not _takes_text(pane, allow_running):
        return _takes_no_text(pane)
    note = ""
    if pane["state"] == "running":
        note = f"typed into a pane with {pane['why']}" if pane["why"] else "queued behind the running turn"
    return _type(pane, text, enter, note)


def _takes_text(pane: dict, allow_running: bool) -> bool:
    """a running pane does when its turn has ended and only background work goes on (`why`), or on the user's word"""
    if pane["state"] == "running":
        return bool(pane["why"]) or allow_running
    return pane["state"] in ("done", "idle") or (pane["state"] == "error" and pane["has_prompt"])


def _other_pane_stuck(row: dict, stuck: str) -> SendItem:
    return _item(
        row,
        sent=False,
        reason=f"not typed: {stuck} runs the same project and did not close",
        say=f"{project_name(row['cwd'])}'s agent got nothing: the project's other pane did not close",
    )


def _on_a_dialog(pane: dict) -> SendItem:
    return _item(
        pane,
        state_before=pane["state"],
        sent=False,
        question=pane["question"],
        options=pane["options"],
        reason=f"pane is {pane['state']} on a dialog ({pane['question_kind']}): {pane['question']!r} — options "
        f"{pane['options']}. Pass answer=N / 'yes' / 'free' (+text) to answer it, or quote it to the user",
        say=f"{whose(pane)} is on a question and took no text",
    )


def _answer(pane: dict, text: str, answer: str) -> SendItem:
    asked = {"state_before": pane["state"], "question": pane["question"], "options": pane["options"]}
    result = answer_dialog(pane["id"], pane, answer, text)
    if not result["ok"]:
        say = f"{whose(pane)} did not take the answer: {result['reason'][:80]}"
        return _item(pane, **asked, sent=False, reason=result["reason"], say=say)
    log_launch(pane["id"], pane["agent"] or "answer", pane["cwd"], f"answer {answer}: {text}")
    kind = "folder-trust" if pane["state"] == "trust" else pane["question_kind"] or "menu"
    return _item(
        pane,
        **asked,
        sent=True,
        accepted=result["accepted"],
        answered=result["answered"],
        note=result["note"],
        say=f"{whose(pane)} had its {kind} prompt answered",
    )


def _no_dialog(pane: dict, answer: str) -> SendItem:
    return _item(
        pane,
        state_before=pane["state"],
        sent=False,
        reason=f"pane is {pane['state']} with no dialog on screen for answer={answer!r}; nothing typed",
        say=f"{whose(pane)} has no question open and got no answer",
    )


def _takes_no_text(pane: dict) -> SendItem:
    why = "only done, idle, running-with-background-work or error panes with a ❯ box take text"
    if pane["state"] == "running":
        why = "its turn is live (spinner): pass allow_running=True only if the user named this pane"
    return _item(
        pane,
        state_before=pane["state"],
        sent=False,
        reason=f"pane is {pane['state']}; {why}",
        say=f"{whose(pane)} is {pane['state']} and took no text",
    )


def _type(pane: dict, text: str, enter: bool, note: str) -> SendItem:
    """type the line, over whatever the user left unsent in the box"""
    unsent = pane["prompt_text"]
    line, reused = _with_last_model(text, pane["cwd"])
    accepted = type_into(pane["id"], line, enter, clear=bool(unsent))
    log_launch(pane["id"], pane["agent"] or "send", pane["cwd"], line)
    say = _typed_clause(pane, text)
    if enter and not accepted:
        say = f"{whose(pane)} did not take the line; it is still in its box"
    if unsent:
        say += f', and your unsent text "{unsent[:80]}" was cleared from its box'
    return _item(
        pane,
        state_before=pane["state"],
        sent=True,
        accepted=accepted,
        cleared=unsent,
        note="; ".join(filter(None, [note, f"cleared: {unsent}" if unsent else "", reused])),
        typed=line if line != text else "",
        say=say,
    )


def _with_last_model(text: str, folder: str) -> tuple[str, str]:
    """a /run-agent line that names no model or effort gets those of the project's last launch of that agent: (the
    line, the note about it)"""
    bare = BARE_RUN_AGENT.match(text)
    if not bare:
        return text, ""
    agent = bare.group(1)
    model, effort, _ = last_model(agent, folder, transcript=False)
    words = " ".join(filter(None, [model, effort]))
    if not words:
        return text, ""
    return f"{text.strip()} {words}", f"reused {words}, this project's last {agent} (launches.tsv)"


def _typed_clause(pane: dict, text: str) -> str:
    bare = BARE_RUN_AGENT.match(text)
    if bare:
        return f"{project_name(pane['cwd'])}'s {bare.group(1)} is starting"
    return f"{whose(pane)} {'was told to retry' if text.startswith('Retry:') else 'got the line'}"


def _item(pane: dict, **fields: object) -> SendItem:
    return SendItem(pane_id=pane["id"], pane=pane["pane"], **fields)
