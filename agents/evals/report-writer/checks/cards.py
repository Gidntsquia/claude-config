"""The page's cards: their size on a phone, and what the first one holds."""

import re

from checks.page import (
    NOT_WHO_PARAGRAPH,
    ask_quote,
    card_sections,
    first_card_blocks,
    has_figure,
    headings,
    is_but,
    label_line,
    line_after_who,
    one_line,
    visible_text,
)
from checks.results import bad, ok, settle

SCREEN_HEIGHT = 844  # css px of one phone screen
CARD_HEIGHT = 1500
CARD_WIDTH = 390
PARAGRAPH_LINES = 8
MOST_ASK_WORDS = 60

POINTS_AT_SOMETHING = re.compile(
    r"\b(number \d+|#\d+|that one|the (first|second|third|last) (one|option)|this one|option \d+)\b", re.I
)
NAMES_OPTIONS = re.compile(r"\b(candidates?|options?)\b|which (one|of)", re.I)
STATES_N = re.compile(r"\bn\s*=|\bn of\b|\bruns? a side\b|\bruns? each\b|\beach of\b")
NAMES_A_UNIT = re.compile(
    r"\d\d?:\d\d|\((?:[a-z0-9]+[-_])+[a-z0-9]+\)|\b(generation|gen|run|task|week|round|session|day|cycle|build)\b", re.I
)
SUMMARY_HEADING = re.compile(
    r"\b(caveats?|summary|verdict|conclusions?|wrong or missing|next action|limitations?|tl;?dr|takeaways?)\b", re.I
)


def check_ellipsis(report):
    """no text is cut with an ellipsis, in the page or by the phone's layout"""
    text = visible_text(report.page)
    count = text.count("…") + text.count("...")
    cut = report.measure.get("ellipsis") if report.measure else "?"
    if count or (report.measure and cut):
        bad("no_ellipsis", f"{count} in HTML text, {cut} at 390 px")
    else:
        ok("no_ellipsis")


def check_paragraphs(report):
    """no paragraph runs over 8 lines on a phone, and nothing scrolls sideways"""
    measure = report.measure
    if not measure:
        bad("paragraphs", "cards/measure.json missing (build.py runs cards.mjs)")
        return
    paragraphs = measure["paragraphs"]
    long = [p for p in paragraphs if p["lines"] > PARAGRAPH_LINES]
    problems = []
    if long:
        listed = " | ".join(f"[{p['card']}] {p['text'][:50]!r} ({p['lines']} lines)" for p in long[:5])
        problems.append(f"{len(long)} over {PARAGRAPH_LINES} lines at 390 px: {listed}")
    scroll, overflow = measure.get("horizontal_scroll"), measure.get("overflow") or []
    if scroll or overflow:
        problems.append(f"horizontal scroll {scroll}, overflowing boxes: {overflow[:3]}")
    passed = f"{len(paragraphs)} paragraphs/items, none over {PARAGRAPH_LINES} lines at 390 px"
    settle("paragraphs", problems, passed)


def check_cards(report):
    """no card is taller than 1500 css px, and in phone mode each has its picture"""
    measure = report.measure
    if not measure:
        bad("cards", "no measure.json")
        return
    scale, cards = measure.get("scale", 1), measure["cards"]
    width, height = CARD_WIDTH * scale, CARD_HEIGHT * scale
    phone = report.mode == "phone"
    problems = []
    for card in cards:
        if card["css_height_px"] > CARD_HEIGHT:
            problems.append(f"{card['slug']} is {card['css_height_px']} css px tall")
        if phone and not card.get("png"):
            problems.append(f"{card['slug']} has no PNG")
        elif phone and (card["png_width_px"] != width or card["png_height_px"] > height):
            size = f"{card['png_width_px']}x{card['png_height_px']} px"
            problems.append(f"{card['png']} is {size} (scale {scale}: want {width} wide, ≤ {height} tall)")
    pictures = f", PNGs {width} px wide ({scale}x of {CARD_WIDTH})" if phone else ""
    settle("cards", problems, f"{len(cards)} cards ≤ {CARD_HEIGHT} css px tall{pictures}")


def check_card1(report):
    """the first card, within one phone screen, holds the ask quote with its who line (and a note or label when the ask points
    at something or names options), the microcosm (one unit and its figure) and the "But" paragraph with its figures and n"""
    cards = card_sections(report.page)
    if not cards:
        bad("card1", "no cards")
        return
    card = cards[0]
    problems = _ask_problems(card, report.question)
    if 'class="who"' not in card:
        problems.append("no who line")
    paragraphs = [(visible_text(body).strip(), body) for body in NOT_WHO_PARAGRAPH.findall(card)]
    but = next(((text, body) for text, body in paragraphs if is_but(text)), None)
    figures = but[1].count('class="n"') if but else 0
    if not but:
        problems.append('no paragraph starting "But"')
    elif figures < 3:
        problems.append(f'"But" paragraph has {figures} figure spans, needs two means and n')
    if but and not STATES_N.search(but[0]):
        problems.append('"But" paragraph does not state n')
    if not any(has_figure(body) and NAMES_A_UNIT.search(text) and not is_but(text) for text, body in paragraphs):
        problems.append(
            "no microcosm paragraph (a figure plus a named unit: generation, run, task, week, or a clock time)"
        )
    height = None
    if report.measure and report.measure.get("cards"):
        height = report.measure["cards"][0]["css_height_px"]
        if height > SCREEN_HEIGHT:
            problems.append(f"first card is {height} css px, over one {SCREEN_HEIGHT} px phone screen")
    measured = "" if height is None else f" ({height} css px)"
    settle("card1", problems, f'quote, who line, microcosm and "But" with {figures} figures on card 1{measured}')


def _ask_problems(card, question):
    ask = ask_quote(card)
    if ask is None:
        return ["no ask quote"]
    problems = []
    if POINTS_AT_SOMETHING.search(ask) and "[" not in ask and not label_line(card, most_words=12):
        problems.append(f"the ask points at something ({ask[:40]!r}) and carries no [bracketed note] or label line")
    if NAMES_OPTIONS.search(f"{ask} {question}") and not label_line(card, most_words=6):
        found, _ = line_after_who(card)
        problems.append(
            "the ask names candidates but no label line of at most six words follows the who line "
            f"(found {found[:60]!r})"
        )
    return problems


def check_prose_shape(report):
    """the ask is quoted (with where it was said) in the first card; no verdict box, caveats box or decision table"""
    cards = card_sections(report.page)
    first = cards[0] if cards else ""
    problems = []
    if len(cards) < 2:
        problems.append(f"{len(cards)} cards")
    if '<q class="ask">' not in first:
        problems.append('first card has no <q class="ask">')
    if 'class="who"' not in first:
        problems.append("first card has no who line")
    boxes = ("verdict", "wrong-or-missing", "decision-table", "next-action")
    problems += [f"#{box} on a prose page" for box in boxes if f'id="{box}"' in report.page]
    if report.page.count("📚") > 1:
        problems.append("sources named more than once")
    settle(
        "prose_shape",
        problems,
        f"{len(cards)} cards; ask quoted with its who line on the first; no verdict/caveat boxes",
    )


def check_no_summary_sections(report):
    """no section is titled caveats, summary, verdict, conclusion, wrong or missing, next action"""
    heads = headings(report.page, "1-3")
    summaries = [h for h in heads if SUMMARY_HEADING.search(h)]
    if summaries:
        bad("no_summary_sections", f"headings: {summaries}")
    else:
        ok("no_summary_sections", f"{len(heads)} headings, none a caveats/summary/verdict section")


def _quotes_the_question(quote, question):
    """The first sentence of eight words or more that the quote copies from the study's question.txt, else None."""
    parts = re.split(r"(?<=[.?!])\s+|\n", question)
    long = [one_line(part).lower() for part in parts if len(part.split()) >= 8]
    return next((sentence for sentence in long if sentence.rstrip(".?") in quote.lower()), None)


def _who(card):
    m = re.search(r'<p class="who">(.*?)</p>', card, re.S)
    return visible_text(m.group(1)).strip() if m else None


def check_ask_quote(report):
    """the first quote is the user's own words: the who line names the user, not a file, the quote is at most 60 words, and
    no sentence of question.txt (what the writer answers, never quotes) stands in it"""
    cards = card_sections(report.page)
    if not cards:
        bad("ask_quote", "no cards")
        return
    quote, who = ask_quote(cards[0]), _who(cards[0])
    if quote is None or who is None:
        bad("ask_quote", "card 1 has no ask quote with a who line")
        return
    quote = one_line(quote)
    words = len(quote.split())
    problems = []
    if words > MOST_ASK_WORDS:
        problems.append(f"quote is {words} words (the user's ask, not the study's question; {MOST_ASK_WORDS} at most)")
    if re.search(r"question\.txt|README|PROTOCOL", who, re.I):
        problems.append(f"who line names a file as the speaker: {who[:60]!r}")
    if not re.search(r"\b(you|the user|he|she|they)\b", who, re.I) and not re.search(r"^[A-Z][a-z]+,", who):
        problems.append(f"who line does not name who spoke: {who[:60]!r}")
    copied = _quotes_the_question(quote, report.question)
    if copied:
        problems.append(f"quote repeats question.txt: {copied[:60]!r}")
    settle("ask_quote", problems, f"{words}-word quote of the user's words, said by {who.split(',')[0]!r}")


def check_lead_answer(report):
    """under the title stands the user's own ask, or a plain paragraph with the answer's figure; never the study's question"""
    blocks = first_card_blocks(report.page)
    if not blocks:
        bad("lead_answer", "card 1 has no blocks after the title")
        return
    tag, block = blocks[0]
    text = one_line(visible_text(block))
    title = next(iter(headings(report.page, "1")), "")
    problems = []
    if "?" in title:
        problems.append(f"title asks a question: {title!r}")
    if tag == "p":
        problems += _answer_line_problems(text, block)
    elif tag == "blockquote":
        who = _who(card_sections(report.page)[0]) or ""
        from_file = re.search(r"question\.txt", who, re.I) or _quotes_the_question(text, report.question)
        if len(text.split()) > MOST_ASK_WORDS or from_file:
            problems.append(f"the first box is the study's question, not the user's ask or the answer: {text[:60]!r}")
    else:
        problems.append(f"first block is a <{tag}>")
    opening = "the answer line" if tag == "p" else "the user's own ask"
    settle("lead_answer", problems, f"card 1 opens with {opening} under {title!r}")


def _answer_line_problems(text, block):
    problems = []
    if not has_figure(block):
        problems.append(f"first paragraph carries no figure, so it is not the answer: {text[:60]!r}")
    if text.endswith("?"):
        problems.append(f"first paragraph is a question: {text[:60]!r}")
    if is_but(text):
        problems.append('first paragraph is the "But"')
    return problems
