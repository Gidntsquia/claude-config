"""The blocks that compare figures: ::bars, ::table, ::split and ::pair, each from its spec in report.md to HTML."""

import html
import re

from figures import is_number, to_number
from printing import BuildError, unit_of
from report_text import ID_RE, KEY_RE

WIDTH = 374  # css px of text on a 390 px phone
BARS_HEIGHT, BARS_TOP, BARS_BOTTOM = 190, 26, 22  # room for the values above and the labels below
SPLIT_HEIGHT = 30
SEGMENT_COLORS = ("#1f5fa8", "#6f9bd1", "#a9c3e4", "#4f6d8f", "#c9d7e8", "#8a8a8a", "#d4d4d4")


# ---------- a spec's parts ----------


def _parts(spec):
    return [part.strip() for part in spec.split("|")]


def _options(parts):
    """The name=value parts of a spec."""
    return dict(part.split("=", 1) for part in parts if re.match(r"^\w+=", part))


def label_words(text):
    """Labels are split at spaces, so one of several words is typed with "_"."""
    return [word.replace("_", " ") for word in text.split()]


def spec_parts(spec):
    """(total, keys, options) of a ::split spec, "total | k1 k2 … | labels=a b … | cap=…"; "" for a part that is missing"""
    total, *rest = _parts(spec)
    return total, rest[0] if rest else "", _options(rest[1:])


def _numbers(keys, figures, problem):
    values = [to_number(figures.entries[key].get("value")) for key in keys]
    for key, value in zip(keys, values):
        if not is_number(value):
            raise BuildError(problem.format(key=key))
    return values


def _figure(kind, drawing, caption):
    return f'<figure class="fig blk {kind}" data-block="{kind}">{drawing}<figcaption>{caption}</figcaption></figure>'


def _svg(kind, height, options, shapes):
    caption = html.escape(options.get("cap", ""), quote=True)
    return (
        f'<svg class="chart {kind}" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" '
        f'aria-label="{caption}">{"".join(shapes)}</svg>'
    )


# ---------- ::bars ----------


def bars(spec, figures):
    first, *rest = _parts(spec)
    keys, options = first.split(), _options(rest)
    figures.require(keys, " in ::bars")
    values = _numbers(keys, figures, "::bars: {key} has no numeric value")
    labels = options.get("labels", " ".join(keys)).split()
    labels += [""] * (len(keys) - len(labels))

    low, high = min(0, *values), max(0, *values)
    span = (high - low) or 1
    plot_height = BARS_HEIGHT - BARS_TOP - BARS_BOTTOM

    def height_of(value):
        return BARS_TOP + (high - value) / span * plot_height

    zero = height_of(0)
    slot = WIDTH / len(keys)
    width = slot * 0.62
    shapes = [f'<line class="axis" x1="0" y1="{zero:.1f}" x2="{WIDTH}" y2="{zero:.1f}"/>']
    for number, (key, value, label) in enumerate(zip(keys, values, labels)):
        left = number * slot + (slot - width) / 2
        middle = f'x="{left + width / 2:.1f}"'
        top, bottom = sorted((height_of(value), zero))
        text_y = top - 4 if value >= 0 else bottom + 11
        css = "bar hi" if key == options.get("hi") else "bar"
        shapes += [
            f'<rect class="{css}" x="{left:.1f}" y="{top:.1f}" width="{width:.1f}" height="{max(1, bottom - top):.1f}"/>',
            f'<text class="val" {middle} y="{text_y:.1f}" text-anchor="middle">{figures.span(key, "tspan", unit=False)}</text>',
            f'<text class="lab" {middle} y="{BARS_HEIGHT - 6}" text-anchor="middle">{html.escape(label)}</text>',
        ]
    svg = _svg("bars", BARS_HEIGHT, options, shapes)
    return _figure("bars", svg, figures.inline(options.get("cap", "")))


# ---------- ::split ----------


def split(spec, figures):
    total, keys, options = spec_parts(spec)
    if not total or not keys:
        raise BuildError(f"::split needs 'total | k1 k2 …': {spec[:60]!r}")
    total, keys = total.split()[0], keys.split()
    figures.require([total, *keys], " in ::split")
    whole, *values = _numbers([total, *keys], figures, f"::split {total}: a segment or the total has no numeric value")
    added = sum(values)
    if abs(added - whole) > 0.01 * abs(whole):
        off = f"{(added - whole) / whole * 100:+.1f}%, more than 1% off" if whole else "more than 1% off"
        raise BuildError(
            f"::split {total}: segments {' + '.join(keys)} sum to {added:.6g}, total is {whole:.6g} ({off})"
        )
    labels = label_words(options.get("labels", " ".join(keys)))
    labels += keys[len(labels) :]
    colors = [SEGMENT_COLORS[i % len(SEGMENT_COLORS)] for i in range(len(keys))]

    segments, left = [], 0.0
    for value, color in zip(values, colors):
        width = WIDTH * value / added if added else 0
        segments.append(
            f'<rect x="{left:.1f}" y="0" width="{max(0.5, width):.1f}" height="{SPLIT_HEIGHT}" fill="{color}"/>'
        )
        left += width
    legend = [
        f'<div class="seg"><span class="sw" style="background:{color}"></span>'
        f'<span class="sl">{html.escape(label)}</span><span class="sv">{figures.span(key)}</span></div>'
        for key, label, color in zip(keys, labels, colors)
    ]
    heading = f'<div class="tot">{html.escape(figures.entries[total].get("label", total))} {figures.span(total)}</div>'
    drawing = f'{heading}{_svg("split", SPLIT_HEIGHT, options, segments)}<div class="legend">{"".join(legend)}</div>'
    return _figure("split", drawing, figures.inline(options.get("cap", "")))


# ---------- ::pair ----------


def pair(spec, figures):
    first, *rest = _parts(spec)
    sides = re.match(r"left=(.+?)\s+right=(.+)$", first)
    if not sides:
        raise BuildError(f"::pair needs 'left=k… right=k…': {spec[:60]!r}")
    left, right = sides.group(1).split(), sides.group(2).split()
    figures.require(left + right, " in ::pair")
    options = _options(rest)
    arms = label_words(options.get("labels", "before after")) + ["", ""]
    rows = label_words(options.get("rows", ""))
    unit_id = html.escape(options.get("id", "").strip().strip("[]"))

    def card(keys, arm):
        names = rows[: len(keys)] + [figures.entries[key].get("label", key) for key in keys[len(rows) :]]
        lines = []
        for key, name in zip(keys, names):
            if re.search(r"\d", name):
                raise BuildError(f"::pair row label {name!r} holds a digit; name it in words")
            lines.append(
                f'<div class="pr"><span class="pl">{html.escape(name)}</span>'
                f'<span class="pv">{figures.span(key)}</span></div>'
            )
        head = f'<div class="ph"><span class="id">{unit_id}</span></div>' if unit_id else ""
        return f'<div class="pc">{head}<div class="pa">{html.escape(arm)}</div>{"".join(lines)}</div>'

    drawing = f'<div class="pairs">{card(left, arms[0])}{card(right, arms[1])}</div>'
    return _figure("pair", drawing, figures.inline(options.get("cap", "")))


# ---------- ::table ----------


def table_parts(spec):
    """A table's header cells, its body rows (lists of cells) and its caption."""
    rows = [_parts(row) for row in spec.split(";;")]
    caption = next((cell[4:].strip() for cell in rows[-1] if cell.startswith("cap=")), "")
    rows[-1] = [cell for cell in rows[-1] if not cell.startswith("cap=")]
    rows = [row for row in rows if row not in ([], [""])]
    if len(rows) < 2:
        raise BuildError(f"::table needs a header row and at least one body row: {spec[:60]!r}")
    head, *body = rows
    for cell in head:
        if _typed_digit(cell) or KEY_RE.findall(cell):
            raise BuildError(f"::table header cell {cell!r} must be words (no figure, no digit)")
    for row in body:
        if len(row) != len(head):
            raise BuildError(f"::table row {' | '.join(row)!r} has {len(row)} cells, the header has {len(head)}")
        for cell in filter(_typed_digit, row):
            raise BuildError(
                f"::table cell {cell!r} holds a typed digit; a figure in a table is a {{key}} like in prose"
            )
    return head, body, caption


def _typed_digit(cell):
    """Whether a digit is left once the cell's {key}s and [[id]]s are out."""
    return re.search(r"\d", ID_RE.sub(" ", KEY_RE.sub(" ", cell)))


class Column:
    """How one column of a table prints: figures right, words left, a unit all its figures share once in the header."""

    def __init__(self, name, cells, figures):
        self.figures = figures
        keys = [KEY_RE.findall(cell) for cell in cells]
        self.css = "num" if any(keys) and all(k or not cell for k, cell in zip(keys, cells)) else "lab"
        only_figures = all(len(k) == 1 and cell == f"{{{k[0]}}}" for k, cell in zip(keys, cells))
        units = {unit_of(figures.entries[k[0]]) for k in keys} if only_figures else set()
        self.unit = units.pop() if len(units) == 1 else None
        self.name = name

    def header(self):
        named = self.unit and self.unit.lower() == self.name.lower()  # the header is the unit already ("FE")
        unit = f' <span class="u">({html.escape(self.unit)})</span>' if self.unit and not named else ""
        return f'<th class="{self.css}">{self.figures.inline(self.name)}{unit}</th>'

    def cell(self, text):
        shared_unit = self.unit is not None
        content = self.figures.span(KEY_RE.findall(text)[0], unit=False) if shared_unit else self.figures.inline(text)
        return f'<td class="{self.css}">{content}</td>'


def table(spec, figures, rows_per_card=None):
    """One figure per card; a table over several cards repeats its header and carries its caption on the last."""
    head, body, caption = table_parts(spec)
    figures.require([key for row in body for cell in row for key in KEY_RE.findall(cell)], " in ::table")
    columns = [Column(name, cells, figures) for name, *cells in zip(head, *body)]
    header = "".join(column.header() for column in columns)
    size = rows_per_card or len(body)
    drawn = []
    for start in range(0, len(body), size):
        rows = ""
        for row in body[start : start + size]:
            rows += "<tr>" + "".join(column.cell(cell) for column, cell in zip(columns, row)) + "</tr>"
        is_last = start + size >= len(body)
        text = figures.inline(caption) if is_last else ' <span class="cont">(continued)</span>'
        drawn.append(
            '<figure class="fig blk tbl" data-block="table">'
            f'<table class="t"><thead><tr>{header}</tr></thead><tbody>{rows}</tbody></table>'
            + (f"<figcaption>{text}</figcaption>" if text else "")
            + "</figure>"
        )
    return drawn


DRAW = {"bars": bars, "split": split, "pair": pair}
