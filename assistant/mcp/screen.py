"""What a pane's text says: text in, a dict out; nothing here asks tmux."""

import os
import re

from settings import flag_value


def pet_kind(argv: list[str]) -> str:
    k = flag_value(argv, "--pet") or "squid"
    return "capybara" if k == "capy" else k


ANSI = re.compile(
    r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]"
)  # CSI, OSC (BEL or ST ended), charset
RULE = re.compile(r"^\s*─{8,}")
PROMPT = re.compile(r"^\s*❯\s?(.*)$")
RUNNING = re.compile(r"esc to interrupt|⎿\s+Running…|^\s*[✻✶✳✢·✽⠂⠐⠒⠈⠁⠄⠠⠐]\s\S.*…", re.M)
SPINNER_LINE = re.compile(r"^\s*[✻✶✳✢·✽*]\s.*…", re.M)
TRUST = re.compile(
    r"Do you trust the files|Yes, I trust this folder|Yes, proceed|\.mcp\.json|hooks? (found|approval)|"
    r"Use these hooks|MCP servers? (found|in this project)",
    re.I,
)
WAITING = re.compile(
    r"Enter to (confirm|select)|Esc to cancel|❯\s*1\.\s|Do you want to|Press Enter to continue|"
    r"\(y/n\)|\[y/N\]|\[Y/n\]|Allow (once|always)|Yes, allow",
    re.I,
)
ERROR = re.compile(r"\b429\b|overloaded|rate.?limit|usage limit|API Error|api error", re.I)
USAGE = re.compile(r"usage limit[^\n]*?resets? (?:at|in)\s+([^\n(]+?)(?:\s*\(|\s*$)", re.I)
CLOSING = re.compile(r"^\s*(Without run-agent:\s*)?claude --agent \S+|^\s*/run-agent \S+")
NEXT_LINE = re.compile(r"^\s*(/run-agent\s+(\S+).*)$")
VERDICT = re.compile(r"\bverdict\b", re.I)
DONE_LINE = re.compile(r"^\s*[✻✶✳✢·✽]\s.*·\s*done\b")
# background work after the turn ended: (a) the done line's suffix, (b) the status bar count, (c) transcript lines
BG_DONE = re.compile(
    r"^\s*[✻✶✳✢·✽]\s.*·\s*done\b.*?·\s*(\d+\s+(?:shell|monitor|agent|task)s?(?:,\s*\d+\s+(?:shell|monitor|agent|task)s?)*\s+still running)"
)
BG_BAR = re.compile(r"⏵⏵.*?·\s*(\d+\s+(?:shell|monitor|agent|task)s?(?:,\s*\d+\s+(?:shell|monitor|agent|task)s?)*)\s*$")
BAR_LINE = re.compile(r"⏵⏵")
BG_START = re.compile(r"Monitor started\s*·\s*task\s+(\S+)|running in background|\bstill running\b", re.I)
BG_END = re.compile(r"Monitor event|finished|killed|stopped|completed", re.I)
PET_LINE = re.compile(r"\[f\] feed\s+\[p\] pet")
CLAUDE_UI = re.compile(r"auto mode|shift\+tab to cycle|^\s*❯|esc to interrupt|Claude Code v\d|⏵⏵|─{20,}", re.M)
HEADER_MODEL = re.compile(r"^\s*▝▜██████▀\s+(\S.*?) with (\w+) effort", re.M)
HEADER_AGENT = re.compile(r"^\s*▝▝\s+▝▝\s+@(\S+)", re.M)
STATUS_MODEL = re.compile(r"(Opus|Sonnet|Haiku|Fable)(?: [\d.]+)?", re.I)


def strip_ansi(s: str) -> str:
    return ANSI.sub("", s)


SGR = re.compile(r"\x1b\[([0-9;]*)m")


def _grey(params: list[str], i: int) -> bool | None:
    """True/False when params[i] sets the foreground to a grey / non-grey colour, None when it is not a colour"""
    p = params[i]
    if (
        p in ("90",)
        or p == "38"
        and i + 2 < len(params)
        and params[i + 1] == "5"
        and (params[i + 2] == "8" or 240 <= int(params[i + 2] or 0) <= 250)
    ):
        return True
    if p == "38" and i + 4 < len(params) and params[i + 1] == "2":
        r, g, b = (int(x or 0) for x in params[i + 2 : i + 5])
        return r == g == b and r < 170
    if p in ("39",) or p.startswith("3") and len(p) == 2 or p == "38" or p.startswith("9") and len(p) == 2:
        return False
    return None


def drop_ghost(raw: str) -> tuple[str, str]:
    """(line with ANSI stripped and the autocomplete ghost removed, the ghost text). Claude Code draws its autocomplete /
    suggestion in the ❯ box as dim (SGR 2) or grey text; anything after the ❯ in that style was never typed by the user."""
    kept, ghost = [], []
    dim = grey = after = False
    pos = 0
    for m in re.finditer(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[()][A-Z0-9]", raw):
        chunk = raw[pos : m.start()]
        pos = m.end()
        if chunk:
            if not after and "❯" in chunk:
                a, b = chunk.split("❯", 1)
                kept.append(a + "❯")
                after = True
                chunk = b
            (ghost if after and (dim or grey) else kept).append(chunk)
        sg = SGR.match(m.group(0))
        if not sg:
            continue
        params = sg.group(1).split(";") if sg.group(1) else ["0"]
        i = 0
        while i < len(params):
            p = params[i]
            if p in ("0", ""):
                dim = grey = False
            elif p == "2":
                dim = True
            elif p == "22":
                dim = False
            else:
                g = _grey(params, i)
                if g is not None:
                    grey = g
                if p in ("38", "48"):
                    i += 4 if i + 1 < len(params) and params[i + 1] == "2" else 2
            i += 1
    chunk = raw[pos:]
    if chunk:
        if not after and "❯" in chunk:
            a, b = chunk.split("❯", 1)
            kept.append(a + "❯")
            after = True
            chunk = b
        (ghost if after and (dim or grey) else kept).append(chunk)
    g = "".join(ghost).strip()
    k = "".join(kept)
    if g and not k.rstrip().endswith("❯"):
        k = k.rstrip() + " "  # typed text plus a trailing ghost: keep the typed part
    return k, g


OPTION = re.compile(r"^\s*(❯)?\s{0,3}(\d{1,2})\.\s+(\S.*)$")
MENU_FOOT = re.compile(r"Enter to (select|confirm)|Esc to cancel|Tab to amend|↑/↓ to navigate", re.I)
FREE_OPTION = re.compile(r"type something|^other\b|tell claude what to do|chat about this", re.I)
PERMISSION_Q = re.compile(
    r"Do you want to proceed|Allow (once|always)|Yes, allow|don't ask again|Yes, and|permission", re.I
)
PROCEED_Q = re.compile(r"\b(ready|proceed|continue|go ahead|start|ok to)\b", re.I)
YN_LINE = re.compile(r"\((y/n|Y/n|y/N)\)|\[(y/N|Y/n|y/n)\]", re.I)
CHIP = re.compile(r"^\s*☐|^\s*☑")


def unbox(plain: list[str]) -> list[str]:
    """the same lines with a surrounding `│ … │` box frame removed (the folder-trust dialog draws its options inside one)"""
    out = []
    for l in plain:
        t = l.rstrip()
        if t.startswith("│") and t.endswith("│") and len(t) > 1:
            t = t[1:-1].rstrip()
            if t.startswith(" "):
                t = t[1:]
        out.append(t)
    return out


def read_menu(plain: list[str]) -> dict | None:
    """an AskUserQuestion menu, permission prompt or y/n question on screen (ANSI-stripped lines, ghost text kept).
    Claude Code draws options as `❯ 1. Text` (highlighted) / `  2. Text`, description lines indented below each, then
    `Enter to select · Esc to cancel`; the ❯ input box is not on screen while a dialog is. Returns
    {question, options (['❯ 1. Squid', '2. Cat', …]), highlighted, free_option, kind, start} or None."""
    n = len(plain)
    lo = max(0, n - 45)
    blocks: list[list[tuple[int, str, int, str]]] = []  # (line index, mark, number, text)
    cur: list[tuple[int, str, int, str]] = []
    for i in range(lo, n):
        m = OPTION.match(plain[i])
        if m and int(m.group(2)) == len(cur) + 1:
            cur.append((i, m.group(1) or "", int(m.group(2)), m.group(3).strip()))
            continue
        if cur and (
            not plain[i].strip()
            or plain[i].startswith("    ")
            or RULE.match(plain[i])
            or plain[i].lstrip().startswith("╌")
        ):
            continue  # description line, blank, or the rule before "Chat about this"
        if cur:
            blocks.append(cur)
            cur = []
        if m and int(m.group(2)) == 1:
            cur = [(i, m.group(1) or "", 1, m.group(3).strip())]
    if cur:
        blocks.append(cur)
    yn = None
    for i in range(n - 1, lo - 1, -1):
        if YN_LINE.search(plain[i]):
            yn = i
            break
    block = None
    for b in reversed(blocks):
        if len(b) >= 2 and any(mark for _, mark, _, _ in b):
            block = b
            break
    if block is None:
        arrow = _arrow_list(plain, lo)
        if arrow:
            return arrow
        if yn is not None and not any(PROMPT.match(x) and not OPTION.match(x) for x in plain[yn + 1 :]):
            return {
                "question": plain[yn].strip()[:300],
                "options": ["y", "n"],
                "highlighted": 0,
                "free_option": 0,
                "kind": "yn",
                "start": yn,
                "unnumbered": False,
            }
        return None
    # no live ❯ input box below the menu (a menu in the transcript is finished)
    for x in plain[block[-1][0] + 1 :]:
        if PROMPT.match(x) and not OPTION.match(x):
            return None
    start = block[0][0]
    q: list[str] = []
    for i in range(start - 1, max(lo - 1, start - 14), -1):
        ln = plain[i].strip()
        if RULE.match(plain[i]) or CHIP.match(plain[i]) or ln.startswith(("╭", "╰")):
            break
        if not ln or ln.startswith("╌") or ln.startswith("Tip:") or set(ln) <= set("│ "):
            continue
        q.append(ln.strip("│ ").strip())
    q.reverse()
    question = " | ".join(q)[:400]
    options = [f"{'❯ ' if mark else ''}{num}. {txt}" for _, mark, num, txt in block]
    highlighted = next((num for _, mark, num, _ in block if mark), 0)
    free = next((num for _, _, num, txt in block if FREE_OPTION.search(txt)), 0)
    if PERMISSION_Q.search(question) or any(PERMISSION_Q.search(txt) for _, _, _, txt in block):
        kind = "permission"
    elif PROCEED_Q.search(question) and all(
        re.match(r"^(yes|no|y|n)\b", txt, re.I) or FREE_OPTION.search(txt) for _, _, _, txt in block
    ):
        kind = "proceed"
    else:
        kind = "menu"
    return {
        "question": question,
        "options": options,
        "highlighted": highlighted,
        "free_option": free,
        "kind": kind,
        "start": start,
        "unnumbered": False,
    }


VERDICT_OPT = re.compile(r"\b(works|doesn't work|does not work|not what I meant|ship|rerun|replan)\b", re.I)
JUDGEMENT_Q = re.compile(
    r"\b(which|prefer|choose|pick|style|design|layout|theme|colou?r|name|idea|option|approach|direction|look)\b", re.I
)


def is_judgement(kind: str, question: str, options: list[str], agent: str) -> bool:
    """a menu the user wants to answer: an evaluator's verdict (Works / Doesn't work / Not what I meant), or a planner's
    or evaluator's choice between ideas (which / prefer / style / design…). Permission and trust dialogs are mechanics and not a
    judgement; a proceed or y/n question is the user's (an evaluator's "Ready for me to move windows and start?"). The PreToolUse hook blocks assistant_send(answer=) on a judgement row."""
    if kind in ("proceed", "yn"):
        return True  # "Ready for me to move windows and start?": the user is at the desk or is not, only they know
    if kind != "menu":
        return False
    opts = " ".join(options)
    if sum(1 for o in options if VERDICT_OPT.search(o)) >= 2:
        return True
    return agent in ("planner", "evaluator") and bool(JUDGEMENT_Q.search(question) or JUDGEMENT_Q.search(opts))


ARROW_OPT = re.compile(r"^\s{0,3}(❯)?\s{1,4}(\S.*)$")


def _arrow_list(plain: list[str], lo: int) -> dict | None:
    """an unnumbered dialog: `❯ No, exit` / `  Yes, I trust this folder` straight above `Enter to confirm · Esc to cancel`
    (the folder-trust dialog since Claude Code 2.1). Options get numbers in screen order ('❯ 1. No, exit', '2. Yes, …');
    answer_dialog moves the cursor with Up/Down. The highlighted one may be No: nobody presses a blind Enter here."""
    n = len(plain)
    foot = next((i for i in range(n - 1, lo - 1, -1) if MENU_FOOT.search(plain[i])), None)
    if foot is None:
        return None
    if any(PROMPT.match(x) and not OPTION.match(x) for x in plain[foot + 1 :]):
        return None
    rows: list[tuple[int, str, str]] = []
    i = foot - 1
    while i >= lo and len(rows) < 6:
        ln = plain[i]
        if not ln.strip():
            if rows:
                break
            i -= 1
            continue
        m = ARROW_OPT.match(ln)
        if not m or RULE.match(ln) or len(m.group(2)) > 80:
            break
        rows.append((i, m.group(1) or "", m.group(2).strip()))
        i -= 1
    rows.reverse()
    if len(rows) < 2 or not any(mark for _, mark, _ in rows):
        return None
    start = rows[0][0]
    q: list[str] = []
    for j in range(start - 1, max(lo - 1, start - 14), -1):
        ln = plain[j].strip()
        if RULE.match(plain[j]) or CHIP.match(plain[j]) or ln.startswith(("╭", "╰")):
            break
        if not ln or ln.startswith("╌") or set(ln) <= set("│ "):
            continue
        q.append(ln.strip("│ ").strip())
    q.reverse()
    options = [f"{'❯ ' if mark else ''}{k + 1}. {txt}" for k, (_, mark, txt) in enumerate(rows)]
    highlighted = next((k + 1 for k, (_, mark, _) in enumerate(rows) if mark), 0)
    return {
        "question": " | ".join(q)[:400],
        "options": options,
        "highlighted": highlighted,
        "free_option": 0,
        "kind": "menu",
        "start": start,
        "unnumbered": True,
    }


def classify(text: str, procs: list[tuple[str, str, list[str]]]) -> dict:
    """state and message facts for one pane from its captured text (ANSI kept, so the ❯ box's dim autocomplete ghost
    can be told from typed text) and process tree. Text decides the state (fake panes in tests print captured
    screens); processes name agent/model when the screen does not."""
    ghosts: dict[int, str] = {}
    clean = []
    for i, rl in enumerate(text.split("\n")):
        if "❯" in rl and "\x1b" in rl:
            c, g = drop_ghost(rl)
            if g:
                ghosts[i] = g
            clean.append(c)
        else:
            clean.append(strip_ansi(rl))
    plain = [strip_ansi(rl).rstrip() for rl in text.split("\n")]  # ANSI stripped, ghost kept: menus read from this
    text = "\n".join(clean)
    comms = [c for _, c, _ in procs]
    claude = next((a for _, c, a in procs if c == "claude" or (a and os.path.basename(a[0]) == "claude")), None)
    lines = [ln.rstrip() for ln in text.split("\n")]
    nb = [ln for ln in lines if ln.strip()]
    out = {
        "agent": "",
        "model": "",
        "process": "",
        "tail": nb,
        "last_message": "",
        "next_line": "",
        "next_agent": "",
        "prompt_text": "",
        "ends_with": "",
        "error": "",
        "reset_text": "",
        "pet": "",
        "has_prompt": False,
        "why": "",
        "suggestion": "",
        "question": "",
        "options": [],
        "highlighted": 0,
        "free_option": 0,
        "question_kind": "",
        "judgement": False,
        "unnumbered": False,
    }
    pet = next(
        (
            a
            for _, c, a in procs
            if c == "terminal-pet" or any(os.path.basename(x) == "terminal-pet" for x in (a or [])[:2])
        ),
        None,
    )
    if pet is not None or (nb and PET_LINE.search(nb[-1])):
        out.update(state="pet", process="terminal-pet", pet=pet_kind(pet or []))
        return out
    looks_claude = bool(CLAUDE_UI.search(text)) or claude is not None
    if not looks_claude:
        shells = {"bash", "zsh", "sh", "fish", "dash"}
        leaf = procs[-1][1] if procs else ""
        others = [c for c in comms if c not in shells]
        out["process"] = leaf or "?"
        # a shell with nothing running is idle-bash; a foreground program (vim, ssh, a build, sleep) counts as running
        out["state"] = "idle-bash" if procs and not others else ("running" if others else "other")
        return out
    out["process"] = "claude"
    if claude:
        out["agent"] = flag_value(claude, "--agent")
        out["model"] = flag_value(claude, "--model", "-m")
        name = flag_value(claude, "--name", "-n")
        if not out["agent"]:
            m = re.match(r"^(\w[\w-]*):", name)
            out["agent"] = m.group(1) if m else ""
        if not out["model"]:
            m = re.search(r"\((\w+)\)\s*$", name)
            out["model"] = m.group(1) if m else ""
    if not out["agent"]:
        m = HEADER_AGENT.search(text)
        out["agent"] = m.group(1) if m else ""
    if not out["model"]:
        m = HEADER_MODEL.search(text)
        if m:
            out["model"] = m.group(1)
        else:
            m = STATUS_MODEL.search(nb[-2] if len(nb) >= 2 else (nb[-1] if nb else ""))
            out["model"] = m.group(0) if m else ""
    last12 = "\n".join(nb[-12:])
    # trust and other dialogs come before everything: they block the pane
    if TRUST.search(last12) and (WAITING.search(last12) or "❯ 1." in last12):
        out["state"] = "trust"
        menu = read_menu(plain) or read_menu(unbox(plain))  # the folder-trust dialog is drawn inside a │ box
        if menu:
            out.update(
                question=menu["question"],
                options=menu["options"],
                highlighted=menu["highlighted"],
                free_option=menu["free_option"],
                question_kind="trust",
                unnumbered=menu.get("unnumbered", False),
            )
        return out
    # an AskUserQuestion menu / permission prompt / y-n question replaces the ❯ box: waiting, never idle (boxed or not)
    menu = read_menu(plain) or read_menu(unbox(plain))
    if menu:
        out["state"] = "waiting"
        out.update(
            question=menu["question"],
            options=menu["options"],
            highlighted=menu["highlighted"],
            free_option=menu["free_option"],
            question_kind=menu["kind"],
            unnumbered=menu.get("unnumbered", False),
        )
        out["tail"] = [ln for ln in plain[: menu["start"]] if ln.strip()]
        return out
    # the input box: the last `❯` line sitting between two rules; the transcript is everything above the upper rule
    rules = [i for i, ln in enumerate(lines) if RULE.match(ln)]
    box_i = None
    for i in range(len(lines) - 1, -1, -1):
        if PROMPT.match(lines[i]) and any(r < i for r in rules) and any(r > i for r in rules):
            box_i = i
            break
    if box_i is None:
        if WAITING.search(last12):
            out["state"] = "waiting"
        elif RUNNING.search(last12):
            out["state"] = "running"
        elif ERROR.search(last12):
            out["state"] = "error"
            out["error"] = _error_text(nb[-12:])
        else:
            out["state"] = "other"
        return out
    upper = max([r for r in rules if r < box_i], default=box_i)
    transcript = [ln for ln in lines[:upper] if ln.strip()]
    below = "\n".join(lines[box_i + 1 :])
    out["prompt_text"] = PROMPT.match(lines[box_i]).group(1).strip()
    out["suggestion"] = ghosts.get(box_i, "")
    out["has_prompt"] = True
    out["tail"] = transcript
    recent = "\n".join(transcript[-12:])
    # a spinner anywhere recent means running, even with a ❯ prompt on screen
    if SPINNER_LINE.search(recent) and not any(DONE_LINE.match(x) for x in transcript[-2:]) or RUNNING.search(recent):
        if not any(DONE_LINE.match(x) for x in transcript[-1:]):
            out["state"] = "running"
            return out
    if (
        WAITING.search(recent)
        and not any(CLOSING.match(x) for x in transcript[-4:])
        and not any(DONE_LINE.match(x) for x in transcript[-2:])
    ):
        out["state"] = "waiting"
        return out
    body = transcript
    for i in range(len(transcript) - 1, -1, -1):
        if DONE_LINE.match(transcript[i]):
            body = transcript[:i]
            break
    last = body[-6:]
    out["last_message"] = "\n".join(last[-3:])
    # the turn ended but background work (shell, monitor, agent, task) will nudge the agent later: running + why
    why = _background(transcript, below)
    if why:
        out["state"], out["why"] = "running", why
        return out
    if ERROR.search(recent) and not any(CLOSING.match(x) for x in last[-3:]):
        out["state"] = "error"
        out["error"] = _error_text(transcript[-12:])
        m = USAGE.search(recent)
        if m:
            out["reset_text"] = m.group(1).strip()
        return out
    closing = any(CLOSING.match(x) for x in last[-3:])
    for x in reversed(last):
        m = NEXT_LINE.match(x)
        if m:
            out["next_line"], out["next_agent"] = m.group(1).strip(), m.group(2)
            break
    verdict = any(VERDICT.search(x) for x in last[-4:])
    if out["prompt_text"] == "" and (closing or verdict):
        out["state"] = "done"
        out["ends_with"] = "closing-lines" if closing else "eval-verdict"
    else:
        out["state"] = "idle"
    return out


def _background(transcript: list[str], below: str) -> str:
    """why-text when the pane's turn has ended but background work is still running, else ''. Signals, any one
    suffices: (a) the latest `✻ … · done H:MM · N shell, N monitor still running` line, verbatim suffix; (b) the
    status bar `⏵⏵ … · N shell, N monitor` (verbatim count); (c) a transcript line that started a background item
    (`Monitor started · task X`, `running in background`, `… still running`) with no later line ending it
    (`Monitor event`/`finished`/`killed`/`stopped` naming the same task) — only when no status bar is visible, since
    a visible bar without a count means everything ended."""
    for ln in reversed(transcript):
        if DONE_LINE.match(ln):
            m = BG_DONE.match(ln)
            if m:
                return m.group(1).strip()
            break
    bar = next((ln for ln in below.split("\n") if BAR_LINE.search(ln)), None)
    if bar is not None:
        m = BG_BAR.search(bar.rstrip())
        return m.group(1).strip() if m else ""
    for i in range(len(transcript) - 1, -1, -1):
        m = BG_START.search(transcript[i])
        if not m:
            continue
        task = m.group(1)
        later = transcript[i + 1 :]
        if task and any(BG_END.search(x) and task in x for x in later):
            return ""
        if not task and any(BG_END.search(x) for x in later):
            return ""
        return re.sub(r"\s+", " ", transcript[i].strip().lstrip("●○◐◑ ").strip())[:120]
    return ""


def _error_text(lines: list[str]) -> str:
    for ln in reversed(lines):
        if ERROR.search(ln):
            return re.sub(r"\s+", " ", ln.strip())[:200]
    return ""
