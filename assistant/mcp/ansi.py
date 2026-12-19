"""Terminal colour codes: taking them out, and telling grey suggestion text from typed text."""

import re
from collections.abc import Iterator

CODES = re.compile(
    r"\x1b\[[0-9;?]*[A-Za-z]"  # CSI
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"  # OSC, ended by BEL or ST
    r"|\x1b[()][A-Z0-9]"  # charset
)
STYLE = re.compile(r"\x1b\[([0-9;]*)m")


def strip_ansi(s: str) -> str:
    return CODES.sub("", s)


def drop_ghost(raw: str) -> tuple[str, str]:
    """(the line without colour codes and without the ghost, the ghost). Claude Code draws its suggestion in the ❯
    box dim or grey; anything after the ❯ in that style was never typed by the user."""
    kept = ghost = ""
    in_box = False
    for chunk, faded in _styled_chunks(raw):
        if not in_box:
            before, arrow, chunk = chunk.partition("❯")
            kept += before + arrow
            in_box = bool(arrow)
        if faded:
            ghost += chunk
        else:
            kept += chunk
    ghost = ghost.strip()
    if ghost and not kept.rstrip().endswith("❯"):
        kept = kept.rstrip() + " "
    return kept, ghost


def _styled_chunks(raw: str) -> Iterator[tuple[str, bool]]:
    """(text, whether it is drawn dim or grey) between one colour code and the next"""
    dim = grey = False
    end = 0
    for code in CODES.finditer(raw):
        yield raw[end : code.start()], dim or grey
        end = code.end()
        style = STYLE.match(code.group(0))
        if style:
            dim, grey = _apply_style(style.group(1).split(";"), dim, grey)
    yield raw[end:], dim or grey


def _apply_style(params: list[str], dim: bool, grey: bool) -> tuple[bool, bool]:
    i = 0
    while i < len(params):
        p = params[i]
        if p in ("0", ""):
            dim = grey = False
        elif p == "2":
            dim = True
        elif p == "22":
            dim = False
        elif p in ("38", "48"):  # 38;5;<n> or 38;2;<r>;<g>;<b>; 48 is the background
            length = 5 if params[i + 1 : i + 2] == ["2"] else 3
            if p == "38":
                grey = _is_grey(params[i + 1 : i + length])
            i += length - 1
        elif len(p) == 2 and p[0] in "39":
            grey = p == "90"
        i += 1
    return dim, grey


def _is_grey(colour: list[str]) -> bool:
    numbers = [int(x or 0) for x in colour]
    if len(numbers) == 2 and numbers[0] == 5:
        return numbers[1] == 8 or 240 <= numbers[1] <= 250
    if len(numbers) == 4:
        _, r, g, b = numbers
        return r == g == b and r < 170
    return False
