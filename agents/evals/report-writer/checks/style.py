"""The essence of golden/r5/B in loose terms: a report follows the ask's subject, speaks to the asker, opens on a scene."""

import functools
import os
import re
import statistics
from dataclasses import dataclass

from report_text import read_text

from checks.page import (
    ASK_QUOTE,
    NUM_RE,
    body_paragraphs,
    card_sections,
    first_card_blocks,
    headings,
    is_but,
    label_line,
    sentences,
    visible_text,
    words_of,
)
from checks.report import Report
from checks.results import bad, ok

GOLDEN = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "golden", "r5", "B")
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿⬀-⯿⌀-⏿]")
LEAST_THREAD = 0.6  # share of the paragraphs that name the ask's subject
LONGEST_ASIDE = 3  # sentences in a row about another arm
COPIED_WORDS = 8  # a sentence this long that also stands in the golden is copied
STOP = set(
    """a an the of in on at to for by with from and or but as is are was were be been it its this that these those
my your our their his her i you we they me us them what which who how many much each every any all some no not into over
under than then so very more most less least also just only own one per about up out off do does did done will would can
could should may might must have has had want wanted i.e e.g etc terms take taken up""".split()
)
A_MOMENT = re.compile(
    r"\b\d\d?:\d\d\b|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|noon|night)\b|"
    r"\b20\d\d-\d\d-\d\d\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}\b",
    re.I,
)


@dataclass
class Style:
    """What is measured on a page; the report line shows it beside the golden's."""

    thread: float  # share of the body paragraphs that name the ask's subject
    paragraphs: int
    aside: int  # longest run of sentences about another arm
    you: int  # sentences that say you or your
    me: int  # sentences that say I
    turn: list  # what is wrong with the order scene, "But"
    spread: float  # standard deviation of the sentence lengths
    short: float  # share of sentences of at most 8 words
    long: float  # share of sentences of at least 30 words
    closers: int  # paragraphs that end on a short sentence
    emoji: int  # section headings with an emoji
    questions: int  # section headings, the last one aside, that ask
    headings: int


def check_style(report):
    """FAIL on a lost thread, another arm four sentences in a row, no you or no I, a failed turn, or a sentence copied from
    the golden; rhythm and headings are reported beside the golden's"""
    if not card_sections(report.page):
        bad("style", "no cards")
        return
    subject = _subject_of(report)
    style = _measure(report, subject)
    problems = []
    if style.thread < LEAST_THREAD:
        problems.append(
            f"thread: {style.thread:.0%} of body paragraphs name the ask's subject ({sorted(subject.words)[:6]}…), under "
            f"{LEAST_THREAD:.0%}"
        )
    if style.aside > LONGEST_ASIDE:
        problems.append(f"thread: another arm runs {style.aside} sentences in a row")
    if not style.you:
        problems.append("voice: no sentence says you/your to the asker")
    if not style.me:
        problems.append("voice: no sentence says I (the writer's judgment or what it does not know)")
    if style.turn:
        problems.append("turn: " + "; ".join(style.turn))
    copied = _copied_from_golden(report)
    if copied:
        problems.append(
            f"shared: {len(copied)} sentence(s) of eight or more words copied from golden r5/B: {copied[0][:60]!r}"
        )
    line = _report_line(style, _golden_style(), len(copied))
    if problems:
        bad("style", "; ".join(problems) + f" [{line}]")
    else:
        ok("style", line)


@functools.cache
def _golden_style():
    golden = Report(GOLDEN, data=GOLDEN)
    return _measure(golden, _subject_of(golden))


def _report_line(style, golden, copied):
    return (
        f"thread {style.thread:.0%} (golden {golden.thread:.0%}) of {style.paragraphs} paragraphs, "
        f"other-arm run {style.aside} (golden {golden.aside}); "
        f"voice you {style.you} (golden {golden.you}) I {style.me} (golden {golden.me}); "
        f"turn {'FAIL' if style.turn else 'scene first'}; "
        f"rhythm SD {style.spread:.1f} (golden {golden.spread:.1f}) ≤8w {style.short:.0%} (golden {golden.short:.0%}) "
        f"≥30w {style.long:.0%} (golden {golden.long:.0%}) short-closers {style.closers} (golden {golden.closers}); "
        f"headings emoji {style.emoji}/{style.headings} questions {style.questions}/{max(0, style.headings - 1)}; "
        f"shared {copied}"
    )


@dataclass
class _Subject:
    words: set  # the ask's subject: its arm, the label line, the note in the quote, card 1's identifiers
    others: list  # the words of each other arm


def _subject_of(report):
    card = card_sections(report.page)[0]
    ask = " ".join(visible_text(quote) for quote in ASK_QUOTE.findall(card)[:1])
    note = " ".join(re.findall(r"\[([^\]]*)\]", ask))  # words in brackets are the writer's, not the user's
    arms = _arms(report.question)
    own = [arm for arm in arms if arm & words_of(re.sub(r"\[[^\]]*\]", " ", ask))]
    several = len(own) > 1
    if not own:
        own = _most_named(arms, visible_text(ASK_QUOTE.sub(" ", card)).lower())
    words = set().union(*own)
    words |= {w for w in words_of(f"{note} {label_line(card, most_words=12)}") if w not in STOP and len(w) > 2}
    identifiers = " ".join(visible_text(i) for i in re.findall(r'<span class="id">(.*?)</span>', card))
    words |= {w for w in re.findall(r"[a-z]+", identifiers) if len(w) > 2}
    if not several:
        words |= {"fix", "change", "ask", "option"}
    return _Subject(words, [arm - words for arm in arms if arm not in own and arm - words])


def _most_named(arms, text):
    """[the arm whose words stand most often in the text], [] when none does"""
    counts = [sum(text.count(word) for word in arm) for arm in arms]
    return [arms[counts.index(max(counts))]] if any(counts) else []


def _arms(question):
    """The candidates of question.txt's "Candidates:" clause, each as a set of lowercase words: its name's and its aliases'
    (in parentheses; of POGO_GPU_STUDY=stack the part after the =)."""
    m = re.search(r"candidates?\s*:\s*(.*?)(?:\.\s|\n|$)", question, re.I | re.S)
    if not m:
        return []
    clause = m.group(1)
    if " — " in clause[:120]:
        clause = re.sub(r"^.*?(?: — |: |—)", "", clause, count=1)
    clause = re.split(r"\b(?:judged|decide|decided|measured) by\b", clause, flags=re.I)[0]
    names = re.split(r",(?![^()]*\))|\band\b|\bor\b|\bvs\.?\b|\bversus\b", clause)
    return [words for words in map(_arm_words, names) if words]


def _arm_words(name):
    aliases = " ".join(re.sub(r"^[^=]*=", "", alias) for alias in re.findall(r"\(([^)]*)\)", name))
    name = re.sub(r"\([^)]*\)", " ", name.strip(" .;"))
    name = re.sub(r"^(?:every|each|the)\s+\w+(?:\s+\w+)*?\s+(?:that|which|in|for)\b.*$", "", name)
    name = re.split(r"\s(?:for each|for the|measured|judged|in the|of the|across)\b", name)[0]
    return {w for w in words_of(f"{name} {re.sub(r'[=,/]', ' ', aliases)}") if w not in STOP and len(w) > 1}


def _names(text, words):
    return bool(words_of(NUM_RE.sub(" ", text)) & words)


def _measure(report, subject):
    card = card_sections(report.page)[0]
    label = label_line(card, most_words=12)
    paragraphs = [text for text, _ in body_paragraphs(report.page)]
    if label and paragraphs[:1] == [label]:
        paragraphs = paragraphs[1:]
    spoken = [sentence for text in paragraphs for sentence in sentences(text)]
    lengths = [len(sentence.split()) for sentence in spoken]
    heads = headings(report.page)
    return Style(
        thread=_share(paragraphs, lambda text: _names(text, subject.words)),
        paragraphs=len(paragraphs),
        aside=_longest_aside(spoken, subject),
        you=sum(1 for s in spoken if re.search(r"\b(you|your|yours)\b", s, re.I)),
        me=sum(1 for s in spoken if re.search(r"\bI\b(?!\.e)", s)),
        turn=_turn_problems(report, label, subject),
        spread=statistics.stdev(lengths) if len(lengths) > 1 else 0.0,
        short=_share(lengths, lambda n: n <= 8),
        long=_share(lengths, lambda n: n >= 30),
        closers=sum(1 for text in paragraphs if len(sentences(text)[-1].split()) <= 8),
        emoji=sum(1 for h in heads if EMOJI.search(h)),
        questions=sum(1 for h in heads[:-1] if h.endswith("?")),
        headings=len(heads),
    )


def _share(items, test):
    return sum(1 for item in items if test(item)) / max(1, len(items))


def _longest_aside(spoken, subject):
    """The longest run of sentences in a row that name another arm and not the subject."""
    longest = run = 0
    for sentence in spoken:
        aside = any(_names(sentence, arm) for arm in subject.others) and not _names(sentence, subject.words)
        run = run + 1 if aside else 0
        longest = max(longest, run)
    return longest


def _turn_problems(report, label, subject):
    """What breaks the first card's order: title, quote, who line, label, a scene without the answer, then the "But"."""
    blocks = [(tag, body, visible_text(body).strip()) for tag, body in first_card_blocks(report.page)]
    quote = next((i for i, (tag, _, _) in enumerate(blocks) if tag == "blockquote"), None)
    if quote is None:
        return ["card 1 has no quote"]
    problems = []
    above = [text for _, _, text in blocks[:quote] if text]
    if above:
        problems.append(f"a line sits between the title and the quote (an answer line): {above[0][:60]!r}")
    below = _paragraphs(blocks[quote + 1 :])
    if label and below and below[0][0] == label:
        below = below[1:]
    if below:
        problems += _scene_problems(*below[0], report, subject)
    else:
        problems.append("no body block after the who line")
    if not any(is_but(text) for text, _ in _paragraphs(blocks)):
        problems.append("no But paragraph on card 1")
    return problems


def _paragraphs(blocks):
    return [(text, body) for tag, body, text in blocks if tag == "p" and 'class="who"' not in body and text]


def _scene_problems(text, body, report, subject):
    problems = []
    if not A_MOMENT.search(text) and 'class="id"' not in body:
        problems.append(
            "first body block is not an opening (moment, log-line, break, expected-vs-got or person: no clock time, date or "
            f"[[identifier]]): {text[:60]!r}"
        )
    mean = next((key for key in re.findall(r'data-key="([^"]+)"', body) if _is_mean(report.entry(key))), None)
    if mean:
        problems.append(f"first body block carries a mean ({mean}), the answer before the scene")
    if re.search(r"\bn\s*=", text):
        problems.append("first body block states n")
    if any(_names(text, arm) for arm in subject.others):
        problems.append("first body block names a second arm")
    return problems


def _is_mean(entry):
    return "|mean" in str(entry.get("field", "")) or entry.get("derived", {}).get("op") == "mean"


def _copied_from_golden(report):
    """The sentences of eight words or more that stand in both, the figures and identifiers aside."""
    golden = os.path.join(GOLDEN, "report.md")
    if report.source is None or os.path.realpath(report.path("report.md")) == golden:
        return []
    return sorted(_long_sentences(read_text(golden)) & _long_sentences(report.source))


def _long_sentences(source):
    prose = re.sub(r"^(#|>|~|::|📚).*$", " ", source, flags=re.M)
    prose = re.sub(r"\[\[([^\]]*)\]\]", r"\1", re.sub(r"\{[^}]*\}", "K", prose))
    long = [s for s in sentences(prose) if len(s.split()) >= COPIED_WORDS]
    return {re.sub(r"[^a-z0-9 ]", "", s.lower()).strip() for s in long}
