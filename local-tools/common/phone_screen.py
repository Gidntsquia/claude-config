"""How much text fits on one phone screen: the screens that md2screens.py and an unattended run's report draw.

The heights are in css px and never under what a browser gives the page, because a row is counted with fewer characters
than fit in it: a screen filled by these numbers is at most one phone screen tall."""

import struct
import textwrap

SCREEN_H = 844
ROW_H = 25  # a row of 18px text
CONTINUED = "Continued:"
PNG_START = b"\x89PNG\r\n\x1a\n"


def rows(text, width):
    return max(1, len(textwrap.wrap(str(text), width)))


def bar_h(label):
    return 28 + 26 * rows(f"{label} - 99 of 99", 26)


def title_h(title):
    return 36 + 33 * rows(title, 18)


def ans_h(answer):
    # its label is bold, so a row holds fewer characters than a line's
    return 13 + ROW_H * rows(f"Answer: {answer}", 29)


def line_width(kind):
    """characters in a row of a line: a "p" line has the whole width, any other stands behind its mark"""
    return 32 if kind == "p" else 29


def line_h(kind, text):
    return 13 + ROW_H * rows(text, line_width(kind))


def pages(title, answer, lines, top):
    """[(title, lines)]: the lines (kind, mark, text) split into screens no taller than a phone, each with the title and
    the Answer under a banner of `top` css px. They split between lines; a line taller than a whole screen goes on, after
    a clause, on the next as "Continued: ...". Nothing is cut, so an Answer that fills a screen makes it taller."""
    room = SCREEN_H - top - title_h(f"{title} (9)") - ans_h(answer)
    screens, current, used = [], [], 0
    for kind, mark, text in lines:
        while text:
            height = line_h(kind, text)
            if used + height <= room:
                current.append((kind, mark, text))
                used += height
                break
            free_rows = (room - used - 13) // ROW_H
            if height > room and (free_rows >= 3 or not current):
                start, rest = cut_line(text, line_width(kind), max(3, free_rows))
                current.append((kind, mark, start))
                kind, mark, text = "p", "", rest and f"{CONTINUED} {rest}"
            screens.append(current)
            current, used = [], 0
    if current or not screens:
        screens.append(current)
    return [(f"{title} ({number})" if number > 1 else title, page) for number, page in enumerate(screens, 1)]


def cut_line(text, width, free_rows):
    """(what of a line stands on this screen, the rest for the next)"""
    words = text.split()
    fitting = len(" ".join(textwrap.wrap(text, width)[:free_rows]).split()) - 1
    least = 2 if words[0] == CONTINUED else 1  # every screen takes a word of the line along
    cut = max(least, clause_cut(words, max(1, fitting)))
    return " ".join(words[:cut]), " ".join(words[cut:])


def clause_cut(words, room):
    """how many of the words to keep where `room` fit: up to the last sentence end, else the last semicolon or colon,
    else the last comma, in the second half of the room; else all that fit"""
    for marks in (".!?", ";:", ","):
        for number in range(min(room, len(words)), max(1, room // 2) - 1, -1):
            if words[number - 1][-1] in marks:
                return number
    return room


def png_size(path):
    """a picture's (width, height) in pixels; (0, 0) when the file is missing or no PNG"""
    try:
        with open(path, "rb") as file:
            start = file.read(24)
    except OSError:
        return 0, 0
    if len(start) < 24 or not start.startswith(PNG_START):
        return 0, 0
    return struct.unpack(">II", start[16:24])
