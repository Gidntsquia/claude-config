"""What the screen of a resumed pane shows: the summary menu, text in the input box, or why Claude is not there."""

import re

from live_tmux import SHELLS, tmux

STYLE = re.compile(r"\x1b\[([0-9;]*)m")
OTHER_ESCAPE = re.compile(r"\x1b(?:\][^\x07\x1b]*(?:\x07|\x1b\\)|\[[0-9;?]*[A-Za-ln-z]|[()].)")
CURSOR_ON_DIM = re.compile(r"\x1b\[7m.(?=(?:\x1b\[[0-9;]*m)*\x1b\[(?:0;|27;)?2m)")
TRUST = re.compile(r"trust this (?:folder|repository)", re.I)
MENU = re.compile(r"^\s*❯?\s*1\.\s+Resume from summary")
MENU_REST = re.compile(r"^\s*❯?\s*2\.\s+Resume full session")


def capture(pane_id):
    """The lines a pane shows, with their styles; none when it is gone."""
    return (tmux("capture-pane", "-e", "-p", "-J", "-t", pane_id) or "").splitlines()


def plain(line):
    return STYLE.sub("", OTHER_ESCAPE.sub("", line)).replace("\xa0", " ").rstrip()


def typed_part(line):
    """The line without its dim text: Claude draws its own suggestions and hints dim, the first letter under the cursor."""
    kept, dim, position = [], False, 0
    line = CURSOR_ON_DIM.sub("", OTHER_ESCAPE.sub("", line))
    for style in STYLE.finditer(line):
        kept.append("" if dim else line[position : style.start()])
        position = style.end()
        # a colour's own numbers are no styles
        for code in re.sub(r"[34]8;(?:5;\d+|2;\d+;\d+;\d+)", "39", style.group(1) or "0").split(";"):
            dim = code == "2" or (dim and code not in ("0", "22"))
    kept.append("" if dim else line[position:])
    return "".join(kept).replace("\xa0", " ").strip()


def input_box(screen):
    """What is typed in Claude's input box ("" when it is empty), or None when no box is drawn."""
    lines = [plain(line) for line in screen]
    for number in range(len(lines) - 1, 0, -1):
        if lines[number].startswith("❯") and lines[number - 1].startswith("─"):
            end = next((n for n in range(number + 1, len(lines)) if lines[n].startswith("─")), len(lines))
            typed = [typed_part(line) for line in screen[number:end]]
            return " ".join([typed[0].removeprefix("❯").strip(), *typed[1:]]).strip()
    return None


def shows_menu(screen):
    """Whether Claude asks if it should resume from a summary. The menu stands in place of the input box."""
    lines = [line for line in map(plain, screen) if line]
    first = next((number for number, line in enumerate(lines) if MENU.match(line)), None)
    return first is not None and MENU_REST.match("".join(lines[first + 1 : first + 2])) and input_box(screen) is None


def why_not_back(pane, screen):
    """`pane` is None when it is gone."""
    if not pane:
        return "its pane is gone"
    lines = [plain(line) for line in screen]
    resumed = max((number for number, line in enumerate(lines) if "claude --resume" in line), default=0)
    if any("No conversation found" in line for line in lines[resumed:]):
        return "No conversation found"
    if any(TRUST.search(line) for line in lines):
        return "it asks whether to trust the folder"
    if pane.command in SHELLS:
        return "the pane is at a shell prompt"
    return f"no answer from {pane.command} yet"
