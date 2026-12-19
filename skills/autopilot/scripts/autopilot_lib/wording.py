"""Small functions that word things: times, amounts, lists, one-line texts."""

import datetime
import re
import time
from zoneinfo import ZoneInfo

from .settings import TITLE_WORDS


def flat(text):
    """text on one line, with single spaces"""
    return " ".join(str(text).split())


def clip(text, room=44):
    text = flat(text)
    if len(text) <= room:
        return text
    cut = text[: room - 1]
    if " " in cut[room // 2 :]:
        cut = cut[: cut.rindex(" ")]
    return cut.rstrip(" ,;:") + "…"


def et(when=None):
    """a clock time in US Eastern, e.g. 9:40 PM ET"""
    moment = datetime.datetime.fromtimestamp(time.time() if when is None else when, ZoneInfo("America/New_York"))
    return f"{moment.strftime('%I').lstrip('0')}:{moment.strftime('%M %p')} ET"


def mins(seconds):
    return f"{int(seconds // 60)}m"


def span(seconds):
    """a run's length for the report: "14 min" under an hour, "2 h 5 min" from an hour on; never less than 1 min"""
    minutes = max(1, round(seconds / 60))
    return f"{minutes} min" if minutes < 60 else f"{minutes // 60} h {minutes % 60} min"


def money(dollars):
    return f"${dollars:,.2f}"


def count(number):
    return f"{number / 1e6:.2f} million" if number >= 1e6 else f"{int(number):,}"


def plural(number, one, many=""):
    return f"{number} {one if number == 1 else many or one + 's'}"


def listing(words):
    words = list(words)
    if len(words) < 2:
        return "".join(words)
    return f"{', '.join(words[:-1])} and {words[-1]}"


def cap(text):
    return text[:1].upper() + text[1:]


def sentence(text):
    """text as one line that ends like a sentence"""
    text = flat(text)
    return text if text[-1:] in ".!?" else text + "."


def natural(path):
    """a sort key that puts c2 before c10"""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", path)]


def same(one, other):
    """whether two titles are equal but for case, spaces and punctuation"""

    def letters(text):
        return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()

    return letters(one) == letters(other)


def titled(line):
    """the title a checker's line opens with (the words before ` | `, TITLE_WORDS at most), or ''"""
    head, _, rest = str(line).partition(" | ")
    head = flat(head)
    return head if rest.strip() and 1 <= len(head.split()) <= TITLE_WORDS else ""
