"""Dialogs on a pane's screen: numbered menus, permission prompts, arrow lists and y/n questions."""

import re
from typing import NamedTuple

RULE = re.compile(r"^\s*─{8,}")
PROMPT = re.compile(r"^\s*❯\s?(.*)$")
OPTION = re.compile(r"^\s*(❯)?\s{0,3}(\d{1,2})\.\s+(\S.*)$")
ARROW_OPTION = re.compile(r"^\s{0,3}(❯)?\s{1,4}(\S.*)$")
MENU_FOOT = re.compile(r"Enter to (select|confirm)|Esc to cancel|Tab to amend|↑/↓ to navigate", re.I)
FREE_OPTION = re.compile(r"type something|^other\b|tell claude what to do|chat about this", re.I)
YES_NO_OPTION = re.compile(r"^(yes|no|y|n)\b", re.I)
PERMISSION = re.compile(
    r"Do you want to proceed|Allow (once|always)|Yes, allow|don't ask again|Yes, and|"
    r"permissions? (to (use|run|read|write|edit|fetch)|rule)\b",
    re.I,
)
PROCEED = re.compile(r"\b(ready|proceed|continue|go ahead|start|ok to)\b", re.I)
YES_NO_LINE = re.compile(r"\((y/n|Y/n|y/N)\)|\[(y/N|Y/n|y/n)\]", re.I)
CHIP = re.compile(r"^\s*☐|^\s*☑")
VERDICT_OPTION = re.compile(r"\b(works|doesn't work|does not work|not what I meant|ship|rerun|replan)\b", re.I)
JUDGEMENT = re.compile(
    r"\b(which|prefer|choose|pick|style|design|layout|theme|colou?r|name|idea|option|approach|direction|look)\b", re.I
)
MENU_LINES = 45  # a dialog sits at the bottom of the screen: how far up it is looked for


class Option(NamedTuple):
    line: int
    highlighted: bool
    number: int
    text: str

    def __str__(self) -> str:
        return f"{'❯ ' if self.highlighted else ''}{self.number}. {self.text}"


def read_menu(plain: list[str]) -> dict | None:
    """the dialog on screen, from lines without colour codes but with the ghost text: {question, options (['❯ 1. Squid',
    '2. Cat', …]), highlighted, free_option, question_kind, unnumbered, start (its first line)}, or None. A menu with
    a ❯ input box below it belongs to the transcript: it was answered."""
    top = max(0, len(plain) - MENU_LINES)
    options = _numbered_options(plain, top)
    if not options:
        return _arrow_list(plain, top) or _yes_no(plain, top)
    if _input_box_below(plain, options[-1].line):
        return None
    question = _question_above(plain, options[0].line, top)
    return _menu(
        question,
        options,
        free_option=next((o.number for o in options if FREE_OPTION.search(o.text)), 0),
        question_kind=_kind(question, options),
    )


def unbox(plain: list[str]) -> list[str]:
    """the lines without a `│ … │` frame around them: the folder-trust dialog draws its options inside one"""
    return [_unframed(line.rstrip()) for line in plain]


def is_judgement(kind: str, question: str, options: list[str], agent: str) -> bool:
    """a menu the user wants to answer: a verdict (Works / Doesn't work / Not what I meant), a planner's or evaluator's
    choice between ideas, and every proceed or y/n question ("Ready for me to move windows and start?": only the user
    knows whether they are at the desk). Permission and trust dialogs are mechanics."""
    if kind in ("proceed", "yn"):
        return True
    if kind != "menu":
        return False
    if sum(1 for o in options if VERDICT_OPTION.search(o)) >= 2:
        return True
    return agent in ("planner", "evaluator") and any(JUDGEMENT.search(text) for text in (question, *options))


def _menu(question: str, options: list[Option], **more) -> dict:
    return {
        "question": question,
        "options": [str(o) for o in options],
        "highlighted": next((o.number for o in options if o.highlighted), 0),
        "free_option": 0,
        "question_kind": "menu",
        "unnumbered": False,
        "start": options[0].line,
        **more,
    }


def _unframed(line: str) -> str:
    if len(line) > 1 and line.startswith("│") and line.endswith("│"):
        return line[1:-1].rstrip().removeprefix(" ")
    return line


def _input_box_below(plain: list[str], line: int) -> bool:
    return any(PROMPT.match(x) and not OPTION.match(x) for x in plain[line + 1 :])


def _belongs_to_option(line: str) -> bool:
    """a description line, a blank, or the rule before "Chat about this" """
    return not line.strip() or line.startswith("    ") or bool(RULE.match(line)) or line.lstrip().startswith("╌")


def _numbered_options(plain: list[str], top: int) -> list[Option]:
    """the last run of `❯ 1. Text` / `  2. Text` with one of them highlighted"""
    runs: list[list[Option]] = [[]]
    for i in range(top, len(plain)):
        m = OPTION.match(plain[i])
        number = int(m.group(2)) if m else 0
        if number != len(runs[-1]) + 1:
            if not runs[-1] or _belongs_to_option(plain[i]):
                continue
            runs.append([])
        if number == len(runs[-1]) + 1:
            runs[-1].append(Option(i, bool(m.group(1)), number, m.group(3).strip()))
    return next((r for r in reversed(runs) if len(r) >= 2 and any(o.highlighted for o in r)), [])


def _question_above(plain: list[str], start: int, top: int) -> str:
    """the lines above the options, joined with ` | `, up to the dialog's upper edge"""
    found: list[str] = []
    for i in range(start - 1, max(top - 1, start - 14), -1):
        line = plain[i].strip()
        if RULE.match(plain[i]) or CHIP.match(plain[i]) or line.startswith(("╭", "╰")):
            break
        if line.strip("│ ") and not line.startswith(("╌", "Tip:")):
            found.insert(0, line.strip("│ "))
    return " | ".join(found)[:400]


def _kind(question: str, options: list[Option]) -> str:
    if PERMISSION.search(question) or any(PERMISSION.search(o.text) for o in options):
        return "permission"
    plain_answers = all(YES_NO_OPTION.match(o.text) or FREE_OPTION.search(o.text) for o in options)
    return "proceed" if plain_answers and PROCEED.search(question) else "menu"


def _arrow_list(plain: list[str], top: int) -> dict | None:
    """an unnumbered dialog: `❯ No, exit` / `  Yes, I trust this folder` straight above `Enter to confirm · Esc to cancel`
    (the folder-trust dialog). The options get numbers in screen order; answer_dialog moves the cursor with Up/Down.
    The highlighted one may be No: nobody presses a blind Enter here."""
    foot = next((i for i in range(len(plain) - 1, top - 1, -1) if MENU_FOOT.search(plain[i])), None)
    if foot is None or _input_box_below(plain, foot):
        return None
    rows: list[tuple[int, re.Match]] = []
    for i in range(foot - 1, top - 1, -1):
        if not plain[i].strip() and not rows:
            continue
        m = ARROW_OPTION.match(plain[i])
        if len(rows) == 6 or not m or RULE.match(plain[i]) or len(m.group(2)) > 80:
            break
        rows.insert(0, (i, m))
    options = [Option(i, bool(m.group(1)), n, m.group(2).strip()) for n, (i, m) in enumerate(rows, 1)]
    if len(options) < 2 or not any(o.highlighted for o in options):
        return None
    return _menu(_question_above(plain, options[0].line, top), options, unnumbered=True)


def _yes_no(plain: list[str], top: int) -> dict | None:
    line = next((i for i in range(len(plain) - 1, top - 1, -1) if YES_NO_LINE.search(plain[i])), None)
    if line is None or _input_box_below(plain, line):
        return None
    return {
        "question": plain[line].strip()[:300],
        "options": ["y", "n"],
        "highlighted": 0,
        "free_option": 0,
        "question_kind": "yn",
        "unnumbered": False,
        "start": line,
    }
