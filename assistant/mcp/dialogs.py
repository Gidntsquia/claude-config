"""Answering Claude Code's dialogs in a pane: menus, permission prompts, y/n questions, the folder-trust dialog."""

import re
import time
from typing import NamedTuple

from settings import log
from tmux import press, read_pane, tm, type_line, visible_text

YES, NO = ("yes", "y"), ("no", "n")


class NoSuchAnswer(Exception):
    """the answer fits none of the dialog's options; the message goes into the reply as the reason"""


class Option(NamedTuple):
    number: int
    text: str


def answer_dialog(pane_id: str, pane: dict, answer: str, text: str) -> dict:
    """Take the option `answer` names (a number, yes, no, some of its words, or `free` with `text` for the free-text
    one): {ok, answered: '"question" → option', accepted: the dialog is gone, note}, or {ok: False, reason}."""
    answer = (answer or "").strip().lower()
    before = visible_text(pane_id)
    try:
        if pane["question_kind"] == "yn":
            chosen, note = _answer_yes_no(pane_id, pane, answer), ""
            return {"ok": True, "answered": f'"{pane["question"]}" → {chosen}', "accepted": True, "note": note}
        option = _choose(pane, answer, text)
        if pane["unnumbered"]:
            chosen, note = option.text, _move_cursor_and_enter(pane_id, pane, option)
        elif text and (answer == "free" or option.number == pane["free_option"]):
            chosen, note = text, _type_through(pane_id, option, text)
        else:
            chosen, note = option.text, _press_digit(pane_id, pane, option)
    except NoSuchAnswer as e:
        return {"ok": False, "reason": str(e)}
    now = read_pane(pane_id)
    still_asks = bool(now and now["state"] in ("waiting", "trust") and now["question"] == pane["question"])
    return {
        "ok": True,
        "answered": f'"{pane["question"]}" → {chosen}',
        "accepted": visible_text(pane_id) != before and not still_asks,
        "note": note,
    }


def answer_dialogs(pane_id: str, timeout: float = 20.0) -> dict:
    """After a start: answer the trust, .mcp.json and hooks dialogs with yes until Claude Code's prompt is there, and
    leave every other question to assistant_send: {trust_answered, state, seconds}."""
    start = time.monotonic()
    trust_answered = False
    state = "other"
    while time.monotonic() - start < timeout:
        pane = read_pane(pane_id, 40)
        state = pane["state"] if pane else state
        if not pane or state in ("idle", "done", "waiting", "error"):
            break
        if state != "trust":
            time.sleep(0.5)
            continue
        if not _answer_trust(pane_id, pane):
            break
        trust_answered = True
        time.sleep(0.7)
    return {"trust_answered": trust_answered, "state": state, "seconds": round(time.monotonic() - start, 1)}


def _answer_trust(pane_id: str, pane: dict) -> bool:
    if not pane["options"]:
        press(pane_id, "Enter")  # the old dialog: one choice, `Yes, proceed`
        return True
    # never a blind Enter: the dialog opens with `No, exit` highlighted
    result = answer_dialog(pane_id, pane, "yes", "")
    if not result["ok"]:
        log.warning("trust dialog not answered: %s", result["reason"])
    return result["ok"]


def _choose(pane: dict, answer: str, text: str) -> Option:
    shown = pane["options"]
    options = [_option(line) for line in shown]
    if answer == "free":
        if not pane["free_option"]:
            raise NoSuchAnswer(f"no free-text option in {shown}; answer with a number")
        if not text:
            raise NoSuchAnswer("answer='free' needs text")
        answer = str(pane["free_option"])
    if answer.isdigit():
        hits = [o for o in options if o.number == int(answer)]
        reason = f"no option {int(answer)} in {shown}"
    elif answer in YES + NO:
        word = "yes" if answer in YES else "no"
        hits = [o for o in options if re.match(rf"{word}\b", o.text, re.I)]
        reason = f"no option starting with {word!r} in {shown}"
    else:
        hits = [o for o in options if answer in f"{o.number}. {o.text}".lower()]
        reason = f"answer {answer!r} matches no option in {shown}: pass its number"
    if not hits:
        raise NoSuchAnswer(reason)
    return hits[0]


def _option(line: str) -> Option:
    """`❯ 2. Cat` → (2, 'Cat')"""
    number, text = line.lstrip("❯ ").split(".", 1)
    return Option(int(number), text.strip())


def _answer_yes_no(pane_id: str, pane: dict, answer: str) -> str:
    """a shell's (y/n) line"""
    key = "y" if answer in (*YES, "1") else "n" if answer in (*NO, "2") else ""
    if not key:
        raise NoSuchAnswer(f"answer {answer!r} is not y/n for {pane['question']!r}")
    type_line(pane_id, key)
    time.sleep(0.5)
    return key


def _press_digit(pane_id: str, pane: dict, option: Option) -> str:
    """Claude Code selects and submits on the digit; a dialog that only moves its cursor there gets Enter as well"""
    tm("send-keys", "-t", pane_id, "-l", str(option.number))
    time.sleep(0.6)
    now = read_pane(pane_id)
    if not now or not _cursor_on(now, pane, option):
        return ""
    press(pane_id, "Enter")
    time.sleep(0.35)
    return "digit moved the cursor; Enter sent"


def _type_through(pane_id: str, option: Option, text: str) -> str:
    tm("send-keys", "-t", pane_id, "-l", str(option.number))
    time.sleep(0.6)
    type_line(pane_id, text)
    time.sleep(0.5)
    return f"typed through option {option.number} ({option.text})"


def _move_cursor_and_enter(pane_id: str, pane: dict, option: Option) -> str:
    """a menu without numbers: arrow keys, and Enter only once the cursor is seen on the option"""
    steps = option.number - (pane["highlighted"] or 1)
    press(pane_id, *["Down" if steps > 0 else "Up"] * abs(steps))
    time.sleep(0.3)
    now = read_pane(pane_id)
    if not now or not _cursor_on(now, pane, option):
        raise NoSuchAnswer(
            f"cursor did not reach option {option.number} ({option.text}) in {pane['options']}; nothing confirmed"
        )
    press(pane_id, "Enter")
    time.sleep(0.45)
    return f"cursor moved {abs(steps)} to option {option.number}; Enter sent"


def _cursor_on(now: dict, asked: dict, option: Option) -> bool:
    return (
        now["state"] in ("waiting", "trust")
        and now["question"] == asked["question"]
        and now["highlighted"] == option.number
    )
