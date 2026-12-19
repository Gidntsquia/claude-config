"""A terminal's text with its colours, as tmux captures it (`capture-pane -e`), turned into HTML."""

import html
import re

COLOURS = (
    ["#000", "#c33", "#3a3", "#aa3", "#59f", "#c5c", "#3aa", "#ccc"]  # 0-7
    + ["#777", "#f55", "#5f5", "#ff5", "#7af", "#f5f", "#5ff", "#fff"]  # 8-15, the bright ones
)
PAPER, INK = "#16181d", "#d8d8d2"  # what reversed text swaps when it has no colour of its own
NO_STYLE = {"color": None, "background": None, "bold": False, "reversed": False}
TITLE_OR_LINK = re.compile(r"\x1b\][^\x07\x1b]*(\x07|\x1b\\)")
ESCAPE = re.compile(r"(\x1b\[[0-9;:?]*[A-Za-z])")


def colour_256(number, colours):
    """colour 0-255 of the 256-colour palette: the 16 names, a 6x6x6 cube, 24 greys"""
    if number < 16:
        return colours[number]
    if number >= 232:
        grey = 8 + (number - 232) * 10
        return f"#{grey:02x}{grey:02x}{grey:02x}"
    number -= 16
    red, green, blue = (0 if step == 0 else 55 + step * 40 for step in (number // 36, number // 6 % 6, number % 6))
    return f"#{red:02x}{green:02x}{blue:02x}"


def long_colour(codes, colours):
    """the colour after a code 38 or 48, as `5;n` or `2;r;g;b`, and how many codes it takes; (None, 0) when it is neither"""
    if len(codes) >= 2 and codes[0] == 5:
        return colour_256(codes[1] % 256, colours), 2
    if len(codes) >= 4 and codes[0] == 2:
        red, green, blue = (code % 256 for code in codes[1:4])
        return f"#{red:02x}{green:02x}{blue:02x}", 4
    return None, 0


LONG_COLOURS = {38: "color", 48: "background", 58: "underline colour"}  # the last is read but not drawn
SWITCHES = {
    0: NO_STYLE,
    1: {"bold": True},
    22: {"bold": False},
    7: {"reversed": True},
    27: {"reversed": False},
    39: {"color": None},
    49: {"background": None},
}


def restyle(style, escape, colours):
    """changes the style as one `ESC [ ... m` says"""
    codes = [int(code or 0) for code in re.split("[;:]", escape[2:-1]) if code.isdigit() or code == ""]
    i = 0
    while i < len(codes):
        code = codes[i]
        i += 1
        if code in SWITCHES:
            style.update(SWITCHES[code])
        elif code in LONG_COLOURS:
            colour, used = long_colour(codes[i:], colours)
            if used:
                style[LONG_COLOURS[code]] = colour
            i += used
        elif 30 <= code <= 37:
            style["color"] = colours[code - 30]
        elif 90 <= code <= 97:
            style["color"] = colours[code - 90 + 8]
        elif 40 <= code <= 47:
            style["background"] = colours[code - 40]
        elif 100 <= code <= 107:
            style["background"] = colours[code - 100 + 8]


def css(style):
    color, background = style["color"], style["background"]
    if style["reversed"]:
        color, background = background or PAPER, color or INK
    rules = []
    if color:
        rules.append(f"color:{color}")
    if background:
        rules.append(f"background:{background}")
    if style["bold"]:
        rules.append("font-weight:bold")
    return ";".join(rules)


def ansi_html(text, colours=COLOURS):
    """the text as HTML with a <span> for each stretch of colour; escapes that are no colour are left out"""
    style, pieces = dict(NO_STYLE), []
    for piece in ESCAPE.split(TITLE_OR_LINK.sub("", text)):
        if piece.startswith("\x1b["):
            if piece.endswith("m"):
                restyle(style, piece, colours)
            continue
        shown = html.escape(piece.replace("\x1b", ""), quote=False)
        rules = css(style)
        if shown:
            pieces.append(f'<span style="{rules}">{shown}</span>' if rules else shown)
    return "".join(pieces)
