"""Figures and prose as the page prints them."""

import html
import re

from report_text import ID_RE

FIGURE_RE = re.compile(r"\{([A-Za-z0-9_]+)(@?)\}")


class BuildError(Exception):
    """report.md asks for something that cannot be built; build.py prints the message and stops."""


def unit_of(entry):
    return "%" if str(entry.get("fmt", "")).startswith("%") else entry.get("unit", "")


def printed(entry):
    """The figure as the page prints it, without its unit."""
    value, fmt = entry.get("value"), entry.get("fmt", 2)
    if value is None:
        return entry.get("text", "not measured")
    if isinstance(value, str):
        return value
    if fmt == ",":
        text = f"{round(value):,}"
    elif fmt == "int":
        text = f"{round(value)}"
    elif str(fmt).startswith("%"):
        text = f"{value * 100:.{int(fmt[1:] or 0)}f}"
    else:
        text = f"{value:.{int(fmt)}f}"
    if entry.get("signed") and value > 0 and not text.startswith("+"):
        text = "+" + text
    return "−" + text[1:] if text.startswith("-") else text


def printed_with_unit(entry):
    """The figure and its unit; "not measured" takes none."""
    unit = unit_of(entry)
    if entry.get("value") is None or not unit:
        return printed(entry)
    return printed(entry) + ("%" if unit == "%" else " " + unit)


class Figures:
    """The entries of numbers.json as the page prints them; `used` holds the key of every figure on the page."""

    def __init__(self, entries):
        self.entries = entries
        self.used = set()

    def require(self, keys, where=""):
        for key in keys:
            if key not in self.entries:
                raise BuildError(f"unknown figure {{{key}}}{where}")

    def span(self, key, tag="span", unit=True):
        """The figure as an element that names its key, so a check can find it on the page."""
        self.used.add(key)
        entry = self.entries[key]
        text = printed_with_unit(entry) if unit else printed(entry)
        return f'<{tag} class="n" data-key="{key}">{html.escape(text)}</{tag}>'

    def inline(self, text):
        """A line of report.md as HTML: its figures, ids, code, bold, italics and links."""
        text = FIGURE_RE.sub(self._figure, html.escape(text, quote=False))
        text = ID_RE.sub(r'<span class="id">\1</span>', text)
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", text)
        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    def _figure(self, match):
        key, with_run = match.groups()
        self.require([key])
        run = html.escape(str(self.entries[key].get("run", "")))
        return self.span(key) + (f' <span class="src">({run})</span>' if with_run else "")
