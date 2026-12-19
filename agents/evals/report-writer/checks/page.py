"""Pieces of report.html (the page build.py writes), and of any text: its sentences, its words, its figures."""

import functools
import html
import re

NUM_RE = re.compile(r"(?<![\w.:/−+-])[−+-]?\d[\d,]*(?:\.\d+)?%?(?![\w.:/−-])")
DATE_OR_TIME = re.compile(r"^(?:\d{4}-\d\d-\d\d|\d\d?:\d\d)$")
# a figure like 12.59 s or an ID like r9-ab-tail-1 never splits a sentence
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9“\"(r])")
ASK_QUOTE = re.compile(r'<q class="ask">(.*?)</q>', re.S)
PARAGRAPH = re.compile(r"<p[^>]*>(.*?)</p>", re.S)
NOT_WHO_PARAGRAPH = re.compile(r"<p(?![^>]*class=\"who\")[^>]*>(.*?)</p>", re.S)
TOP_LEVEL_BLOCK = re.compile(r"<(blockquote|p|h2|h3|figure|ul|ol)\b[^>]*>.*?</\1>", re.S)
SCRIPT_OR_STYLE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.S)


@functools.cache
def visible_text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", SCRIPT_OR_STYLE.sub(" ", fragment)))


def one_line(text):
    return " ".join(text.split())


@functools.cache
def sentences(text):
    return [s.strip() for s in SENTENCE_END.split(one_line(text)) if s.strip()]


def words_of(text):
    return set(re.findall(r"[a-z][a-z0-9'-]*", text.lower()))


def has_figure(fragment):
    return 'class="n"' in fragment


@functools.cache
def card_sections(page):
    return re.findall(r'<section class="card"[^>]*>(.*?)</section>', page, re.S)


@functools.cache
def headings(page, levels="2"):
    """The text of every heading of these levels: "2" for the sections, "1-3" for all."""
    return [visible_text(h).strip() for h in re.findall(rf"<h[{levels}][^>]*>(.*?)</h[{levels}]>", page, re.S)]


@functools.cache
def prose_paragraphs(page):
    """(text, html) of every <p>, <li> and <figcaption> outside the ask quote and the who line"""
    page = SCRIPT_OR_STYLE.sub(" ", page)
    bodies = [m.group(2) for m in re.finditer(r"<(p|li|figcaption)\b[^>]*>(.*?)</\1>", page, re.S)]
    return [(visible_text(ASK_QUOTE.sub(" ", body)), body) for body in bodies if 'class="who"' not in body]


def body_paragraphs(page):
    """(text, html) of the paragraphs a reader reads as the essay: not empty, not the sources line, not the checker line"""
    stripped = [(text.strip(), body) for text, body in prose_paragraphs(page)]
    return [(text, body) for text, body in stripped if text and not text.startswith(("📚", "checker:"))]


@functools.cache
def voice_blocks(page):
    """(tag, text) of every section heading, paragraph, list item and caption whose wording is the writer's"""
    page = SCRIPT_OR_STYLE.sub(" ", page)
    page = re.sub(r'<(section|div|aside)[^>]*id="question"[^>]*>.*?</\1>', " ", page, flags=re.S)
    page = ASK_QUOTE.sub(" ", page)
    page = re.sub(r'<p[^>]*id="checked".*?</p>', " ", page, flags=re.S)
    blocks = []
    for m in re.finditer(r"<(h2|h3|p|li|figcaption)\b([^>]*)>(.*?)</\1>", page, re.S):
        text = one_line(html.unescape(re.sub(r"<[^>]+>", " ", m.group(3))))
        if text and 'class="cite' not in m.group(2) and not text.startswith(("How this was checked", "Question")):
            blocks.append((m.group(1), text))
    return blocks


def first_card_blocks(page):
    """(tag, html) of the top-level blocks of the first card after its <h1>, in order"""
    cards = card_sections(page)
    if not cards:
        return []
    after_title = re.sub(r"^.*?</h1>", "", cards[0], count=1, flags=re.S)
    return [(m.group(1), m.group(0)) for m in TOP_LEVEL_BLOCK.finditer(after_title)]


def ask_quote(card):
    """The text of the user's quoted ask, None when the card has none."""
    m = ASK_QUOTE.search(card)
    return visible_text(m.group(1)) if m else None


def line_after_who(card):
    """(text, html) of the first paragraph after the who line, ("", "") when there is none"""
    m = PARAGRAPH.search(card.split('class="who"', 1)[-1])
    return (visible_text(m.group(1)).strip(), m.group(1)) if m else ("", "")


def label_line(card, most_words):
    """The short paragraph without a figure right after the who line ("Number 4 was next round's battles."), else ""."""
    text, body = line_after_who(card)
    return text if len(text.split()) <= most_words and not has_figure(body) else ""


def is_but(text):
    """True for the paragraph that turns from the scene to the answer."""
    return re.match(r"^But\b", text) is not None
