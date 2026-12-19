"""The writer's wording: the bans of skills/write-readme/references/style.md and the mechanical tells of docs/ai-tells.md."""

import re

from checks.page import ASK_QUOTE, NUM_RE, sentences, visible_text, voice_blocks
from checks.results import bad, ok

LONGEST_SENTENCE = 45
EMPHASIS = re.compile(
    r"\b(actually|really|exactly|simply|just|merely|clearly|notably|importantly)\b|\bat all\b",
    re.I,
)
CONTRAST = re.compile(
    r",\s*not\s+(?:a\s+|an\s+|the\s+)?\w[\w' -]{0,30}?(?=[.;)]|$)|\bnot\s+\w+(?:\s+\w+){0,4},?\s+but\b",
    re.I,
)
COLON_LABEL = re.compile(r"^([A-Z][A-Za-z' -]*?):\s+\S")
VERDICT_AFTER_COLON = re.compile(r":\s+[a-z]+\.(?:\s|$)")
INFLATED_RE = re.compile(
    r"\b(pivotal|crucial|robust|delve[sd]?|delving|showcas\w*|serves? as|testament|landscape|leverag\w*|seamless\w*|"
    r"game-?changer|unlock\w*|elevat\w*|navigat\w*|multifaceted|tapestry|harness\w*)\b",
    re.I,
)
RULE_OF_THREE = re.compile(
    r"(?<![\w.])[\w'-]+(?: [\w'-]+)?, [\w'-]+(?: [\w'-]+)?,? (?:and|or) [\w'-]+(?: [\w'-]+)?(?=[.,;:)]|$)",
    re.I,
)
VERDICT_WORD = re.compile(r"^(Yes|No|Faster|Slower|Plenty|Barely|Hardly|Partly|Mostly|Both|Neither)[.,:!]")

# (name, pattern searched in one sentence without its figures); the number is the tell's in docs/ai-tells.md. Tests and the
# assistant's style check outside this repo read this list by name.
AI_TELLS = [
    ("here_is", re.compile(r"^(Here (is|are)|Here's)\b")),  # 2
    ("x_then", re.compile(r", then[.!?]?$")),  # 5
    ("call_it", re.compile(r"\bCall it\b")),  # 2
    ("rest_of_this", re.compile(r"^The rest of this\b")),  # 2
    ("run_id_subject", None),  # 4: the pattern is made per report, see _run_id_subject
    ("rather_than", re.compile(r"\brather than\b", re.I)),  # 6
    ("not_only", re.compile(r"\bnot only\b", re.I)),  # 6
    (
        "in_conclusion",
        re.compile(r"^(In (conclusion|summary|short)|To sum up|Overall|All in all|Ultimately)\b", re.I),
    ),  # 10
    ("rule_of_three", RULE_OF_THREE),  # 7
    (
        "brochure",
        re.compile(
            r"\b(pivotal moment|this matters because|walks? you through|game-?changer|a big deal|the bottom line)\b",
            re.I,
        ),
    ),  # 9
    (
        "hedge_sandwich",
        re.compile(
            r"\b(despite (the |these |its )?challenges|it is worth noting|worth noting that|while .{3,40} is important)\b",
            re.I,
        ),
    ),  # 11
    (
        "vague_attribution",
        re.compile(
            r"\b(experts? (say|agree|suggest)|it is widely (known|accepted)|studies (show|suggest)|research shows|"
            r"many (people|users) (say|think|believe))\b",
            re.I,
        ),
    ),  # 12
    (
        "didactic_aside",
        re.compile(
            r"^(Read that (twice|again)|Note that|Notice that|Think about that|Let that sink in|Remember that|"
            r"Keep in mind)\b",
            re.I,
        ),
    ),  # 16
    (
        "stock_opener",
        re.compile(
            r"\b(In today's world|Let's dive in|Here's the thing|At the end of the day|I hope this helps|"
            r"Without further ado|It goes without saying|Needless to say)\b",
            re.I,
        ),
    ),  # 19
    (
        "hedge_stack",
        re.compile(
            r"\b(it may be the case that|potentially|to some extent|arguably|in some sense|it could be argued|"
            r"more or less)\b",
            re.I,
        ),
    ),  # 24
    ("emphasis_filler", EMPHASIS),  # 20
]


def _settle_tells(name, tells, passed, shown, label="", more=" | …"):
    """FAIL with the number of tells and the first `shown` of them, `more` after them when some are left out."""
    if tells:
        rest = more if len(tells) > shown else ""
        bad(name, f"{len(tells)}{label}: " + " | ".join(tells[:shown]) + rest)
    else:
        ok(name, passed)


def check_voice(report):
    """no em dash, emphasis word, "X, not Y" contrast, colon tagline, one-word verdict after a colon or semicolon chain"""
    blocks = voice_blocks(report.page)
    tells = [tell for tag, text in blocks for tell in _voice_tells(tag, text)] + _verdict_tells(report.page)
    _settle_tells(
        "voice",
        tells,
        f"{len(blocks)} headings/paragraphs/items, no contrast, emphasis, em-dash, semicolon or colon-tagline tells; "
        "verdict is a sentence",
        shown=6,
        label=" tells",
    )


def _voice_tells(tag, text):
    if tag == "p":
        text = re.sub(r"\bReading\b", "", text, count=1).strip()
    start = repr(text[:70])
    if "—" in text:
        yield f"em-dash in <{tag}>: {start}"
    if m := EMPHASIS.search(text):
        yield f"emphasis word {m.group(0)!r} in <{tag}>: {start}"
    if m := CONTRAST.search(text):
        yield f"'X, not Y' contrast {m.group(0).strip()!r} in <{tag}>: {start}"
    if tag not in ("h2", "h3", "p"):
        return
    m = COLON_LABEL.match(text)
    if m and len(m.group(1).split()) <= 3:
        yield f"colon tagline {m.group(1) + ':'!r} opens a <{tag}>: {start}"
    if m := VERDICT_AFTER_COLON.search(text):
        yield f"one-word verdict after a colon {m.group(0).strip()!r} in <{tag}>: {start}"
    if ";" in text:
        yield f"semicolon-chained prose in <{tag}> (write two sentences): {start}"


def _verdict_tells(page):
    """What keeps a page's verdict box from being one plain sentence."""
    m = re.search(r'<[^>]+id="verdict"[^>]*>(.*?)</(div|section|p)>', page, re.S)
    verdict = re.sub(r"^Verdict\s*", "", visible_text(m.group(1))).strip() if m else ""
    if not verdict:
        return []
    if ":" in verdict:
        return [f"verdict is a label and fragments, not a sentence: {verdict[:80]!r}"]
    if verdict.count(",") >= 3:
        return [f"verdict is a chain of comma fragments; write one plain sentence: {verdict[:80]!r}"]
    if not re.search(r"[.!?]$", verdict):
        return [f"verdict does not end as a sentence: {verdict[:80]!r}"]
    return []


def check_voice_prose(report):
    """no inflated word, rule of three, em dash anywhere, or bold beyond one IMPORTANT"""
    tells = []
    if "—" in visible_text(ASK_QUOTE.sub(" ", report.page)):
        tells.append("em dash on the page")
    bold = [visible_text(b) for b in re.findall(r"<(?:strong|b)\b[^>]*>(.*?)</(?:strong|b)>", report.page, re.S)]
    if len(bold) > 1 or any(not text.strip().startswith("IMPORTANT") for text in bold):
        tells.append(f"bold {len(bold)}x beyond one IMPORTANT: {[text[:20] for text in bold][:3]}")
    for tag, text in voice_blocks(report.page):
        if m := INFLATED_RE.search(text):
            tells.append(f"inflated word {m.group(0)!r} in <{tag}>: {text[:60]!r}")
        if m := RULE_OF_THREE.search(NUM_RE.sub(" ", text)):
            tells.append(f"rule of three {m.group(0)!r} in <{tag}>: {text[:60]!r}")
    _settle_tells("voice_prose", tells, "no inflated words, rule-of-three lists, bold or em dashes", shown=6, more="")


def check_ai_tells(report):
    """the tells of docs/ai-tells.md a pattern can find, fragments, verdict answers to a question heading, long sentences"""
    run_id_subject = _run_id_subject(report.numbers)
    blocks = voice_blocks(report.page)
    tells = []
    for (tag, text), (_, following) in zip(blocks, blocks[1:] + [("", "")]):
        if tag in ("h2", "h3") and text.endswith("?") and VERDICT_WORD.match(following):
            tells.append(f"question heading answered with a verdict word: {text!r} → {following[:30]!r}")
        if tag in ("p", "li", "figcaption") and not text.startswith(("📚", "Sources", "checker:")):
            tells += [tell for sentence in sentences(text) for tell in _sentence_tells(sentence, run_id_subject)]
    _settle_tells(
        "ai_tells",
        tells,
        f"{len(AI_TELLS) + 3} tells coded, none found (fragments, text-narration, run-ID subjects, contrast frames, summary "
        "openers, brochure, hedges, asides, question-heading verdicts, long sentences)",
        shown=8,
    )


def _sentence_tells(sentence, run_id_subject):
    words = [word for word in re.findall(r"[\w'’.%−+-]+", sentence) if re.search(r"\w", word)]
    if len(words) < 4 and not sentence.startswith("(chart:"):
        yield f"fragment {sentence!r}"
    if len(words) > LONGEST_SENTENCE:
        yield f"sentence of {len(words)} words: {sentence[:50]!r}"
    without_figures = NUM_RE.sub(" ", sentence).strip()
    for name, pattern in AI_TELLS:
        m = pattern.search(without_figures) if pattern else run_id_subject.search(sentence)
        if m:
            yield f"{name} {m.group(0).strip()!r} in {sentence[:60]!r}"


def _run_id_subject(numbers):
    """A sentence that starts with the name of a run numbers.json cites, or with an r9… ID."""
    runs = {str(entry["run"]) for entry in numbers.values() if entry.get("run")}
    ids = sorted((run for run in runs if re.search(r"[-_\d]", run) and " " not in run), key=len, reverse=True)
    return re.compile(r"^(?:" + "|".join([r"r9[a-z0-9-]*", *map(re.escape, ids)]) + r")\b")
