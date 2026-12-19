"""The report's blocks laid out as phone screenfuls: which block goes on which card, and the HTML file around them."""

import html
import json
import os
import re
import subprocess
from typing import NamedTuple

from blocks import render
from charts import table_parts
from printing import BuildError
from report_text import BLOCK_KINDS

HERE = os.path.dirname(os.path.realpath(__file__))
CARD_HEIGHT = 820  # css px of content per screenful (phone viewport 844)
CARD_PADDING = 26  # css px of a card that are no content
LEADS_ON = ("h1", "h2", "quote", "who")  # never the last thing on a card


class Card(NamedTuple):
    slug: str
    items: list


def plain_text(markup):
    return re.sub(r"<[^>]+>", "", markup)


def write_page(path, cards, title):
    with open(os.path.join(HERE, "page.css"), encoding="utf-8") as f:
        css = f.read()
    sections = "\n".join(
        f'<section class="card" id="{card.slug}">{"".join(item.html for item in card.items)}</section>'
        for card in cards
    )
    # the books glyph needs an emoji font; a span around it alone keeps the line heights
    sections = sections.replace("<p>📚 ", '<p><span class="emoji">📚</span> ')
    with open(path, "w", encoding="utf-8") as f:
        f.write(
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>{html.escape(title)}</title><style>\n{css}</style></head>"
            f'<body data-mode="phone"><main class="prose">\n{sections}\n</main></body></html>\n'
        )


def measure(page_path, mode):
    """Run cards.mjs on the page. → what it measured, its summary line. Mode "phone" also writes the card pictures."""
    outdir, name = os.path.split(page_path)
    command = ["node", os.path.join(HERE, "cards.mjs"), outdir, mode, name]
    run = subprocess.run(command, check=False, capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise BuildError(f"cards.mjs failed: {run.stderr.strip()}")
    with open(os.path.join(outdir, "cards", "measure.json"), encoding="utf-8") as f:
        return json.load(f), run.stdout.strip()


def lay_out(blocks, figures, page_path, title):
    """The page's items in groups, one group per card. Writes the page to measure it."""
    rows_per_card = {}
    for _ in range(4):  # a table too tall for a card is split, and the page measured again
        items = render(blocks, figures, rows_per_card)
        heights = _heights(items, page_path, title)
        too_tall = {}
        for item, height in zip(items, heights):
            if item.kind == "table" and height > too_tall.get(item.block, CARD_HEIGHT - 20):
                too_tall[item.block] = height
        if not too_tall:
            break
        for block, height in too_tall.items():
            rows = rows_per_card.get(block) or len(table_parts(blocks[block].body)[1])
            rows_per_card[block] = max(1, int(rows * (CARD_HEIGHT - 60) / height))
    else:
        items = render(blocks, figures, rows_per_card)
        heights = _heights(items, page_path, title)
    return pack(items, heights)


def _heights(items, page_path, title):
    """The height of every item, measured with each on a card of its own."""
    singles = [Card(f"b{i:03d}", [item]) for i, item in enumerate(items) if item.kind != "break"]
    write_page(page_path, singles, title)
    measured, _ = measure(page_path, "desktop")
    height_of = {card["slug"]: card["css_height_px"] - CARD_PADDING for card in measured["cards"]}
    return [height_of.get(f"b{i:03d}", 0) for i in range(len(items))]


def pack(items, heights):
    """The items in groups of at most CARD_HEIGHT. A heading, quote or who line goes with what follows it."""
    groups, card, card_height = [], [], 0
    for item, height in zip(items, heights):
        if item.kind == "break":
            groups.append(card)
            card, card_height = [], 0
            continue
        if card and card_height + height > CARD_HEIGHT:
            moved = _leads_on_to(item, card)
            groups.append(card[: len(card) - len(moved)])
            card, card_height = moved, sum(h for _, h in moved)
        card = [*card, (item, height)]
        card_height += height
    return [[item for item, _ in group] for group in [*groups, card] if group]


def _leads_on_to(item, card):
    """The items at the end of a full card that go with `item` to the next one."""
    start = len(card)
    if item.kind in BLOCK_KINDS and card[-1][0].kind == "p":  # the sentence that names what a chart shows stays with it
        start -= 1
    while start and card[start - 1][0].kind in LEADS_ON:
        start -= 1
    return card[start:]


def named_cards(groups):
    """The groups as cards, each named by its first heading; a name used before gets a number."""
    cards, seen = [], {}
    for number, items in enumerate(groups, 1):
        name = _slug(items, number)
        seen[name] = seen.get(name, 0) + 1
        cards.append(Card(name if seen[name] == 1 else f"{name}-{seen[name]}", items))
    return cards


def _slug(items, number):
    heading = next((plain_text(item.html) for item in items if item.kind in ("h1", "h2")), "")
    slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
    return slug[:28].rstrip("-") or f"part-{number}"
