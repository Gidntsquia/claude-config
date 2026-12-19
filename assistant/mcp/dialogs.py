"""Claude Code's dialogs in a pane: answering a menu, and trusting a project folder."""

import json
import os
import re
import tempfile
import time

from screen import strip_ansi
from settings import CLAUDE_JSON, log
from tmux import inspect_pane, pane_by_id, tm


def answer_dialog(pane_id: str, d: dict, answer: str, text: str) -> dict:
    """press the key(s) that answer the dialog on screen: option N as the digit (Claude Code selects and submits on
    it; Enter follows only if the menu is still up with N highlighted), 'free' = the free-text option's digit, then
    `text`, Enter; a (y/n) line gets y/n + Enter. Returns ok, answered ('\"question\" → option'), accepted."""
    opts = d.get("options") or []
    kind = d.get("question_kind") or ""
    a = (answer or "").strip().lower()
    q = d.get("question") or ""
    if kind == "yn":
        key = "y" if a in ("y", "yes", "1") else "n" if a in ("n", "no", "2") else ""
        if not key:
            return {"ok": False, "reason": f"answer {answer!r} is not y/n for {q!r}"}
        tm("send-keys", "-t", pane_id, "-l", key)
        time.sleep(0.15)
        tm("send-keys", "-t", pane_id, "Enter")
        time.sleep(0.5)
        return {"ok": True, "answered": f'"{q}" → {key}', "accepted": True}
    plain = [re.sub(r"^❯\s*", "", o) for o in opts]  # 'N. text'
    n = 0
    if a == "free":
        n = d.get("free_option") or 0
        if not n:
            return {"ok": False, "reason": f"no free-text option in {opts}; answer with a number"}
        if not text:
            return {"ok": False, "reason": "answer='free' needs text"}
    elif a.isdigit():
        n = int(a)
    elif a in ("yes", "no", "y", "n"):
        word = "yes" if a in ("yes", "y") else "no"
        n = next((int(o.split(".")[0]) for o in plain if re.match(rf"^\d+\.\s*{word}\b", o, re.I)), 0)
        if not n:
            return {"ok": False, "reason": f"no option starting with {word!r} in {opts}"}
    else:
        n = next((int(o.split(".")[0]) for o in plain if a in o.lower()), 0)
        if not n:
            return {"ok": False, "reason": f"answer {answer!r} matches no option in {opts}: pass its number"}
    if not any(int(o.split(".")[0]) == n for o in plain):
        return {"ok": False, "reason": f"no option {n} in {opts}"}
    chosen = next(o for o in plain if int(o.split(".")[0]) == n)
    chosen_text = chosen.split(".", 1)[1].strip()
    before = strip_ansi(tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60"))
    note = ""
    if d.get("unnumbered"):
        steps = n - (d.get("highlighted") or 1)
        for _ in range(abs(steps)):
            tm("send-keys", "-t", pane_id, "Down" if steps > 0 else "Up")
            time.sleep(0.15)
        time.sleep(0.3)
        row = pane_by_id(pane_id)
        d2 = inspect_pane(row, 60) if row else {}
        if not (d2 and d2.get("question") == q and d2.get("highlighted") == n):
            return {
                "ok": False,
                "reason": f"cursor did not reach option {n} ({chosen_text}) in {opts}; nothing confirmed",
            }
        tm("send-keys", "-t", pane_id, "Enter")
        time.sleep(0.6)
        note = f"cursor moved {abs(steps)} to option {n}; Enter sent"
        after = strip_ansi(tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60"))
        row = pane_by_id(pane_id)
        d3 = inspect_pane(row, 60) if row else {}
        gone = not (d3 and d3.get("state") in ("waiting", "trust") and d3.get("question") == q)
        return {
            "ok": True,
            "answered": f'"{q}" → {chosen_text}',
            "accepted": bool(after != before and gone),
            "note": note,
        }
    tm("send-keys", "-t", pane_id, "-l", str(n))
    time.sleep(0.6)
    if a == "free" or (n == d.get("free_option") and text):
        tm("send-keys", "-t", pane_id, "-l", text)
        time.sleep(0.2)
        tm("send-keys", "-t", pane_id, "Enter")
        time.sleep(0.5)
        chosen_text = text
        note = f"typed through option {n} ({chosen.split('.', 1)[1].strip()})"
    else:
        row = pane_by_id(pane_id)
        d2 = inspect_pane(row, 60) if row else {}
        if d2 and d2.get("state") in ("waiting", "trust") and d2.get("question") == q and d2.get("highlighted") == n:
            tm("send-keys", "-t", pane_id, "Enter")  # a dialog that only moves the cursor on the digit
            time.sleep(0.5)
            note = "digit moved the cursor; Enter sent"
    after = strip_ansi(tm("capture-pane", "-p", "-J", "-t", pane_id, "-S", "-60"))
    row = pane_by_id(pane_id)
    d3 = inspect_pane(row, 60) if row else {}
    gone = not (d3 and d3.get("state") in ("waiting", "trust") and d3.get("question") == q)
    return {"ok": True, "answered": f'"{q}" → {chosen_text}', "accepted": bool(after != before and gone), "note": note}


def _claude_json_load() -> tuple[str, dict]:
    try:
        raw = open(CLAUDE_JSON, encoding="utf-8").read()
    except OSError:
        return "", {}
    return raw, json.loads(raw)


def pretrust(path: str) -> dict:
    """set projects.<path>.hasTrustDialogAccepted (+ hooks key when the file uses it) with an atomic write after a
    JSON round-trip check; returns what changed"""
    if os.environ.get("ASSISTANT_PRETRUST", "1") == "0":
        return {"pretrusted": False, "keys": [], "note": "ASSISTANT_PRETRUST=0"}
    raw, data = _claude_json_load()
    if not raw:
        return {"pretrusted": False, "keys": [], "note": f"{CLAUDE_JSON} missing or unreadable"}
    if json.loads(json.dumps(data)) != data:
        return {"pretrusted": False, "keys": [], "note": "round-trip check failed; file left alone"}
    projects = data.setdefault("projects", {})
    uses_hooks = any(isinstance(v, dict) and "hasTrustDialogHooksAccepted" in v for v in projects.values())
    entry = projects.setdefault(path, {})
    keys = []
    if entry.get("hasTrustDialogAccepted") is not True:
        entry["hasTrustDialogAccepted"] = True
        keys.append("hasTrustDialogAccepted")
    if uses_hooks and entry.get("hasTrustDialogHooksAccepted") is not True:
        entry["hasTrustDialogHooksAccepted"] = True
        keys.append("hasTrustDialogHooksAccepted")
    if not keys:
        return {"pretrusted": True, "keys": [], "note": "already trusted"}
    indent = 2 if re.match(r"\{\n {2}\S", raw) else None
    out = json.dumps(data, indent=indent, ensure_ascii=False)
    if raw.endswith("\n"):
        out += "\n"
    d = os.path.dirname(CLAUDE_JSON) or "."
    fd, tmp = tempfile.mkstemp(prefix=".claude.json.", dir=d)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(out)
    try:
        os.chmod(tmp, os.stat(CLAUDE_JSON).st_mode & 0o777)
    except OSError:
        pass
    os.replace(tmp, CLAUDE_JSON)
    return {"pretrusted": True, "keys": keys, "note": ""}


def answer_dialogs(pane_id: str, timeout: float = 20.0) -> dict:
    """poll the pane up to `timeout` s: answer trust / .mcp.json / hooks dialogs with their Yes option (cursor moved to
    it; the 2.1 folder-trust dialog highlights `No, exit` by default, so never a blind Enter); a
    permission prompt or AskUserQuestion is left for assistant_send(answer=); stop at a ❯ prompt. Returns trust_answered, final state, seconds."""
    t0 = time.time()
    answered = False
    state = "other"
    while time.time() - t0 < timeout:
        row = pane_by_id(pane_id)
        if row is None:
            break
        d = inspect_pane(row, 40)
        state = d["state"]
        if state == "trust":
            if d.get("options"):
                r = answer_dialog(pane_id, d, "yes", "")
                if not r.get("ok"):
                    log.warning("trust dialog not answered: %s", r.get("reason"))
                    break
            else:
                tm("send-keys", "-t", pane_id, "Enter")  # legacy dialog: only `Yes, proceed` highlighted
            answered = True
            time.sleep(0.7)
            continue
        if state in ("idle", "done", "waiting", "error"):
            break
        time.sleep(0.5)
    return {"trust_answered": answered, "state": state, "seconds": round(time.time() - t0, 1)}
