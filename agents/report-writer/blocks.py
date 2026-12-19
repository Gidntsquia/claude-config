"""report.md read into blocks, and the blocks rendered as HTML. charts.py draws the four blocks that compare figures."""

from typing import NamedTuple, Union

import charts
from printing import BuildError

# the line starts that make a block; a chart's name and its spec stand on one line
LINE_STARTS = (
    ("# ", "h1"),
    ("## ", "h2"),
    ("~ ", "who"),
    ("::bars ", "bars"),
    ("::table ", "table"),
    ("::split ", "split"),
    ("::pair ", "pair"),
    ("::checker", "checker"),
)
CHECKER_FIELDS = ("loops", "raised", "fixed", "open", "tokens", "seconds")


class Block(NamedTuple):
    kind: str
    body: Union[str, list]  # a list's items, else the text or the chart's spec


class Item(NamedTuple):
    """One piece of the page. A table split over cards is several items of one block."""

    kind: str
    html: str
    block: int


def parse(source):
    """report.md as blocks, in order"""
    blocks, paragraph = [], []

    def end_paragraph():
        if paragraph:
            blocks.append(Block("p", " ".join(paragraph)))
            paragraph.clear()

    for line in map(str.rstrip, source.splitlines()):
        block = _block_of(line)
        if line.strip() and not block:
            paragraph.append(line.strip())
            continue
        end_paragraph()
        if not block:
            continue
        before = blocks[-1] if blocks else None
        if before and before.kind == block.kind == "quote":
            blocks[-1] = Block("quote", f"{before.body} {block.body}")
        elif before and before.kind == block.kind == "ul":
            before.body.extend(block.body)
        else:
            blocks.append(block)
    end_paragraph()
    return blocks


def _block_of(line):
    """The block a line makes by itself, None for a line of a paragraph and for an empty one."""
    for start, kind in LINE_STARTS:
        if line.startswith(start):
            return Block(kind, line[len(start) :].strip())
    if line.startswith("> "):
        return Block("quote", line[2:].strip())
    if line.startswith("- "):
        return Block("ul", [line[2:].strip()])
    if line.strip() == "---":
        return Block("break", "")
    return None


def render(blocks, figures, rows_per_card=None):
    """The blocks as Items. rows_per_card: {block number: rows} for a table that needs more than one card"""
    rows_per_card = rows_per_card or {}
    first_quote = next((i for i, block in enumerate(blocks) if block.kind == "quote"), None)
    items = []
    for number, (kind, body) in enumerate(blocks):
        if kind == "table":
            pieces = charts.table(body, figures, rows_per_card.get(number))
        elif kind in charts.DRAW:
            pieces = [charts.DRAW[kind](body, figures)]
        else:
            pieces = [_text_html(kind, body, figures, is_ask=number == first_quote)]
        items.extend(Item(kind, piece, number) for piece in pieces)
    return items


def _text_html(kind, body, figures, is_ask):
    if kind == "break":
        return ""
    if kind == "checker":
        return _checker_line(body)
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{figures.inline(item)}</li>" for item in body) + "</ul>"
    text = figures.inline(body)
    if kind == "who":
        return f'<p class="who"><span class="who">{text}</span></p>'
    if kind == "quote":
        return f'<blockquote><q class="ask">{text}</q></blockquote>' if is_ask else f"<blockquote>{text}</blockquote>"
    return f"<{kind}>{text}</{kind}>"


def _checker_line(spec):
    if spec.startswith("off"):
        return '<p class="checked" id="checked">checker: off</p>'
    given = dict(part.split("=", 1) for part in spec.split() if "=" in part)
    missing = [field for field in CHECKER_FIELDS if field not in given]
    if missing:
        raise BuildError(f"::checker line lacks {missing}")
    n = {field: int(float(given[field].replace(",", ""))) for field in CHECKER_FIELDS}
    return (
        f'<p class="checked" id="checked">checker: {n["loops"]} loop{"" if n["loops"] == 1 else "s"}, '
        f"{n['raised']} raised, {n['fixed']} fixed, {n['open']} open; "
        f"checker tokens {n['tokens']:,}, wall {n['seconds']:,} s</p>"
    )
