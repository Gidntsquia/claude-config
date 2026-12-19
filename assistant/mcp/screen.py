"""What a pane's text says: text in, a dict out; nothing here asks tmux."""

import os
import re

from ansi import drop_ghost, strip_ansi
from menus import PROMPT, RULE, read_menu, unbox
from processes import SHELLS, Process
from settings import flag_value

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
STILL_RUNNING = r"(\d+\s+(?:shell|monitor|agent|task)s?(?:,\s*\d+\s+(?:shell|monitor|agent|task)s?)*"
BACKGROUND_IN_DONE_LINE = re.compile(r"^\s*[✻✶✳✢·✽]\s.*·\s*done\b.*?·\s*" + STILL_RUNNING + r"\s+still running)")
BACKGROUND_IN_BAR = re.compile(r"⏵⏵.*?·\s*" + STILL_RUNNING + r")\s*$")
BACKGROUND_START = re.compile(r"Monitor started\s*·\s*task\s+(\S+)|running in background|\bstill running\b", re.I)
BACKGROUND_END = re.compile(r"Monitor event|finished|killed|stopped|completed", re.I)
PET_LINE = re.compile(r"\[f\] feed\s+\[p\] pet")
CLAUDE_UI = re.compile(r"auto mode|shift\+tab to cycle|^\s*❯|esc to interrupt|Claude Code v\d|⏵⏵|─{20,}", re.M)
HEADER_MODEL = re.compile(r"^\s*▝▜██████▀\s+(\S.*?) with (\w+) effort", re.M)
HEADER_AGENT = re.compile(r"^\s*▝▝\s+▝▝\s+@(\S+)", re.M)
STATUS_MODEL = re.compile(r"(Opus|Sonnet|Haiku|Fable)(?: [\d.]+)?", re.I)
NAME_AGENT = re.compile(r"^(\w[\w-]*):")  # --name "worker: project (sonnet)"
NAME_MODEL = re.compile(r"\((\w+)\)\s*$")


def classify(text: str, processes: list[Process]) -> dict:
    """a pane's state, agent, model, dialog and last words, from its captured text with the colour codes in it. The
    text decides the state; the processes name agent and model, which the screen does not always show."""
    raw = text.split("\n")
    cleaned = [drop_ghost(line) if "❯" in line and "\x1b" in line else (strip_ansi(line), "") for line in raw]
    lines = [line.rstrip() for line, _ in cleaned]
    ghosts = [ghost for _, ghost in cleaned]
    written = [line for line in lines if line.strip()]
    info = {**_blank(), "tail": written}

    pet = next((argv for _, name, argv in processes if _is_pet(name, argv)), None)
    if pet is not None or (written and PET_LINE.search(written[-1])):
        return {**info, "state": "pet", "process": "terminal-pet", "pet": pet_kind(pet or [])}

    claude = next((argv for _, name, argv in processes if _is_claude(name, argv)), None)
    text = "\n".join(lines)
    if claude is None and not CLAUDE_UI.search(text):
        return {**info, **_without_claude([name for _, name, _ in processes])}

    agent, model = _agent_and_model(claude or [], text, written)
    info.update(process="claude", agent=agent, model=model)
    dialog = _dialog([strip_ansi(line).rstrip() for line in raw], "\n".join(written[-12:]))
    return {**info, **(dialog or _claude_state(lines, ghosts, written))}


def pet_kind(argv: list[str]) -> str:
    kind = flag_value(argv, "--pet") or "squid"
    return "capybara" if kind == "capy" else kind


def _blank() -> dict:
    words = "agent model process last_message next_line next_agent prompt_text ends_with error reset_text pet why"
    return {
        **dict.fromkeys(words.split(), ""),
        "suggestion": "",
        "has_prompt": False,
        "question": "",
        "options": [],
        "highlighted": 0,
        "free_option": 0,
        "question_kind": "",
        "judgement": False,
        "unnumbered": False,
    }


def _is_pet(name: str, argv: list[str]) -> bool:
    return name == "terminal-pet" or any(os.path.basename(x) == "terminal-pet" for x in argv[:2])


def _is_claude(name: str, argv: list[str]) -> bool:
    return name == "claude" or bool(argv and os.path.basename(argv[0]) == "claude")


def _without_claude(names: list[str]) -> dict:
    """a shell with nothing running is idle-bash; a foreground program (vim, ssh, a build, sleep) counts as running"""
    if any(name not in SHELLS for name in names):
        state = "running"
    else:
        state = "idle-bash" if names else "other"
    return {"state": state, "process": (names[-1] if names else "") or "?"}


def _first_group(pattern: re.Pattern, text: str) -> str:
    m = pattern.search(text)
    return m.group(1) if m else ""


def _agent_and_model(argv: list[str], text: str, written: list[str]) -> tuple[str, str]:
    """from Claude's flags, else its --name, else its header, else (the model) its status line"""
    name = flag_value(argv, "--name", "-n")
    agent = flag_value(argv, "--agent") or _first_group(NAME_AGENT, name) or _first_group(HEADER_AGENT, text)
    model = flag_value(argv, "--model", "-m") or _first_group(NAME_MODEL, name) or _first_group(HEADER_MODEL, text)
    if not model:
        status = STATUS_MODEL.search("".join(written[-2:][:1]))
        model = status.group(0) if status else ""
    return agent, model


def _dialog(plain: list[str], bottom: str) -> dict | None:
    """a trust dialog, menu, permission prompt or y/n question: it takes the place of the ❯ box and blocks the pane"""
    trust = bool(TRUST.search(bottom) and (WAITING.search(bottom) or "❯ 1." in bottom))
    menu = read_menu(plain) or read_menu(unbox(plain))
    if trust:
        facts = {**(menu or {}), "state": "trust"}
        if menu:
            facts["question_kind"] = "trust"
    elif menu:
        facts = {**menu, "state": "waiting", "tail": [line for line in plain[: menu["start"]] if line.strip()]}
    else:
        return None
    facts.pop("start", None)
    return facts


def _claude_state(lines: list[str], ghosts: list[str], written: list[str]) -> dict:
    rules = [i for i, line in enumerate(lines) if RULE.match(line)]
    between_rules = range(rules[0] + 1, rules[-1]) if rules else range(0)
    box = next((i for i in reversed(between_rules) if PROMPT.match(lines[i])), None)
    if box is None:
        return _state_without_box(written[-12:])
    upper_rule = max(r for r in rules if r < box)
    transcript = [line for line in lines[:upper_rule] if line.strip()]
    prompt_text = PROMPT.match(lines[box]).group(1).strip()
    return {
        "prompt_text": prompt_text,
        "suggestion": ghosts[box],
        "has_prompt": True,
        "tail": transcript,
        **_state_from_transcript(transcript, lines[box + 1 :], prompt_text),
    }


def _state_without_box(bottom: list[str]) -> dict:
    text = "\n".join(bottom)
    if WAITING.search(text):
        return {"state": "waiting"}
    if RUNNING.search(text):
        return {"state": "running"}
    if ERROR.search(text):
        return {"state": "error", "error": _error_text(bottom)}
    return {"state": "other"}


def _state_from_transcript(transcript: list[str], below_box: list[str], prompt_text: str) -> dict:
    recent = transcript[-12:]
    if _turn_goes_on(recent):
        return {"state": "running"}
    if _asks_something(recent):
        return {"state": "waiting"}
    done = next((i for i in range(len(transcript) - 1, -1, -1) if DONE_LINE.match(transcript[i])), len(transcript))
    last = transcript[:done][-6:]
    facts = {"last_message": "\n".join(last[-3:])}
    background = _background(transcript, below_box)
    if background:
        return {**facts, "state": "running", "why": background}
    closing = any(CLOSING.match(line) for line in last[-3:])
    if ERROR.search("\n".join(recent)) and not closing:
        reset = _first_group(USAGE, "\n".join(recent)).strip()
        return {**facts, "state": "error", "error": _error_text(recent), "reset_text": reset}
    next_line = next((m for m in map(NEXT_LINE.match, reversed(last)) if m), None)
    if next_line:
        facts.update(next_line=next_line.group(1).strip(), next_agent=next_line.group(2))
    if prompt_text or not (closing or any(VERDICT.search(line) for line in last[-4:])):
        return {**facts, "state": "idle"}
    return {**facts, "state": "done", "ends_with": "closing-lines" if closing else "eval-verdict"}


def _turn_goes_on(recent: list[str]) -> bool:
    """a spinner among the recent lines means running, also with a ❯ box on screen"""
    if any(DONE_LINE.match(line) for line in recent[-1:]):
        return False
    text = "\n".join(recent)
    just_ended = any(DONE_LINE.match(line) for line in recent[-2:])
    return bool(RUNNING.search(text) or (SPINNER_LINE.search(text) and not just_ended))


def _asks_something(recent: list[str]) -> bool:
    ended = any(CLOSING.match(line) for line in recent[-4:]) or any(DONE_LINE.match(line) for line in recent[-2:])
    return bool(WAITING.search("\n".join(recent))) and not ended


def _background(transcript: list[str], below_box: list[str]) -> str:
    """the background work that still runs after the turn ended and will wake the agent, in the screen's words, else ''.
    The done line or the status bar counts it (`2 shells, 1 monitor`); a bar without a count means everything ended.
    Without a bar, a transcript line that started something counts until a later line ends it."""
    done_line = next((line for line in reversed(transcript) if DONE_LINE.match(line)), "")
    counted = _first_group(BACKGROUND_IN_DONE_LINE, done_line)
    if counted:
        return counted.strip()
    bar = next((line for line in below_box if "⏵⏵" in line), None)
    if bar is not None:
        return _first_group(BACKGROUND_IN_BAR, bar).strip()
    for i in range(len(transcript) - 1, -1, -1):
        started = BACKGROUND_START.search(transcript[i])
        if started:
            task = started.group(1) or ""
            ended = any(BACKGROUND_END.search(line) and task in line for line in transcript[i + 1 :])
            return "" if ended else _one_line(transcript[i].strip().lstrip("●○◐◑ "))[:120]
    return ""


def _error_text(lines: list[str]) -> str:
    return next((_one_line(line)[:200] for line in reversed(lines) if ERROR.search(line)), "")


def _one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())
